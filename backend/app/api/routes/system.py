"""System status and activity routes."""

import logging
from datetime import datetime, timezone
from typing import List

from fastapi import APIRouter, Depends, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.models.database_models import SystemActivity, Notification
from app.models.schemas import ActivityResponse, NotificationResponse, SystemStatusResponse, ComponentStatus

router = APIRouter()
logger = logging.getLogger(__name__)

_MOCK_ACTIVITY = [
    {"id":"ACT-001","type":"satellite_received","description":"Sentinel-2 satellite image received",
     "timestamp":"2026-09-23T05:17:51Z","status":"completed",
     "details":"Scene ID: S2A_MSIL2A_20260923T051751, Cloud Coverage: 8.2%"},
    {"id":"ACT-002","type":"preprocessing","description":"Image preprocessing completed",
     "timestamp":"2026-09-23T05:22:30Z","status":"completed",
     "details":"Atmospheric correction, band alignment, normalization complete"},
    {"id":"ACT-003","type":"ai_inference","description":"AI inference started",
     "timestamp":"2026-09-23T05:23:10Z","status":"completed","details":"CNN feature extraction initiated"},
    {"id":"ACT-004","type":"yolo_detection","description":"YOLOv8 detection completed",
     "timestamp":"2026-09-23T05:23:12Z","status":"completed","details":"3 deforestation regions detected"},
    {"id":"ACT-005","type":"deforestation_detected","description":"Deforestation detected",
     "timestamp":"2026-09-23T05:23:13Z","status":"completed",
     "details":"Location: 11.4916N, 76.7337E - Nilgiri Biosphere Reserve"},
    {"id":"ACT-006","type":"ratio_calculated","description":"Deforestation ratio calculated",
     "timestamp":"2026-09-23T05:23:14Z","status":"completed","details":"Ratio: 18.7%, Affected Area: 23.3 ha"},
    {"id":"ACT-007","type":"evidence_generated","description":"Evidence package generated",
     "timestamp":"2026-09-23T14:32:20Z","status":"completed",
     "details":"Evidence ID: EV-2026-001 - Before/After images, location, metadata compiled"},
    {"id":"ACT-008","type":"encryption","description":"AES-256 encryption completed",
     "timestamp":"2026-09-23T14:32:25Z","status":"completed",
     "details":"Algorithm: AES-256-GCM, Key ID: KEY-2026-0923-001"},
    {"id":"ACT-009","type":"signature_generated","description":"Digital signature generated",
     "timestamp":"2026-09-23T14:32:30Z","status":"completed","details":"Algorithm: RSA-4096, Signature verified"},
    {"id":"ACT-010","type":"alert_sent","description":"Alert sent to authority",
     "timestamp":"2026-09-23T14:32:45Z","status":"completed",
     "details":"Recipient: Tamil Nadu Forest Department - Delivered successfully"},
]

_MOCK_COMPONENTS = [
    {"id":"satellite","name":"Satellite Data Acquisition","status":"online","uptime":99.8},
    {"id":"preprocessing","name":"Preprocessing Engine","status":"active","uptime":99.9},
    {"id":"ai_engine","name":"AI Detection Engine","status":"active","uptime":99.7},
    {"id":"database","name":"Database","status":"connected","uptime":100.0},
    {"id":"alert_engine","name":"Alert Engine","status":"active","uptime":99.6},
    {"id":"encryption","name":"Encryption Module","status":"active","uptime":100.0},
    {"id":"digital_signature","name":"Digital Signature","status":"active","uptime":100.0},
    {"id":"authority_comm","name":"Authority Communication","status":"connected","uptime":98.9},
]

_MOCK_NOTIFICATIONS = [
    {"id":"N-001","type":"critical","message":"New deforestation detected in Nilgiri Biosphere Reserve - Zone A",
     "timestamp":"2026-09-23T14:32:15Z","read":False,"alertId":"DF-2026-001"},
    {"id":"N-002","type":"info","message":"Sentinel-2 satellite image processing completed",
     "timestamp":"2026-09-23T05:22:30Z","read":False,"alertId":None},
    {"id":"N-003","type":"success","message":"Alert DF-2026-001 successfully delivered to Tamil Nadu Forest Department",
     "timestamp":"2026-09-23T14:32:45Z","read":True,"alertId":"DF-2026-001"},
    {"id":"N-004","type":"success","message":"Digital signature for DF-2026-001 verified",
     "timestamp":"2026-09-23T14:33:00Z","read":True,"alertId":"DF-2026-001"},
    {"id":"N-005","type":"critical","message":"New deforestation detected in Mudumalai National Park - East Zone",
     "timestamp":"2026-09-23T07:58:00Z","read":True,"alertId":"DF-2026-002"},
    {"id":"N-006","type":"info","message":"Landsat-8 satellite image processing completed",
     "timestamp":"2026-09-23T07:50:00Z","read":True,"alertId":None},
    {"id":"N-007","type":"success","message":"Alert DF-2026-002 delivered to Tamil Nadu Forest Department",
     "timestamp":"2026-09-23T08:10:30Z","read":True,"alertId":"DF-2026-002"},
]


@router.get("/status", response_model=SystemStatusResponse, summary="Get system component status")
async def get_system_status():
    return SystemStatusResponse(
        overall="operational",
        lastUpdated=datetime.now(timezone.utc),
        components=[ComponentStatus(**c) for c in _MOCK_COMPONENTS],
    )


@router.get("/activity", response_model=List[ActivityResponse], summary="Get system activity timeline")
async def get_activity(response: Response, db: AsyncSession = Depends(get_db)):
    """Returns the pipeline execution timeline for the frontend activity page."""
    try:
        result = await db.execute(
            select(SystemActivity).order_by(SystemActivity.timestamp.desc()).limit(50)
        )
        items = result.scalars().all()
        if items:
            response.headers["X-Data-Source"] = "database"
            return [
                ActivityResponse(
                    id=a.id,
                    type=a.event_type.value if hasattr(a.event_type, "value") else str(a.event_type),
                    description=a.description,
                    timestamp=a.timestamp,
                    status=a.status,
                    details=a.details,
                )
                for a in items
            ]
    except Exception as exc:
        logger.warning("DB error, returning mock activity: %s", exc)
    response.headers["X-Data-Source"] = "demo_fallback"
    return _MOCK_ACTIVITY


@router.get("/notifications", response_model=List[NotificationResponse], summary="Get notifications")
async def get_notifications(db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(
            select(Notification).order_by(Notification.timestamp.desc()).limit(20)
        )
        items = result.scalars().all()
        if items:
            return [
                NotificationResponse(
                    id=n.id, type=n.type, message=n.message,
                    timestamp=n.timestamp, read=n.read, alertId=n.alert_id,
                )
                for n in items
            ]
    except Exception as exc:
        logger.warning("DB error, returning mock notifications: %s", exc)
    return _MOCK_NOTIFICATIONS
