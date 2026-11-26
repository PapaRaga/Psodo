# app/main/__init__.py
from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.main.startup import wait_for_database, CREATE_TABLES
from app.main.routes import register_routes
from app.storage.storage_factory import get_storage
from app.storage.storage_provider import StorageProvider
import logging
import asyncio

logger = logging.getLogger("backend")
logging.basicConfig(level=logging.INFO)

from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from app.utils.limiter import limiter



@asynccontextmanager
async def lifespan_handler(app: FastAPI):

    # Wait for DB setup
    if CREATE_TABLES:
        await asyncio.to_thread(wait_for_database)
    else:
        logger.info("[DB INIT] Table creation skipped (disabled by config).")

     # Initialize storage provider
    logger.info("[STORAGE] Initializing storage provider")

    storage: StorageProvider = get_storage()

    try:
        await asyncio.to_thread(storage.health_check)
        logger.info("[STORAGE] Storage provider ready")

    except Exception as e:
        logger.warning(f"[STORAGE] Storage unavailable, continuing without it: {e}")

    yield

    logger.info("[SHUTDOWN] Backend shutting down.")


# Create FastAPI app
app = FastAPI(lifespan=lifespan_handler)
app.state.limiter = limiter
app.state.cancel_events = {}  # Dict keyed by str(task_id) to store cancel events for each task
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


# Register API routes
register_routes(app)

