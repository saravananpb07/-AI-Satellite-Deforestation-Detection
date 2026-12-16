"""Detections API routes — AI inference results and before/after comparison."""

import json
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.models.database_models import Detection, ForestArea, SatelliteScene, SystemActivity, ActivityType
from app.models.schemas import (
    DetectionResponse, DetectionComparisonResponse, AnalyzeRequest,
    AnalyzeResponse, BoundingBox, Coordinates,
)
from app.ai.inference import run_inference
from app.services.change_detection_service import calculate_deforestation_ratio

router = APIRouter()
logger = logging.getLogger(__name__)

# ── Mock detections (mirrors frontend mockData.js) ────────────────────────────
_MOCK_DETECTIONS = [
    {
        "id": "DT-2026-001", "alertId": "DF-2026-001", "forestAreaId": "FA-001",
        "detectionDate": "2026-09-23T14:32:15Z", "satellite": "Sentinel-2",
        "sceneId": "S2A_MSIL2A_20260923T051751", "previousSceneId": "S2A_MSIL2A_20260913T051751",
        "coordinates": {"lat": 11.4916, "lng": 76.7337},
        "deforestationRatio": 18.7, "affectedArea": 23.3,
        "totalForestArea": 124.5, "previousForestArea": 124.5, "currentForestArea": 101.2,
        "confidence": 94.2, "aiModel": "CNN + YOLOv8", "modelVersion": "v1.0",
        "boundingBoxes": [
            {"x": 152, "y": 89, "width": 210, "height": 180, "confidence": 96.1, "label": "Deforestation"},
            {"x": 380, "y": 220, "width": 140, "height": 120, "confidence": 92.4, "label": "Deforestation"},
            {"x": 55,  "y": 310, "width": 95,  "height": 85,  "confidence": 89.7, "label": "Deforestation"},
        ],
        "status": "alert_sent",
    },
    {
        "id": "DT-2026-002", "alertId": "DF-2026-002", "forestAreaId": "FA-004",
        "detectionDate": "2026-09-23T07:58:00Z", "satellite": "Landsat-8",
        "sceneId": "LC08_L2SP_144052_20260922", "previousSceneId": "LC08_L2SP_144052_20260906",
        "coordinates": {"lat": 11.5624, "lng": 76.6284},
        "deforestationRatio": 7.3, "affectedArea": 14.8,
        "totalForestArea": 203.4, "previousForestArea": 203.4, "currentForestArea": 188.6,
        "confidence": 91.8, "aiModel": "CNN + YOLOv8", "modelVersion": "v1.0",
        "boundingBoxes": [
            {"x": 190, "y": 130, "width": 160, "height": 130, "confidence": 93.2, "label": "Deforestation"},
            {"x": 320, "y": 280, "width": 110, "height": 95,  "confidence": 88.5, "label": "Deforestation"},
        ],
        "status": "alert_sent",
    },
]


def _db_to_response(d: Detection) -> DetectionResponse:
    boxes = [BoundingBox(**b) for b in (d.bounding_boxes or [])]
    return DetectionResponse(
        id=d.id, alertId=d.alert_id, forestAreaId=d.forest_area_id,
        detectionDate=d.detection_date,
        satellite=d.satellite.value if hasattr(d.satellite, "value") else str(d.satellite),
        sceneId=d.scene_id, previousSceneId=d.previous_scene_id,
        coordinates=Coordinates(lat=d.latitude, lng=d.longitude),
        deforestationRatio=d.deforestation_ratio, affectedArea=d.affected_area,
        totalForestArea=d.total_forest_area, previousForestArea=d.previous_forest_area,
        currentForestArea=d.current_forest_area, confidence=d.confidence,
        aiModel=d.ai_model, modelVersion=d.model_version,
        boundingBoxes=boxes, status=d.status or "detected",
    )


