
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import get_settings

settings = get_settings()

# Build database connection URL safely.
# SQLAlchemy URL.create handles special characters in passwords.
database_url = URL.create(
    drivername="mysql+pymysql",
    username=settings.DB_USER,
    password=settings.DB_PASSWORD,
    host=settings.DB_HOST,
    port=settings.DB_PORT,
    database=settings.DB_NAME,
)

# TiDB Cloud requires SSL. Use the configured CA certificate
# when one is available.
connect_args = {}

if settings.DB_HOST and "tidbcloud.com" in settings.DB_HOST.lower():
    from pathlib import Path

    ca_path = Path(__file__).resolve().parents[2] / "certificates" / "tidb-ca.pem"

    if ca_path.exists():
        connect_args["ssl"] = {"ca": str(ca_path)}
    else:
        # Use the system certificate store for SSL verification.
        connect_args["ssl"] = {}

engine = create_engine(
    database_url,
    pool_pre_ping=True,
    pool_recycle=1800,
    pool_size=5,
    max_overflow=10,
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
