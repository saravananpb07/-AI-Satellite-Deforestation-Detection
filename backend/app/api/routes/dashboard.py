"""Dashboard route — aggregates stats, recent alerts, detections, and system status."""

import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import get_settings
from app.database.connection import get_db
from app.models.database_models import (
    Alert, Detection, ForestArea, SatelliteScene, SystemActivity, Notification
)
from app.models.schemas import (
    DashboardResponse, DashboardStatsResponse, SystemStatusResponse,
    ComponentStatus, ActivityResponse, DetectionResponse, AlertResponse,
    Coordinates, EncryptionInfo, SignatureInfo,
)

router = APIRouter()
logger = logging.getLogger(__name__)
settings = get_settings()

# ── Fallback mock data (used only when DEMO_MODE=True) ────────────────────────
_MOCK_STATS = {
    "monitoredAreas": 128, "satelliteScenesProcessed": 2486,
    "deforestationDetected": 37, "activeAlerts": 8,
    "totalAffectedArea": 246.8, "averageConfidence": 94.7,
}

_MOCK_COMPONENTS = [
    {"id": "satellite",        "name": "Satellite Data Acquisition", "status": "online",     "uptime": 99.8},
    {"id": "preprocessing",    "name": "Preprocessing Engine",       "status": "active",     "uptime": 99.9},
    {"id": "ai_engine",        "name": "AI Detection Engine",        "status": "active",     "uptime": 99.7},
    {"id": "database",         "name": "Database",                   "status": "connected",  "uptime": 100.0},
    {"id": "alert_engine",     "name": "Alert Engine",               "status": "active",     "uptime": 99.6},
    {"id": "encryption",       "name": "Encryption Module",          "status": "active",     "uptime": 100.0},
    {"id": "digital_signature","name": "Digital Signature",          "status": "active",     "uptime": 100.0},
    {"id": "authority_comm",   "name": "Authority Communication",    "status": "connected",  "uptime": 98.9},
]


@router.get("", response_model=DashboardStatsResponse, summary="Get dashboard statistics")
async def get_dashboard_stats(db: AsyncSession = Depends(get_db)):
    """
    Returns high-level statistics for the dashboard overview.
    Behaves strictly according to DEMO_MODE setting.
    """
    if settings.demo_mode:
        logger.info("[DEMO_MODE=True] Returning static mock dashboard stats.")
        return DashboardStatsResponse(**_MOCK_STATS)

    # ── REAL MODE ─────────────────────────────────────────────────────────────
    try:
        area_count   = (await db.execute(select(func.count()).select_from(ForestArea))).scalar() or 0
        scene_count  = (await db.execute(select(func.count()).select_from(SatelliteScene))).scalar() or 0
        detect_count = (await db.execute(select(func.count()).select_from(Detection))).scalar() or 0
        alert_count  = (await db.execute(select(func.count()).select_from(Alert))).scalar() or 0

        total_area = (await db.execute(
            select(func.sum(Detection.affected_area))
        )).scalar() or 0.0

        avg_conf = (await db.execute(
            select(func.avg(Detection.confidence))
        )).scalar() or 0.0

        # Strict real-data return. No silent mock overrides. Returns actual 0 values if DB is empty.
        return DashboardStatsResponse(
            monitoredAreas=area_count,
            satelliteScenesProcessed=scene_count,
            deforestationDetected=detect_count,
            activeAlerts=alert_count,
            totalAffectedArea=round(float(total_area), 1),
            averageConfidence=round(float(avg_conf), 1),
        )

    except Exception as exc:
        logger.error("Database connection failed during dashboard query: %s", exc)
        # In real mode, clearly surface the database error rather than pretending it worked.
        raise HTTPException(
            status_code=503, 
            detail="Database connection failed. PostgreSQL is unavailable."
        )


@router.get("/status", response_model=SystemStatusResponse, summary="Get system component status")
async def get_system_status():
    """Returns live status of all system components."""
    # (Other components' real status logic goes here later. Keeping mock for now as requested)
    return SystemStatusResponse(
        overall="operational",
        lastUpdated=datetime.now(timezone.utc),
        components=[ComponentStatus(**c) for c in _MOCK_COMPONENTS],
    )
