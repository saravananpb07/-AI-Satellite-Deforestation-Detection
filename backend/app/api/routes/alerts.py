"""Alerts API routes."""

import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.models.database_models import Alert, Detection
from app.models.schemas import AlertResponse, Coordinates, EncryptionInfo, SignatureInfo
from app.services.alert_service import generate_alert, deliver_alert

router = APIRouter()
logger = logging.getLogger(__name__)

_MOCK_ALERTS = [
    {
        "id": "DF-2026-001", "detectionId": "DT-2026-001", "forestAreaId": "FA-001",
        "timestamp": "2026-09-23T14:32:15Z",
        "location": "Nilgiri Biosphere Reserve - Zone A",
        "coordinates": {"lat": 11.4916, "lng": 76.7337},
        "satellite": "Sentinel-2",
        "deforestationRatio": 18.7, "affectedArea": 23.3, "confidence": 94.2,
        "status": "sent", "deliveryStatus": "delivered",
        "recipient": "Tamil Nadu Forest Department", "recipientEmail": "alerts@tnforest.gov.in",
        "encryption": {"algorithm": "AES-256", "status": "encrypted", "keyId": "KEY-2026-0923-001"},
        "signature": {"status": "valid", "algorithm": "RSA-4096", "integrity": "verified",
                      "sourceAuthenticated": True, "tamperingDetected": False,
                      "signatureHash": "a7f3c91e2b84d5f6e9c1a2b3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2"},
        "evidenceId": "EV-2026-001", "sentAt": "2026-09-23T14:32:45Z",
    },
    {
        "id": "DF-2026-002", "detectionId": "DT-2026-002", "forestAreaId": "FA-004",
        "timestamp": "2026-09-23T08:10:00Z",
        "location": "Mudumalai National Park - East Zone",
        "coordinates": {"lat": 11.5624, "lng": 76.6284},
        "satellite": "Landsat-8",
        "deforestationRatio": 7.3, "affectedArea": 14.8, "confidence": 91.8,
        "status": "sent", "deliveryStatus": "delivered",
        "recipient": "Tamil Nadu Forest Department", "recipientEmail": "alerts@tnforest.gov.in",
        "encryption": {"algorithm": "AES-256", "status": "encrypted", "keyId": "KEY-2026-0923-002"},
        "signature": {"status": "valid", "algorithm": "RSA-4096", "integrity": "verified",
                      "sourceAuthenticated": True, "tamperingDetected": False,
                      "signatureHash": "b8e4d02f3c95e6f7a0b1c2d3e4f5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2"},
        "evidenceId": "EV-2026-002", "sentAt": "2026-09-23T08:10:30Z",
    },
]


def _db_to_response(a: Alert) -> AlertResponse:
    return AlertResponse(
        id=a.id, detectionId=a.detection_id, forestAreaId=a.forest_area_id,
        timestamp=a.timestamp, location=a.location,
        coordinates=Coordinates(lat=a.latitude or 0, lng=a.longitude or 0),
        satellite=a.satellite.value if hasattr(a.satellite, "value") else str(a.satellite or ""),
        deforestationRatio=a.deforestation_ratio, affectedArea=a.affected_area,
        confidence=a.confidence,
        status=a.status.value if hasattr(a.status, "value") else str(a.status),
        deliveryStatus=a.delivery_status or "pending",
        recipient=a.recipient, recipientEmail=a.recipient_email,
        encryption=EncryptionInfo(
            algorithm=a.encryption_algorithm or "AES-256-GCM",
            status=a.encryption_status or "pending",
            keyId=a.encryption_key_id,
        ),
        signature=SignatureInfo(
            status=a.signature_status or "pending",
            algorithm=a.signature_algorithm or "RSA-4096",
            integrity="verified" if a.integrity_verified else "pending",
            sourceAuthenticated=a.source_authenticated or False,
            tamperingDetected=a.tampering_detected or False,
            signatureHash=a.signature_hash,
        ),
        evidenceId=a.evidence_id, sentAt=a.sent_at,
    )


@router.get("", response_model=List[AlertResponse], summary="List all alerts")
async def list_alerts(response: Response, db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(select(Alert).order_by(Alert.timestamp.desc()))
        alerts = result.scalars().all()
        if alerts:
            response.headers["X-Data-Source"] = "database"
            return [_db_to_response(a) for a in alerts]
    except Exception as exc:
        logger.warning("DB error, returning mock alerts: %s", exc)
    response.headers["X-Data-Source"] = "demo_fallback"
    return _MOCK_ALERTS


@router.get("/{alert_id}", summary="Get an alert by ID")
async def get_alert(alert_id: str, db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(select(Alert).where(Alert.id == alert_id))
        alert = result.scalar_one_or_none()
        if alert:
            return _db_to_response(alert)
    except Exception as exc:
        logger.warning("DB error: %s", exc)
    mock = next((a for a in _MOCK_ALERTS if a["id"] == alert_id), None)
    if not mock:
        raise HTTPException(status_code=404, detail=f"Alert '{alert_id}' not found")
    return mock


@router.post("/generate/{detection_id}", summary="Generate alert for a detection")
async def generate_alert_for_detection(detection_id: str, db: AsyncSession = Depends(get_db)):
    """
    Generate, encrypt, sign, and deliver an alert for a confirmed detection.
    """
    result = await db.execute(select(Detection).where(Detection.id == detection_id))
    detection = result.scalar_one_or_none()
    if not detection:
        raise HTTPException(status_code=404, detail=f"Detection '{detection_id}' not found")

    alert = await generate_alert(
        db=db, detection=detection,
        evidence_id=None, encryption_key_id=None, signature_hash=None,
    )
    await deliver_alert(db=db, alert=alert)
    return {"alertId": alert.id, "status": alert.status, "deliveryStatus": alert.delivery_status}


@router.post("/{alert_id}/send", summary="Simulate or deliver an alert")
async def send_alert_endpoint(alert_id: str, db: AsyncSession = Depends(get_db)):
    """Trigger alert delivery (simulated in DEMO mode; never sends real emails without SMTP config)."""
    from datetime import datetime, timezone

    try:
        result = await db.execute(select(Alert).where(Alert.id == alert_id))
        alert = result.scalar_one_or_none()
        if alert:
            delivered = await deliver_alert(db=db, alert=alert)
            return {
                "alertId": alert.id,
                "status": "sent" if delivered else "failed",
                "deliveryStatus": alert.delivery_status,
                "isDemo": True,
                "message": "[DEMO] Alert delivery simulated via backend service (no real email sent).",
                "sentAt": datetime.now(timezone.utc).isoformat(),
            }
    except Exception as exc:
        logger.warning("DB lookup failed in send_alert_endpoint: %s", exc)

    mock = next((a for a in _MOCK_ALERTS if a["id"] == alert_id), None)
    if not mock:
        raise HTTPException(status_code=404, detail=f"Alert '{alert_id}' not found")
    return {
        "alertId": alert_id,
        "status": "simulated",
        "deliveryStatus": "simulated_demo",
        "isDemo": True,
        "message": "[DEMO] Simulated alert delivery for demo record (no real email sent).",
        "sentAt": datetime.now(timezone.utc).isoformat(),
    }
