import logging

from pymongo import AsyncMongoClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import declarative_base

from game_server.config.setting import setting

logger = logging.getLogger(__name__)

# PostgreSQL via async SQLAlchemy.
engine = create_async_engine(
    setting.POSTGRES_DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
    pool_recycle=1800,
    connect_args={"timeout": 10},
)
SessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)
Base = declarative_base()


async def get_postgres_db():
    """Yield a PostgreSQL session and roll back if request work fails."""
    async with SessionLocal() as session:
        try:
            yield session
        except Exception:
            logger.exception("PostgreSQL session failed; rolling back transaction")
            await session.rollback()
            raise


# MongoDB via PyMongo's async client, matching the matchmaking service setup.
mongo_client = AsyncMongoClient(
    setting.MONGODB_DATABASE_URL,
    timeoutMS=10_000,
    serverSelectionTimeoutMS=10_000,
    retryWrites=True,
)
mongo_db = mongo_client["player-skills"]


def get_mongo_db():
    return mongo_db
