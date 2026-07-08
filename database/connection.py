from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.engine import URL

from config.settings import get_settings


def create_mysql_engine(
    host: str,
    user: str,
    password: str,
    database: str,
) -> Engine:
    """Create a pooled SQLAlchemy MySQL engine."""
    if not all([host, user, password, database]):
        raise ValueError("Please provide all MySQL connection details.")

    settings = get_settings()
    url = URL.create(
        drivername="mysql+mysqlconnector",
        username=user,
        password=password,
        host=host,
        database=database,
    )

    return create_engine(
        url,
        pool_pre_ping=True,
        pool_recycle=settings.mysql_pool_recycle,
        pool_size=settings.mysql_pool_size,
        max_overflow=settings.mysql_max_overflow,
        echo=False,
    )


def get_mysql_engine(password: str, database: str) -> Engine:
    """Backward-compatible local engine factory."""
    return create_mysql_engine(
        host="localhost",
        user="root",
        password=password,
        database=database,
    )
