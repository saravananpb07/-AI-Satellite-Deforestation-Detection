"""
AI Autonomous Deforestation Detection System — FastAPI Backend
"""

import logging
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config.settings import get_settings
from app.database.connection import init_db
from app.ai.model_loader import get_model_info, load_model

# ── API Routers ──────────────────────────────────────────────────────────────
from app.api.routes import (
    dashboard,
    forest_areas,
    satellite,
    detections,
    alerts,
    evidence,
    security,
    model,
    system,
    demo,
)

settings = get_settings()

# ── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)


# ── Lifespan ─────────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown logic."""
    logger.info("Starting %s v%s", settings.app_name, settings.app_version)

    # Initialise database tables
    try:
        await init_db()
        logger.info("Database tables initialised")
    except Exception as exc:
        logger.warning("Database init failed (running without DB): %s", exc)

    # Load AI model (non-blocking — falls back to mock if unavailable)
    model_loaded = load_model()
    model_info = get_model_info()
    if model_info["status"] == "active":
        logger.info("Forest segmentation and temporal change models loaded successfully")
    elif model_loaded:
        logger.warning(
            "Forest segmentation loaded, but temporal change detection is unavailable."
        )
    else:
        logger.warning("Running in MOCK INFERENCE mode — place trained_model.pt in models/")

    yield  # Application runs here

    logger.info("Shutting down %s", settings.app_name)


# ── Application ───────────────────────────────────────────────────────────────
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Backend API for the AI Autonomous Deforestation Detection System. "
        "Provides satellite monitoring, AI-powered deforestation detection, "
        "AES-256 encrypted evidence packages, RSA-4096 digital signatures, "
        "and automated authority alert delivery."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# ── CORS ──────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Data-Source"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(dashboard.router,    prefix="/api/dashboard",      tags=["Dashboard"])
app.include_router(forest_areas.router, prefix="/api/forest-areas",   tags=["Forest Areas"])
app.include_router(satellite.router,    prefix="/api/satellite",       tags=["Satellite"])
app.include_router(detections.router,   prefix="/api/detections",      tags=["Detections"])
app.include_router(alerts.router,       prefix="/api/alerts",          tags=["Alerts"])
app.include_router(evidence.router,     prefix="/api/evidence",        tags=["Evidence"])
app.include_router(security.router,     prefix="/api/security",        tags=["Security"])
app.include_router(model.router,        prefix="/api/model",           tags=["AI Model"])
app.include_router(system.router,       prefix="/api/system",          tags=["System"])
app.include_router(demo.router,         prefix="/api/demo",            tags=["Demo"])


# ── Health check ──────────────────────────────────────────────────────────────
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends
from app.database.connection import get_db

@app.get("/health", tags=["Health"])
async def health(db: AsyncSession = Depends(get_db)):
    """Check application and database health."""
    db_status = "disconnected"
    try:
        await db.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as exc:
        logger.error(f"Database health check failed: {exc}")
        
    return {
        "status": "healthy" if db_status == "connected" else "degraded", 
        "version": settings.app_version,
        "database": db_status
    }
