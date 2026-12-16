"""Evidence package generation service."""

import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import get_settings
from app.models.database_models import Evidence, Detection, SystemActivity, ActivityType
from app.security.encryption import encrypt_evidence
from app.security.hashing import hash_evidence
from app.security.digital_signature import sign_evidence

logger = logging.getLogger(__name__)
settings = get_settings()

# Default simulated demo image URLs — replaced by real satellite images in production
_PLACEHOLDER_IMAGES = {
    "previous": "/api/evidence/demo-images/before",
    "current": "/api/evidence/demo-images/after",
    "change": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=600&h=400&fit=crop&q=80",
    "detection_map": "https://images.unsplash.com/photo-1476610182048-b716b8518aae?w=600&h=400&fit=crop&q=80",
}


async def generate_evidence_package(
    db: AsyncSession,
    detection: Detection,
) -> Evidence:
    """
    Generate, hash, encrypt, and sign an evidence package for a detection.

    Steps:
    1. Build evidence dict from detection data
    2. Compute SHA-256 hash
    3. Encrypt with AES-256-GCM
    4. Sign hash with RSA-4096
    5. Persist Evidence record
    """
    evidence_id = f"EV-{datetime.now(timezone.utc).year}-{uuid.uuid4().hex[:6].upper()}"
    now = datetime.now(timezone.utc)

    # Use real image URLs from detection if available, else placeholders
    prev_img = detection.previous_image_url or _PLACEHOLDER_IMAGES["previous"]
    curr_img = detection.current_image_url or _PLACEHOLDER_IMAGES["current"]
    change_img = detection.change_image_url or _PLACEHOLDER_IMAGES["change"]
    det_map = detection.detection_map_url or _PLACEHOLDER_IMAGES["detection_map"]

    evidence_payload = {
        "evidence_id": evidence_id,
        "detection_id": detection.id,
        "forest_area_id": detection.forest_area_id,
        "latitude": detection.latitude,
        "longitude": detection.longitude,
        "deforestation_ratio": detection.deforestation_ratio,
        "affected_area": detection.affected_area,
        "confidence": detection.confidence,
        "satellite": str(detection.satellite.value if hasattr(detection.satellite, 'value') else detection.satellite),
        "scene_id": detection.scene_id,
        "previous_scene_id": detection.previous_scene_id,
        "bounding_boxes": detection.bounding_boxes,
        "previous_image_url": prev_img,
        "current_image_url": curr_img,
        "change_image_url": change_img,
        "detection_map_url": det_map,
        "model_name": detection.ai_model,
        "model_version": detection.model_version,
        "timestamp": now.isoformat(),
    }

    # Step 2: Hash
    evidence_hash = hash_evidence(evidence_payload)
    logger.info("Evidence hash computed for %s: %s", evidence_id, evidence_hash[:16] + "...")

    # Step 3: Encrypt
    encrypted_b64, key_id = encrypt_evidence(evidence_payload)
    evidence_dir = Path(settings.evidence_data_dir)
    evidence_dir.mkdir(parents=True, exist_ok=True)
    encrypted_path = evidence_dir / f"{evidence_id}.enc"
    encrypted_path.write_text(encrypted_b64, encoding="utf-8")
    logger.info("Evidence %s encrypted (AES-256-GCM) to %s, key_id=%s", evidence_id, encrypted_path, key_id)

    # Step 4: Sign
    signature_b64, sig_algorithm = sign_evidence(evidence_hash)
    logger.info("Evidence %s signed (RSA-4096)", evidence_id)

    evidence = Evidence(
        id=evidence_id,
        detection_id=detection.id,
        generated_at=now,
        previous_image_url=prev_img,
        current_image_url=curr_img,
        change_image_url=change_img,
        detection_map_url=det_map,
        location=detection.forest_area.name if detection.forest_area else None,
        latitude=detection.latitude,
        longitude=detection.longitude,
        deforestation_ratio=detection.deforestation_ratio,
        affected_area=detection.affected_area,
        satellite=detection.satellite,
        package_status="generated",
        evidence_hash=evidence_hash,
        encrypted=True,
        encrypted_file_path=str(encrypted_path),
        signed=True,
        digital_signature=signature_b64,
    )
    db.add(evidence)

    # Log activities
    for event_type, description, details in [
        (ActivityType.EVIDENCE_GENERATED, "Evidence package generated",
         f"Evidence ID: {evidence_id} - Before/After images, location, metadata compiled"),
        (ActivityType.ENCRYPTION, "AES-256 encryption completed",
         f"Algorithm: AES-256-GCM, Key ID: {key_id}"),
        (ActivityType.SIGNATURE_GENERATED, "Digital signature generated",
         f"Algorithm: RSA-4096, Evidence hash signed"),
    ]:
        db.add(SystemActivity(
            event_type=event_type,
            description=description,
            details=details,
            status="completed",
            related_id=evidence_id,
        ))

    await db.flush()
    logger.info("Evidence package %s persisted", evidence_id)
    return evidence
