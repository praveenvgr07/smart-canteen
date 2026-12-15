import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.config import get_settings
from app.database.database import engine
from app.database.migrations import ensure_schema
from app.routes import (
    actual_demand_router,
    auth_router,
    calendar_router,
    dashboard_router,
    expenses_router,
    food_router,
    inventory_router,
    orders_router,
    prediction_router,
    suppliers_router,
)
from app.routes import smart
from app.services.model_loader import get_demand_model
from app.utils.exceptions import register_exception_handlers
from app.utils.logging_config import configure_logging

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    configure_logging(
        level=settings.LOG_LEVEL,
        secrets_to_redact=[settings.DB_PASSWORD, settings.JWT_SECRET_KEY],
    )
    logger.info("Starting %s (%s)...", settings.APP_NAME, settings.ENVIRONMENT)

    # Verify DB connection & apply additive schema migrations
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    ensure_schema(engine)

    # Preload ML demand model once at startup
    get_demand_model()
    logger.info("Application startup complete.")

    yield

    engine.dispose()
    logger.info("Application shutdown complete.")


def create_app() -> FastAPI:
    settings = get_settings()

    application = FastAPI(
        title=settings.APP_NAME,
        description="Smart College Canteen Management System & ML Demand Forecasting API",
        version=settings.APP_VERSION,
        docs_url=None if settings.is_production else "/docs",
        redoc_url=None if settings.is_production else "/redoc",
        openapi_url=None if settings.is_production else "/openapi.json",
        lifespan=lifespan,
    )

    register_exception_handlers(application)

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
    )

    @application.middleware("http")
    async def security_and_size_limit_middleware(request: Request, call_next):
        max_bytes = settings.MAX_REQUEST_SIZE_BYTES
        content_length = request.headers.get("content-length")
        if content_length:
            try:
                if int(content_length) > max_bytes:
                    return JSONResponse(
                        status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                        content={
                            "detail": "Request payload exceeds maximum allowed size.",
                            "status_code": status.HTTP_413_CONTENT_TOO_LARGE,
                        },
                    )
            except ValueError:
                return JSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content={
                        "detail": "Invalid Content-Length header.",
                        "status_code": status.HTTP_400_BAD_REQUEST,
                    },
                )

        if request.method in ("POST", "PUT", "PATCH"):
            body = await request.body()
            if len(body) > max_bytes:
                return JSONResponse(
                    status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                    content={
                        "detail": "Request payload exceeds maximum allowed size.",
                        "status_code": status.HTTP_413_CONTENT_TOO_LARGE,
                    },
                )

        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        if request.url.path.startswith("/api/v1/auth"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @application.get("/", tags=["Health"])
    def home():
        return {
            "message": "Welcome to Smart Canteen Management System",
            "version": settings.APP_VERSION,
        }

    @application.get("/health", tags=["Health"])
    @application.get("/api/health", tags=["Health"])
    def health_check():
        return {
            "status": "running",
            "application": settings.APP_NAME,
            "version": settings.APP_VERSION,
        }

    application.include_router(auth_router)
    application.include_router(food_router)
    application.include_router(orders_router)
    application.include_router(inventory_router)
    application.include_router(suppliers_router)
    application.include_router(calendar_router)
    application.include_router(prediction_router)
    application.include_router(actual_demand_router)
    application.include_router(expenses_router)
    application.include_router(dashboard_router)

    application.include_router(smart.router)

    return application


app = create_app()
