"""Automatic background pipeline for satellite processing, AI detection, and alerts."""

import logging
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import get_settings
from app.models.database_models import (
    ForestArea, SatelliteScene, Detection, SystemActivity, ActivityType
)
from app.services.satellite_service import get_latest_scene, copernicus_client
from app.services.preprocessing_service import preprocess_satellite_image
from app.ai.inference import run_inference
from app.services.change_detection_service import calculate_deforestation_ratio
from app.services.evidence_service import generate_evidence_package
from app.services.alert_service import generate_alert, deliver_alert

logger = logging.getLogger(__name__)
settings = get_settings()


def _temporal_companion_path(image_path: str | None) -> str | None:
    if not image_path or image_path == "mock":
        return None
    image = Path(image_path)
    temporal_image = image.with_name(f"{image.stem}_rgbnir.tif")
    return str(temporal_image) if temporal_image.is_file() else None


async def log_activity(db: AsyncSession, event_type: ActivityType, desc: str, details: str, status: str = "completed"):
    activity = SystemActivity(
        event_type=event_type, description=desc, details=details, status=status
    )
    db.add(activity)
    await db.flush()

async def process_forest_area(forest_area_id: str, db: AsyncSession):
    """
    Complete automatic pipeline:
    1. Search Copernicus
    2. Acquire Image
    3. Preprocess
    4. AI Inference
    5. Compare / Calculate Ratio
    6. Generate Evidence (Encrypt/Sign)
    7. Generate Alert
    """
    logger.info(f"Starting automatic pipeline for Forest Area: {forest_area_id}")

    try:
        # ── 1. Fetch Forest AOI ───────────────────────────────────────────────
        result = await db.execute(select(ForestArea).where(ForestArea.id == forest_area_id))
        area = result.scalar_one_or_none()
        if not area:
            logger.error(f"Forest Area {forest_area_id} not found.")
            return

        # ── 2. Automatic Satellite Data Search ────────────────────────────────
        await log_activity(db, ActivityType.SATELLITE_RECEIVED, "Searching for latest satellite scene...", f"AOI: {area.name}", "processing")
        
        scene_meta = await get_latest_scene(area.latitude, area.longitude, area.id)
        if not scene_meta:
            await log_activity(db, ActivityType.ERROR, "No satellite imagery available", f"Skipped processing for {area.name}", "failed")
            return

        # ── 3. Check if already processed ─────────────────────────────────────
        scene_id = scene_meta["scene_id"]
        existing = await db.execute(select(SatelliteScene).where(SatelliteScene.scene_id == scene_id))
        if existing.scalar_one_or_none():
            logger.info(f"Scene {scene_id} already processed. Skipping.")
            return

        # ── 4. Retrieve / Save Metadata ───────────────────────────────────────
        image_path = scene_meta["image_path"]
        
        # Find previous scene for comparison
        prev_result = await db.execute(
            select(SatelliteScene)
            .where(SatelliteScene.forest_area_id == area.id)
            .order_by(SatelliteScene.acquisition_date.desc())
            .limit(1)
        )
        prev_scene = prev_result.scalar_one_or_none()

        new_scene = SatelliteScene(
            id=f"SC-{scene_meta['scene_id'][:8]}",
            scene_id=scene_id,
            satellite=scene_meta["satellite"],
            acquisition_date=datetime.fromisoformat(scene_meta["acquisition_date"].replace("Z", "+00:00")),
            latitude=area.latitude,
            longitude=area.longitude,
            cloud_coverage=scene_meta["cloud_coverage"],
            image_path=image_path,
            processing_status="processing",
            previous_scene_id=prev_scene.scene_id if prev_scene else None,
            previous_date=prev_scene.acquisition_date if prev_scene else None,
            forest_area_id=area.id
        )
        db.add(new_scene)
        await db.flush()

        await log_activity(db, ActivityType.SATELLITE_RECEIVED, "Satellite scene acquired", f"Scene ID: {scene_id} | Cloud: {scene_meta['cloud_coverage']}%")

        # ── 5. Preprocessing ──────────────────────────────────────────────────
        await log_activity(db, ActivityType.PREPROCESSING, "Preprocessing satellite image", f"Image: {image_path}")
        preprocessed_result = preprocess_satellite_image(image_path, cloud_coverage=scene_meta["cloud_coverage"])
        if not preprocessed_result.valid:
            raise ValueError(f"Preprocessing failed: {preprocessed_result.message}")
        preprocessed_path = preprocessed_result.image_path

        # ── 6. AI Inference (YOLO) ────────────────────────────────────────────
        previous_temporal_path = _temporal_companion_path(
            prev_scene.image_path if prev_scene else None
        )
        current_temporal_path = _temporal_companion_path(image_path)
        await log_activity(
            db,
            ActivityType.AI_INFERENCE,
            "Starting segmentation and temporal inference",
            (
                "Using aligned four-band before/after imagery"
                if previous_temporal_path and current_temporal_path
                else "Temporal comparison unavailable until an aligned before/after pair exists"
            ),
        )
        inference_result = run_inference(
            image_path=preprocessed_path,
            forest_area=area.total_area,
            previous_temporal_image_path=previous_temporal_path,
            current_temporal_image_path=current_temporal_path,
        )

        # ── 7. Deforestation Detection & Ratio Calculation ────────────────────
        if inference_result.deforestation_detected:
            import uuid
            
            # Calculate actual ratio (using AI area and total AOI area)
            detected_affected_area = inference_result.affected_area
            ratio = (detected_affected_area / area.total_area) * 100.0 if area.total_area > 0 else 0.0

            detection = Detection(
                id=f"DT-{datetime.now(timezone.utc).year}-{uuid.uuid4().hex[:6].upper()}",
                forest_area_id=area.id,
                satellite_scene_id=new_scene.id,
                satellite="Sentinel-2",
                scene_id=scene_id,
                previous_scene_id=prev_scene.scene_id if prev_scene else None,
                latitude=area.latitude,
                longitude=area.longitude,
                deforestation_ratio=ratio,
                affected_area=detected_affected_area,
                total_forest_area=area.total_area,
                previous_forest_area=area.total_area,
                current_forest_area=area.total_area - detected_affected_area,
                confidence=inference_result.confidence,
                ai_model=inference_result.model_name,
                model_version=inference_result.model_version,
                bounding_boxes=[
                    {"x": b.x, "y": b.y, "width": b.width, "height": b.height,
                     "confidence": b.confidence, "label": b.label}
                    for b in inference_result.bounding_boxes
                ],
                current_image_url=image_path,
                previous_image_url=prev_scene.image_path if prev_scene else None,
                status="detected"
            )
            db.add(detection)
            await db.flush()

            await log_activity(db, ActivityType.DEFORESTATION_DETECTED, "Deforestation detected", f"Detected {detected_affected_area}ha ({ratio:.1f}%)")

            # ── 8. Evidence Generation (Encryption + Digital Signature) ───────
            evidence = await generate_evidence_package(db=db, detection=detection)
            await log_activity(db, ActivityType.EVIDENCE_GENERATED, "Evidence generated & secured", f"ID: {evidence.id} | Encrypted: {evidence.encrypted} | Signed: {evidence.signed}")

            # ── 9. Alert Generation ───────────────────────────────────────────
            alert = await generate_alert(
                db=db, detection=detection, evidence_id=evidence.id,
                encryption_key_id=None, signature_hash=evidence.evidence_hash
            )
            await deliver_alert(db=db, alert=alert)

            new_scene.processing_status = "completed"
            area.forest_status = "deforestation_detected"
            area.last_change = datetime.now(timezone.utc)
            area.last_scan = datetime.now(timezone.utc)
            
            await db.commit()
            logger.info(f"Pipeline completed successfully. Alert {alert.id} generated.")
        else:
            new_scene.processing_status = "completed"
            area.forest_status = "normal"
            area.last_scan = datetime.now(timezone.utc)
            await log_activity(db, ActivityType.YOLO_DETECTION, "No deforestation detected", "AOI remains intact")
            await db.commit()
            logger.info("Pipeline completed successfully. No deforestation detected.")

    except Exception as exc:
        logger.error(f"Pipeline failed: {exc}")
        await log_activity(db, ActivityType.ERROR, "Pipeline execution failed", str(exc), "failed")
        await db.commit()
