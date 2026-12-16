"""Notification creation service."""

import logging
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database_models import Notification

logger = logging.getLogger(__name__)


async def create_notification(
    db: AsyncSession,
    type: str,
    message: str,
    alert_id: Optional[str] = None,
) -> Notification:
    """Insert a notification record into the database."""
    notif = Notification(
        type=type,
        message=message,
        alert_id=alert_id,
        timestamp=datetime.now(timezone.utc),
    )
    db.add(notif)
    await db.flush()
    logger.info("Notification created: [%s] %s", type, message)
    return notif
