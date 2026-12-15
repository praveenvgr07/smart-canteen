import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_DIR.parent

# Load .env without overwriting already-set environment variables (important for tests)
load_dotenv(BACKEND_DIR / ".env", override=False)


class Settings:
    """Application settings loaded strictly from environment variables."""

    def __init__(self) -> None:
        self.ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development").strip().lower()
        self.APP_NAME: str = os.getenv("APP_NAME", "Smart Canteen Management System")
        self.APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")
        self.API_V1_PREFIX: str = os.getenv("API_V1_PREFIX", "/api/v1")
        self.LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO").upper()

        self.DB_HOST: str = os.getenv("DB_HOST", "localhost")
        self.DB_PORT: int = int(os.getenv("DB_PORT", "3306"))
        self.DB_NAME: str = os.getenv("DB_NAME", "")
        self.DB_USER: str = os.getenv("DB_USER", "")
        self.DB_PASSWORD: str = os.getenv("DB_PASSWORD", "")

        self.JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "")
        self.JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
        self.ACCESS_TOKEN_EXPIRE_MINUTES: int = int(
            os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
        )

        raw_origins = os.getenv(
            "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
        )
        self.CORS_ORIGINS: list[str] = [
            origin.strip() for origin in raw_origins.split(",") if origin.strip()
        ]
        self.MAX_REQUEST_SIZE_BYTES: int = int(
            os.getenv("MAX_REQUEST_SIZE_BYTES", str(1024 * 1024))
        )
        self.AUTH_RATE_LIMIT_REQUESTS: int = int(
            os.getenv("AUTH_RATE_LIMIT_REQUESTS", "10")
        )
        self.AUTH_RATE_LIMIT_WINDOW_SECONDS: int = int(
            os.getenv("AUTH_RATE_LIMIT_WINDOW_SECONDS", "60")
        )

        default_model = PROJECT_ROOT / "ml" / "canteen_demand_model.pkl"
        env_model = os.getenv("MODEL_PATH", "").strip()
        self.MODEL_PATH: Path = Path(env_model) if env_model else default_model

        self._validate()

    def _validate(self) -> None:
        if not self.DB_NAME or not self.DB_USER:
            raise RuntimeError(
                "Missing required database environment variables (DB_NAME, DB_USER)."
            )
        if not self.JWT_SECRET_KEY or len(self.JWT_SECRET_KEY) < 32:
            raise RuntimeError(
                "JWT_SECRET_KEY must be set in environment and at least 32 characters long."
            )
        if self.JWT_ALGORITHM not in {"HS256", "HS384", "HS512"}:
            raise RuntimeError("Unsupported JWT_ALGORITHM configured.")
        if self.ACCESS_TOKEN_EXPIRE_MINUTES <= 0:
            raise RuntimeError("ACCESS_TOKEN_EXPIRE_MINUTES must be positive.")

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
