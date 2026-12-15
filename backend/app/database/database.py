
import os
import logging
from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.pool import QueuePool
from sqlalchemy.engine import URL

logger = logging.getLogger(__name__)

# --------------------------------------------------
# DATABASE CONFIGURATION
# --------------------------------------------------

DB_HOST = os.getenv("DB_HOST")
DB_PORT = int(os.getenv("DB_PORT", "4000"))
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

if not all([DB_HOST, DB_NAME, DB_USER, DB_PASSWORD]):
    raise RuntimeError(
        "Missing database configuration. "
        "Check DB_HOST, DB_NAME, DB_USER and DB_PASSWORD."
    )

# --------------------------------------------------
# SSL CERTIFICATE CONFIGURATION
# --------------------------------------------------

# Render Secret File path (default)
render_ca = Path(
    os.getenv("DB_SSL_CA", "/etc/secrets/tidb-ca.pem")
)

# Local development certificate path
local_ca = (
    Path(__file__).resolve().parents[2]
    / "certificates"
    / "tidb-ca.pem"
)

if render_ca.is_file():
    ca_file = render_ca
elif local_ca.is_file():
    ca_file = local_ca
else:
    raise FileNotFoundError(
        "TiDB CA certificate not found. Checked: "
        f"{render_ca} and {local_ca}. "
        "Ensure tidb-ca.pem is added as a Render Secret File "
        "or exists in backend/certificates/ locally."
    )

logger.info("Using TiDB CA certificate: %s", ca_file)

# --------------------------------------------------
# DATABASE URL
# --------------------------------------------------

database_url = URL.create(
    drivername="mysql+pymysql",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME,
    query={"charset": "utf8mb4"},
)

# --------------------------------------------------
# SQLALCHEMY ENGINE
# --------------------------------------------------

engine: Engine = create_engine(
    database_url,
    poolclass=QueuePool,
    pool_size=5,
    max_overflow=10,
    pool_recycle=3600,
    pool_pre_ping=True,
    connect_args={
        "ssl": {
            "ca": str(ca_file),
            "check_hostname": True,
        },
        "connect_timeout": 15,
    },
    echo=os.getenv("SQL_ECHO", "false").lower() == "true",
)

# --------------------------------------------------
# SESSION CONFIGURATION
# --------------------------------------------------

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False,
)

# --------------------------------------------------
# MODEL BASE
# --------------------------------------------------

Base = declarative_base()


# --------------------------------------------------
# DATABASE SESSION DEPENDENCY
# --------------------------------------------------

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# --------------------------------------------------
# DATABASE CONNECTION CHECK
# --------------------------------------------------

def test_database_connection() -> bool:
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        logger.info("Database connection successful.")
        return True

    except Exception:
        logger.exception("Database connection failed.")
        return False


# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

def init_database() -> None:
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        logger.info("Database connection successful.")

        # Models must be imported before create_all()
        import app.models  # noqa: F401

        Base.metadata.create_all(bind=engine)

        logger.info("Database tables verified successfully.")

    except Exception:
        logger.exception("Database initialization failed.")
        raise


# --------------------------------------------------
# DATABASE SHUTDOWN
# --------------------------------------------------

def close_database() -> None:
    engine.dispose()
    logger.info("Database connections closed.")