@router.get("", response_model=List[DetectionResponse], summary="List all detections")
async def list_detections(db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(select(Detection).order_by(Detection.detection_date.desc()))
        detections = result.scalars().all()
        if detections:
            return [_db_to_response(d) for d in detections]
    except Exception as exc:
        logger.warning("DB error, returning mock detections: %s", exc)
    return _MOCK_DETECTIONS


_PHASE_I_RESULTS_PATH = Path("ai_training/unet_forest/review_reports/phase_i_five_year_persistence_2026-12-08/phase_i_temporal_results.json")
_PHASE_I_EVIDENCE_PNG = Path("ai_training/unet_forest/review_reports/phase_i_five_year_persistence_2026-12-08/loss_0008_5yr_rgb_strip.png")
_OBSERVATION_DATES = {
    "2020": "2020-01-22T05:21:11Z",
    "2021": "2021-02-02T05:10:31Z",
    "2022": "2022-01-06T05:22:09Z",
    "2025": "2025-01-22T05:11:51Z",
    "2026": "2026-01-22T05:10:19Z",
}


@router.get("/validated-persistence", summary="Get validated 5-year persistence analysis (Phase I)")
async def get_validated_persistence():
    """Return sanitized Phase I five-year persistence results without exposing local filesystem paths."""
    if not _PHASE_I_RESULTS_PATH.is_file():
        raise HTTPException(status_code=404, detail="Validated persistence results unavailable")
    raw = json.loads(_PHASE_I_RESULTS_PATH.read_text(encoding="utf-8"))
    yearly = raw.get("yearly_results", {})
    ps = raw.get("persistence_summary", {})
    timeline = []
    for yr in ("2020", "2021", "2022", "2025", "2026"):
        if yr not in yearly:
            continue
        c = yearly[yr]["loss_0008"]
        timeline.append({
            "year": yr,
            "observationDate": _OBSERVATION_DATES.get(yr),
            "forestProbability": c["mean_forest_prob"],
            "forestPixels": c["forest_px"],
            "nonForestPixels": c["nonforest_px"],
            "ndviMean": c["mean_ndvi"],
            "sclValidPixels": c["scl_valid_px"],
            "sclValidPct": c["scl_valid_pct"],
        })
    return {
        "candidateId": "LOSS-0008",
        "coordinates": {"lat": 11.52085, "lng": 76.515349},
        "affectedAreaHa": 1.2402,
        "classification": "TEMPORARY / SEASONAL CHANGE",
        "isDeforestationConfirmed": False,
        "status": "rejected_temporary_change",
        "persistentNonForestPixels": ps.get("persistent_nonforest_2021_to_2026_px", 0),
        "totalCandidatePixels": ps.get("loss_0008_all5_valid_px", 148),
        "validObservationCount": len(timeline),
        "evidenceImageUrl": "/api/detections/validated-persistence/evidence-image",
        "evaluatedAt": raw.get("evaluated_at_utc"),
        "timeline": timeline,
    }


@router.get("/validated-persistence/evidence-image", summary="Serve Phase I 5-year candidate evidence strip")
async def get_validated_persistence_image():
    if not _PHASE_I_EVIDENCE_PNG.is_file():
        raise HTTPException(status_code=404, detail="Evidence image unavailable")
    return FileResponse(_PHASE_I_EVIDENCE_PNG, media_type="image/png")


@router.get("/{detection_id}", response_model=DetectionResponse, summary="Get a detection by ID")
async def get_detection(detection_id: str, db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(select(Detection).where(Detection.id == detection_id))
        det = result.scalar_one_or_none()
        if det:
            return _db_to_response(det)
    except Exception as exc:
        logger.warning("DB error: %s", exc)
    mock = next((d for d in _MOCK_DETECTIONS if d["id"] == detection_id), None)
    if not mock:
        raise HTTPException(status_code=404, detail=f"Detection '{detection_id}' not found")
    return mock


@router.get("/{detection_id}/comparison", response_model=DetectionComparisonResponse,
            summary="Get before/after image comparison for a detection")
async def get_comparison(detection_id: str, db: AsyncSession = Depends(get_db)):
    """Returns previous image, current image, change map, and detection overlay for comparison."""
    try:
        result = await db.execute(select(Detection).where(Detection.id == detection_id))
        det = result.scalar_one_or_none()
        if det:
            boxes = [BoundingBox(**b) for b in (det.bounding_boxes or [])]
            return DetectionComparisonResponse(
                detectionId=det.id,
                previousImage=det.previous_image_url,
                currentImage=det.current_image_url,
                changeImage=det.change_image_url,
                detectionMap=det.detection_map_url,
                coordinates=Coordinates(lat=det.latitude, lng=det.longitude),
                previousDate=None, currentDate=det.detection_date,
                deforestationRatio=det.deforestation_ratio,
                affectedArea=det.affected_area,
                boundingBoxes=boxes,
            )
    except Exception as exc:
        logger.warning("DB error: %s", exc)

    # Mock fallback
    mock = next((d for d in _MOCK_DETECTIONS if d["id"] == detection_id), None)
    if not mock:
        raise HTTPException(status_code=404, detail=f"Detection '{detection_id}' not found")

    return DetectionComparisonResponse(
        detectionId=mock["id"],
        previousImage="https://images.unsplash.com/photo-1440342359743-84fcb8c21f21?w=800&h=500&fit=crop",
        currentImage="https://images.unsplash.com/photo-1518531933037-91b2f5f229cc?w=800&h=500&fit=crop",
        changeImage="https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=800&h=500&fit=crop",
        detectionMap="https://images.unsplash.com/photo-1476610182048-b716b8518aae?w=800&h=500&fit=crop",
        coordinates=Coordinates(**mock["coordinates"]),
        previousDate=None,
        currentDate=datetime.fromisoformat(mock["detectionDate"].replace("Z", "+00:00")),
        deforestationRatio=mock["deforestationRatio"],
        affectedArea=mock["affectedArea"],
        boundingBoxes=[BoundingBox(**b) for b in mock["boundingBoxes"]],
    )


@router.post("/analyze", response_model=AnalyzeResponse, summary="Run AI analysis on a satellite scene")
async def analyze_scene(payload: AnalyzeRequest, db: AsyncSession = Depends(get_db)):
    """
    Trigger the full AI inference pipeline for a satellite scene.
    If the trained model is not available, returns a mock result clearly labelled as demo data.
    """
    job_id = f"JOB-{uuid.uuid4().hex[:8].upper()}"
    logger.info("Analysis job %s started for scene %s", job_id, payload.scene_id)

    # Run inference (mock or real)
    result = run_inference(image_path=payload.image_url or "mock", forest_area=124.5)

    if not result.deforestation_detected:
        return AnalyzeResponse(jobId=job_id, status="completed", message="No deforestation detected")

    # Persist detection to DB
    try:
        detection = Detection(
            id=f"DT-{datetime.now(timezone.utc).year}-{uuid.uuid4().hex[:4].upper()}",
            forest_area_id=payload.forest_area_id,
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
        # Log activity
        for etype, desc, det in [
            (ActivityType.AI_INFERENCE, "AI inference completed", f"Job: {job_id}"),
            (ActivityType.YOLO_DETECTION, "YOLOv8 detection completed",
             f"{len(result.bounding_boxes)} region(s) detected"),
            (ActivityType.DEFORESTATION_DETECTED, "Deforestation confirmed",
             f"Ratio: {result.deforestation_ratio}%, Area: {result.affected_area} ha"),
            (ActivityType.RATIO_CALCULATED, "Deforestation ratio calculated",
             f"Ratio: {result.deforestation_ratio}%, Affected: {result.affected_area} ha"),
        ]:
            db.add(SystemActivity(event_type=etype, description=desc, details=det,
                                  status="completed", related_id=detection.id))
        await db.flush()
        return AnalyzeResponse(
            jobId=job_id, status="completed",
            detection=_db_to_response(detection),
            message=result.message,
        )
    except Exception as exc:
        logger.error("Failed to persist detection: %s", exc)
        return AnalyzeResponse(jobId=job_id, status="completed", message=result.message)
