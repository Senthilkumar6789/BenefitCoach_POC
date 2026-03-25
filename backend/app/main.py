"""
Benefit Coach — FastAPI application entry point.
Registers all routers, startup/shutdown lifecycle hooks, and logging middleware.
"""
import logging
import time
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.routes import chat, action, employee, plans, feedback, documents, auth
from app.services.knowledge_base import get_kb_service
from app.utils.data_loader import get_data_store

# ---------------------------------------------------------------------------
# Logging setup
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Lifespan: startup / shutdown
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Benefit Coach API...")
    # Pre-load all JSON data into memory
    get_data_store()
    # Initialise Qdrant collection and index plans (required)
    try:
        await get_kb_service().initialize(force_reindex=settings.qdrant_force_reindex)
    except Exception as e:
        logger.error("Failed to initialize Qdrant: %s", e)
        logger.error("Qdrant is required. Ensure QDRANT_URL and QDRANT_API_KEY are set correctly in .env")
        raise RuntimeError("Qdrant initialization failed. Cannot start without vector store.") from e
    logger.info("Benefit Coach API ready.")
    yield
    logger.info("Shutting down Benefit Coach API.")


# ---------------------------------------------------------------------------
# App factory
# ---------------------------------------------------------------------------
app = FastAPI(
    title="Benefit Coach API",
    description="AI-powered benefits assistant for Acme Corporation employees.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Logging middleware — logs every request with latency
# ---------------------------------------------------------------------------
@app.middleware("http")
async def log_requests(request: Request, call_next):
    request_id = uuid.uuid4().hex[:8]
    start = time.perf_counter()
    logger.info("[%s] → %s %s", request_id, request.method, request.url.path)
    try:
        response = await call_next(request)
    except Exception as exc:
        logger.exception("[%s] Unhandled error: %s", request_id, exc)
        return JSONResponse(status_code=500, content={"detail": "Internal server error"})
    elapsed = (time.perf_counter() - start) * 1000
    logger.info("[%s] ← %d (%.1f ms)", request_id, response.status_code, elapsed)
    return response


# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------
app.include_router(auth.router)
app.include_router(chat.router)
app.include_router(action.router)
app.include_router(employee.router)
app.include_router(plans.router)
app.include_router(feedback.router)
app.include_router(documents.router)


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}
