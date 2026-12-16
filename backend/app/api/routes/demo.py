"""Demo pipeline route — simulates the complete 10-step autonomous detection workflow."""

import logging
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.models.database_models import SystemActivity, ActivityType, Detection, ForestArea
from app.models.schemas import DemoRunResponse, DemoStep
from app.ai.inference import _run_mock_inference
from app.services.evidence_service import generate_evidence_package
from app.services.alert_service import generate_alert, deliver_alert

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/run", response_model=DemoRunResponse, summary="Run full autonomous detection demo")
async def run_demo(db: AsyncSession = Depends(get_db)):
    """
    Simulates the complete 10-step autonomous pipeline:
    1. Satellite image received
    2. Preprocessing
    3. AI inference
    4. YOLOv8 detection
    5. Deforestation detected
    6. Ratio calculated
    7. Evidence generated
    8. AES-256 encryption
    9. RSA-4096 digital signature
    10. Alert sent to authority

    All steps generate SystemActivity records and are visible in the activity timeline.
    Clearly labelled as DEMO — not real satellite data.
    """
    job_id = f"DEMO-{uuid.uuid4().hex[:8].upper()}"
    now = datetime.now(timezone.utc)
    steps: list[DemoStep] = []

    logger.info("[DEMO] Starting demo pipeline job %s", job_id)

    def make_step(n: int, etype: str, desc: str, details: str) -> DemoStep:
        return DemoStep(step=n, type=etype, description=desc,
                        status="completed", timestamp=datetime.now(timezone.utc), details=details)

    # ── Step 1: Satellite received ──────────────────────────────────────────
    steps.append(make_step(1, "satellite_received",
                           "Sentinel-2 satellite image received",
                           "[DEMO] Scene: S2A_MSIL2A_20260923T051751, Cloud: 8.2%"))

    # ── Step 2: Preprocessing ───────────────────────────────────────────────
    steps.append(make_step(2, "preprocessing",
                           "Image preprocessing completed",
                           "[DEMO] Atmospheric correction, band normalisation, resizing"))

    # ── Step 3 & 4: AI inference & YOLO detection ───────────────────────────
    result = _run_mock_inference(forest_area=124.5)
    steps.append(make_step(3, "ai_inference", "AI inference completed",
                           f"[DEMO] CNN + YOLOv8 | Confidence: {result.confidence}%"))
    steps.append(make_step(4, "yolo_detection", "YOLOv8 detection completed",
                           f"[DEMO] {len(result.bounding_boxes)} deforestation region(s) detected"))

    # ── Step 5 & 6: Detection + ratio ───────────────────────────────────────
    steps.append(make_step(5, "deforestation_detected", "Deforestation confirmed",
                           f"[DEMO] Location: 11.4916°N 76.7337°E — Nilgiri Biosphere Reserve"))
    steps.append(make_step(6, "ratio_calculated", "Deforestation ratio calculated",
                           f"[DEMO] Ratio: {result.deforestation_ratio}%, Affected: {result.affected_area} ha"))

    # ── Persist demo detection ───────────────────────────────────────────────
    detection_id = f"DT-DEMO-{uuid.uuid4().hex[:6].upper()}"
    alert_id = None
    evidence_id = None

    try:
        detection = Detection(
            id=detection_id,
            forest_area_id="FA-DEMO-001",
            satellite="Sentinel-2",
            latitude=11.4916, longitude=76.7337,
            deforestation_ratio=result.deforestation_ratio,
            affected_area=result.affected_area,
            total_forest_area=result.previous_forest_area,
            previous_forest_area=result.previous_forest_area,
            current_forest_area=result.current_forest_area,
            confidence=result.confidence,
            ai_model=result.model_name,
            model_version=result.model_version,
            bounding_boxes=[
                {"x": b.x, "y": b.y, "width": b.width, "height": b.height,
                 "confidence": b.confidence, "label": b.label}
                for b in result.bounding_boxes
            ],
            status="detected",
        )
        db.add(detection)
        await db.flush()
        await db.refresh(detection, attribute_names=["forest_area"])

        # ── Step 7: Evidence generation ──────────────────────────────────────
        evidence = await generate_evidence_package(db=db, detection=detection)
        evidence_id = evidence.id
        steps.append(make_step(7, "evidence_generated", "Evidence package generated",
                               f"[DEMO] ID: {evidence_id} — Before/After images, coordinates, metadata"))

        # ── Step 8 & 9 logged inside evidence_service ───────────────────────
        steps.append(make_step(8, "encryption", "AES-256 encryption completed",
                               f"[DEMO] Algorithm: AES-256-GCM"))
        steps.append(make_step(9, "signature_generated", "RSA-4096 digital signature generated",
                               f"[DEMO] Evidence signed with RSA-4096"))

        # ── Step 10: Alert generation and delivery ───────────────────────────
        alert = await generate_alert(
            db=db, detection=detection,
            evidence_id=evidence_id,
            encryption_key_id=None,
            signature_hash=evidence.evidence_hash,
        )
        await deliver_alert(db=db, alert=alert)
        alert_id = alert.id

        steps.append(make_step(10, "alert_sent", "Alert delivered to authority",
                               f"[DEMO] Alert {alert_id} → Tamil Nadu Forest Department (simulated)"))

        # ── Log all demo steps to activity table ─────────────────────────────
        for step in steps:
            db.add(SystemActivity(
                event_type=step.type,
                description=step.description,
                details=step.details,
                status="completed",
                related_id=detection_id,
            ))

        logger.info("[DEMO] Pipeline completed: detection=%s alert=%s evidence=%s",
                    detection_id, alert_id, evidence_id)

        return DemoRunResponse(
            jobId=job_id, status="completed", steps=steps,
            detectionId=detection_id, alertId=alert_id, evidenceId=evidence_id,
            message=(
                "[DEMO] Full autonomous pipeline executed successfully. "
                "All steps are simulated — not real satellite data or real authority delivery."
            ),
        )

    except Exception as exc:
        logger.error("[DEMO] Pipeline error: %s", exc)
        return DemoRunResponse(
            jobId=job_id, status="partial", steps=steps,
            detectionId=detection_id, alertId=alert_id, evidenceId=evidence_id,
            message=f"[DEMO] Pipeline completed with errors: {exc}",
        )
