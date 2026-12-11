import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from game_server.config.db import engine, mongo_client, mongo_db
from game_server.match_events.route import router as match_events_router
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
        logger.info("PostgreSQL connection is ready; schema migrations are managed separately")

        await mongo_db.command("ping")
        logger.info("MongoDB connection is ready")
    except Exception:
        logger.exception("Game server startup failed while checking database connections")
        try:
            await mongo_client.close()
        except Exception:
            logger.exception("Failed to close MongoDB client after startup failure")
        finally:
            await engine.dispose()
        raise

    try:
        yield
    finally:
        logger.info("Shutting down game server")
        try:
            await mongo_client.close()
        finally:
            await engine.dispose()
        logger.info("Database clients closed")


app = FastAPI(title="Game Server", lifespan=lifespan)
app.include_router(auth_router)
app.include_router(match_events_router)

@app.get("/")
def home():
    return {"Homepage": "this is homepage"}
