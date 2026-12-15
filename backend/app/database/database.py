
import ssl
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import get_settings


def build_database_url() -> URL:
    settings = get_settings()

    return URL.create(
        drivername="mysql+pymysql",
        username=settings.DB_USER,
        password=settings.DB_PASSWORD,
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        database=settings.DB_NAME,
    )


settings = get_settings()

connect_args = {}

if settings.DB_PORT == 4000:
    ca_file = Path(__file__).resolve().parents[2] / "certificates" / "tidb-ca.pem"

    if not ca_file.exists():
        raise FileNotFoundError(f"TiDB CA certificate not found: {ca_file}")

    connect_args["ssl"] = {
        "ca": str(ca_file),
        "check_hostname": True,
    }

engine = create_engine(
    build_database_url(),
    pool_pre_ping=True,
    pool_recycle=1800,
    pool_size=5,
    max_overflow=5,
    connect_args=connect_args,
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
