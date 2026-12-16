"""Evidence API routes."""

import logging
from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.models.database_models import Evidence, Detection
from app.models.schemas import EvidenceResponse, Coordinates
from app.services.evidence_service import generate_evidence_package

router = APIRouter()
logger = logging.getLogger(__name__)

_MOCK_EVIDENCE = [
    {
        "id": "EV-2026-001", "alertId": "DF-2026-001",
        "generatedAt": "2026-09-23T14:32:20Z",
        "previousImage": "/api/satellite/images/2020_rgb",
        "currentImage": "/api/satellite/images/2021_rgb",
        "changeImage": "/api/satellite/images/temporal_change",
        "detectionMap": "/api/satellite/images/loss_0008_overlay",
        "location": "Nilgiri Biosphere Reserve - Zone A",
        "coordinates": {"lat": 11.4916, "lng": 76.7337},
        "deforestationRatio": 18.7, "affectedArea": 23.3,
        "timestamp": "2026-09-23T14:32:15Z", "satellite": "Sentinel-2",
        "previousSceneDate": "2020-01-22T05:21:11Z",
        "currentSceneDate": "2021-02-02T05:10:31Z",
        "changePercentage": 18.7, "packageStatus": "generated",
        "encrypted": True, "signed": True,
        "evidenceSource": "satellite_analysis",
    },
    {
        "id": "EV-2026-002", "alertId": "DF-2026-002",
        "generatedAt": "2026-09-23T08:10:05Z",
        "previousImage": None,
        "currentImage": None,
        "changeImage": None,
        "detectionMap": None,
        "location": "Mudumalai National Park - East Zone",
        "coordinates": {"lat": 11.5624, "lng": 76.6284},
        "deforestationRatio": 7.3, "affectedArea": 14.8,
        "timestamp": "2026-09-23T08:10:00Z", "satellite": "Landsat-8",
        "previousSceneDate": "2026-09-06T09:41:00Z",
        "currentSceneDate": "2026-09-22T09:41:00Z",
        "changePercentage": 7.3, "packageStatus": "generated",
        "encrypted": True, "signed": True,
    },
]


def _db_to_response(ev: Evidence) -> EvidenceResponse:
    is_simulated = (
        (ev.detection_id or "").startswith("DT-DEMO-")
        or "images.unsplash.com" in (ev.previous_image_url or "")
    )
    return EvidenceResponse(
        id=ev.id, alertId=ev.alert_id, detectionId=ev.detection_id, generatedAt=ev.generated_at,
        previousImage=ev.previous_image_url, currentImage=ev.current_image_url,
        changeImage=ev.change_image_url, detectionMap=ev.detection_map_url,
        location=ev.location,
        coordinates=Coordinates(lat=ev.latitude or 0, lng=ev.longitude or 0),
        deforestationRatio=ev.deforestation_ratio, affectedArea=ev.affected_area,
        timestamp=ev.created_at,
        satellite=ev.satellite.value if hasattr(ev.satellite, "value") else str(ev.satellite or ""),
        previousSceneDate=ev.previous_scene_date, currentSceneDate=ev.current_scene_date,
        changePercentage=ev.deforestation_ratio,
        packageStatus=ev.package_status or "generated",
        encrypted=ev.encrypted, signed=ev.signed,
        evidenceSource="simulated_demo" if is_simulated else "satellite_analysis",
    )


@router.get("", response_model=List[EvidenceResponse], summary="List all evidence packages")
async def list_evidence(response: Response, db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(select(Evidence).order_by(Evidence.generated_at.desc()))
        items = result.scalars().all()
        if items:
            response.headers["X-Data-Source"] = "database"
            records = [_db_to_response(e) for e in items]
            if not any(r.id == "EV-2026-001" for r in records):
                records.append(EvidenceResponse(**_MOCK_EVIDENCE[0]))
            return records
    except Exception as exc:
        logger.warning("DB error, returning mock evidence: %s", exc)
    response.headers["X-Data-Source"] = "demo_fallback"
    return _MOCK_EVIDENCE


_DEMO_IMAGES_DIR = Path("data/demo_images")
_DEMO_IMAGE_ALLOWLIST = {
    "before": _DEMO_IMAGES_DIR / "demo_before.png",
    "after": _DEMO_IMAGES_DIR / "demo_after.png",
}


@router.get("/demo-images/{image_key}", summary="Serve local simulated demo before/after PNG")
async def get_demo_evidence_image(image_key: str):
    path = _DEMO_IMAGE_ALLOWLIST.get(image_key)
    if path is None or not path.is_file():
        raise HTTPException(status_code=404, detail=f"Demo evidence image '{image_key}' unavailable")
    return FileResponse(path, media_type="image/png")


@router.get("/{evidence_id}", summary="Get evidence package by ID")
async def get_evidence(evidence_id: str, db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(select(Evidence).where(Evidence.id == evidence_id))
        ev = result.scalar_one_or_none()
        if ev:
            return _db_to_response(ev)
    except Exception as exc:
        logger.warning("DB error: %s", exc)
    mock = next((e for e in _MOCK_EVIDENCE if e["id"] == evidence_id), None)
    if not mock:
        raise HTTPException(status_code=404, detail=f"Evidence '{evidence_id}' not found")
    return mock


@router.post("/generate/{detection_id}", summary="Generate evidence package for a detection")
async def generate_evidence(detection_id: str, db: AsyncSession = Depends(get_db)):
    """
    Generate a complete evidence package (hash, encrypt, sign) for a detection.
    """
    result = await db.execute(select(Detection).where(Detection.id == detection_id))
    detection = result.scalar_one_or_none()
    if not detection:
        raise HTTPException(status_code=404, detail=f"Detection '{detection_id}' not found")

    evidence = await generate_evidence_package(db=db, detection=detection)
    return {
        "evidenceId": evidence.id,
        "status": "generated",
        "encrypted": evidence.encrypted,
        "signed": evidence.signed,
        "hash": evidence.evidence_hash[:16] + "..." if evidence.evidence_hash else None,
    }
