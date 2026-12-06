import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from game_server.config.db import engine, mongo_client, mongo_db
from game_server.config.db import Base
from game_server.user import models as user_models  # noqa: F401 - register model metadata
from game_server.user.route import router as auth_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting game server")
    try:
        async with engine.connect():
            pass
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
        logger.info("PostgreSQL connection is ready")

        await mongo_db.command("ping")
        logger.info("MongoDB connection is ready")
    except Exception:
        logger.exception("Game server startup failed while checking database connections")
        await mongo_client.close()
        await engine.dispose()
        raise

    try:
        yield
    finally:
        logger.info("Shutting down game server")
        await mongo_client.close()
        await engine.dispose()
        logger.info("Database clients closed")


app = FastAPI(title="Game Server", lifespan=lifespan)
app.include_router(auth_router)

@app.get("/")
def home():
    return {"Homepage": "this is homepage"}
