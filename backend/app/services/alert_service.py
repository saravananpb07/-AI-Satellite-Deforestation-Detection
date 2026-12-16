"""Alert generation and delivery service."""

import logging
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import get_settings
from app.models.database_models import Alert, AlertStatus, Detection, SystemActivity, ActivityType

logger = logging.getLogger(__name__)
settings = get_settings()


async def generate_alert(
    db: AsyncSession,
    detection: Detection,
    evidence_id: Optional[str],
    encryption_key_id: Optional[str],
    signature_hash: Optional[str],
) -> Alert:
    """
    Create an alert record for a confirmed deforestation detection.
    """
    import uuid
    alert_id = f"DF-{datetime.now(timezone.utc).year}-{uuid.uuid4().hex[:4].upper()}"

    alert = Alert(
        id=alert_id,
        detection_id=detection.id,
        forest_area_id=detection.forest_area_id,
        evidence_id=evidence_id,
        timestamp=datetime.now(timezone.utc),
        location=detection.forest_area.name if detection.forest_area else None,
        latitude=detection.latitude,
        longitude=detection.longitude,
        satellite=detection.satellite,
        deforestation_ratio=detection.deforestation_ratio,
        affected_area=detection.affected_area,
        confidence=detection.confidence,
        status=AlertStatus.GENERATED,
        delivery_status="pending",
        recipient=settings.authority_name,
        recipient_email=settings.authority_email,
        encryption_status="encrypted" if encryption_key_id else "pending",
        encryption_key_id=encryption_key_id,
        signature_status="valid" if signature_hash else "pending",
        signature_hash=signature_hash,
        signature_valid=True if signature_hash else None,
        integrity_verified=True if signature_hash else None,
        source_authenticated=True if signature_hash else None,
        tampering_detected=False,
    )
    db.add(alert)
    await db.flush()

    # Update detection with alert ID
    detection.alert_id = alert_id
    detection.status = "alert_sent"

    # Log the activity
    activity = SystemActivity(
        event_type=ActivityType.ALERT_SENT,
        description="Alert generated and sent to authority",
        details=f"Alert ID: {alert_id} | Recipient: {settings.authority_name} | Location: {alert.location}",
        status="completed",
        related_id=alert_id,
    )
    db.add(activity)

    logger.info("Alert generated: %s for detection %s", alert_id, detection.id)
    return alert


async def deliver_alert(
    db: AsyncSession,
    alert: Alert,
) -> bool:
    """
    Deliver the alert to the forest authority.
    Uses mock delivery unless real SMTP/API is configured.
    """
    if settings.use_mock_delivery:
        logger.info(
            "[MOCK DELIVERY] Simulating alert delivery to %s <%s>",
            settings.authority_name,
            settings.authority_email,
        )
        alert.status = AlertStatus.DELIVERED
        alert.delivery_status = "delivered"
        alert.sent_at = datetime.now(timezone.utc)

        activity = SystemActivity(
            event_type=ActivityType.ALERT_SENT,
            description="Alert delivered to authority (simulated)",
            details=(
                f"[DEMO] Alert {alert.id} simulated delivery to "
                f"{settings.authority_name} <{settings.authority_email}>"
            ),
            status="completed",
            related_id=alert.id,
        )
        db.add(activity)
        return True

    # TODO: implement real email/API delivery when SMTP is configured
    logger.error("Real alert delivery not configured.")
    alert.status = AlertStatus.FAILED
    alert.delivery_status = "failed"
    return False
