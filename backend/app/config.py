
import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

# --------------------------------------------------
# Project paths
# --------------------------------------------------

BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_DIR.parent

ENV_FILE = BACKEND_DIR / ".env"

# Load environment variables from backend/.env.
# Existing system environment variables take priority.
load_dotenv(dotenv_path=ENV_FILE, override=False)


# --------------------------------------------------
# Application settings
# --------------------------------------------------

class Settings:
    """Application settings loaded from environment variables."""

    def __init__(self) -> None:

        # Application
        self.ENVIRONMENT = os.getenv(
            "ENVIRONMENT", "development"
        ).strip().lower()

        self.APP_NAME = os.getenv(
            "APP_NAME", "Smart Canteen Management System"
        )

        self.APP_VERSION = os.getenv("APP_VERSION", "1.0.0")

        self.API_V1_PREFIX = os.getenv(
            "API_V1_PREFIX", "/api/v1"
        )

        self.LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

        # Database
        self.DB_HOST = os.getenv("DB_HOST", "").strip()
        self.DB_PORT = int(os.getenv("DB_PORT", "3306"))
        self.DB_NAME = os.getenv("DB_NAME", "").strip()
        self.DB_USER = os.getenv("DB_USER", "").strip()
        self.DB_PASSWORD = os.getenv("DB_PASSWORD", "")

        # JWT authentication
        self.JWT_SECRET_KEY = os.getenv(
            "JWT_SECRET_KEY", ""
        )

        self.JWT_ALGORITHM = os.getenv(
            "JWT_ALGORITHM", "HS256"
        )

        self.ACCESS_TOKEN_EXPIRE_MINUTES = int(
            os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
        )

        # CORS
        raw_origins = os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173",
        )

        self.CORS_ORIGINS = [
            origin.strip()
            for origin in raw_origins.split(",")
            if origin.strip()
        ]

        # Request security
        self.MAX_REQUEST_SIZE_BYTES = int(
            os.getenv(
                "MAX_REQUEST_SIZE_BYTES",
                str(1024 * 1024),
            )
        )

        self.AUTH_RATE_LIMIT_REQUESTS = int(
            os.getenv("AUTH_RATE_LIMIT_REQUESTS", "10")
        )

        self.AUTH_RATE_LIMIT_WINDOW_SECONDS = int(
            os.getenv("AUTH_RATE_LIMIT_WINDOW_SECONDS", "60")
        )

        # ML model
        default_model = (
            PROJECT_ROOT / "ml" / "canteen_demand_model.pkl"
        )

        env_model = os.getenv("MODEL_PATH", "").strip()

        self.MODEL_PATH = (
            Path(env_model)
            if env_model
            else default_model
        )

        # Other application settings
        self.COLLEGE_EMAIL_DOMAINS = [
            domain.strip().lower()
            for domain in os.getenv(
                "COLLEGE_EMAIL_DOMAINS", ""
            ).split(",")
            if domain.strip()
        ]

        self.DEMO_PAYMENTS = (
            os.getenv("DEMO_PAYMENTS", "true").strip().lower()
            in {"true", "1", "yes"}
        )

        self._validate()

    # --------------------------------------------------
    # Validation
    # --------------------------------------------------

    def _validate(self) -> None:

        missing = []

        if not self.DB_HOST:
            missing.append("DB_HOST")

        if not self.DB_NAME:
            missing.append("DB_NAME")

        if not self.DB_USER:
            missing.append("DB_USER")

        if not self.DB_PASSWORD:
            missing.append("DB_PASSWORD")

        if missing:
            raise RuntimeError(
                "Missing database environment variables: "
                + ", ".join(missing)
                + f". Expected .env file: {ENV_FILE}"
            )

        if not 1 <= self.DB_PORT <= 65535:
            raise RuntimeError("Invalid DB_PORT.")

        if (
            not self.JWT_SECRET_KEY
            or len(self.JWT_SECRET_KEY) < 32
        ):
            raise RuntimeError(
                "JWT_SECRET_KEY must contain at least 32 characters."
            )

        if self.JWT_ALGORITHM not in {
            "HS256",
            "HS384",
            "HS512",
        }:
            raise RuntimeError(
                "Unsupported JWT_ALGORITHM configured."
            )

        if self.ACCESS_TOKEN_EXPIRE_MINUTES <= 0:
            raise RuntimeError(
                "ACCESS_TOKEN_EXPIRE_MINUTES must be positive."
            )

        if self.MAX_REQUEST_SIZE_BYTES <= 0:
            raise RuntimeError(
                "MAX_REQUEST_SIZE_BYTES must be positive."
            )

        if self.AUTH_RATE_LIMIT_REQUESTS <= 0:
            raise RuntimeError(
                "AUTH_RATE_LIMIT_REQUESTS must be positive."
            )

        if self.AUTH_RATE_LIMIT_WINDOW_SECONDS <= 0:
            raise RuntimeError(
                "AUTH_RATE_LIMIT_WINDOW_SECONDS must be positive."
            )

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"


# --------------------------------------------------
# Cached settings
# --------------------------------------------------

@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
