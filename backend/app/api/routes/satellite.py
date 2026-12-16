"""Satellite scenes routes."""

import logging
from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.models.database_models import SatelliteScene
from app.models.schemas import SatelliteSceneResponse, Coordinates
from app.services.satellite_service import get_mock_scenes, get_mock_scene

router = APIRouter()
logger = logging.getLogger(__name__)

_PHASE_G_VIS = Path("ai_training/unet_forest/review_reports/phase_g_temporal_reevaluation_2026-12-06/visual_comparison")
_PHASE_G2_VIS = Path("ai_training/unet_forest/review_reports/phase_g2_independent_audit_2026-12-06/visualizations")

_SATELLITE_IMAGE_ALLOWLIST = {
    "2020_rgb": _PHASE_G_VIS / "01_rgb_2020_01_22.png",
    "2021_rgb": _PHASE_G_VIS / "02_rgb_2021_02_02.png",
    "forest_mask_2020": _PHASE_G_VIS / "07_forest_mask_2020.png",
    "forest_mask_2021": _PHASE_G_VIS / "08_forest_mask_2021.png",
    "temporal_change": _PHASE_G_VIS / "09_temporal_change_scl_filtered.png",
    "loss_0008_overlay": _PHASE_G2_VIS / "07_loss_0008_overlay.png",
}


@router.get("/images/{image_key}", summary="Serve verified local Sentinel-2 or prediction PNG")
async def get_satellite_image(image_key: str):
    path = _SATELLITE_IMAGE_ALLOWLIST.get(image_key)
    if path is None or not path.is_file():
        raise HTTPException(status_code=404, detail=f"Satellite image '{image_key}' unavailable")
    return FileResponse(path, media_type="image/png")


def _db_to_response(s: SatelliteScene) -> SatelliteSceneResponse:
    sat_name = s.satellite.value if hasattr(s.satellite, "value") else str(s.satellite)
    is_s2 = sat_name == "Sentinel-2"
    return SatelliteSceneResponse(
        id=s.id,
        satellite=sat_name,
        sceneId=s.scene_id,
        acquisitionDate=s.acquisition_date,
        cloudCoverage=s.cloud_coverage,
        resolution=s.resolution,
        location=s.location,
        coordinates=Coordinates(lat=s.latitude, lng=s.longitude),
        processingStatus=s.processing_status.value if hasattr(s.processing_status, "value") else str(s.processing_status),
        previousSceneId=s.previous_scene_id,
        previousDate=s.previous_date,
        forestAreaId=s.forest_area_id,
        previousImageUrl="/api/satellite/images/2020_rgb" if is_s2 else None,
        currentImageUrl="/api/satellite/images/2021_rgb" if is_s2 else None,
    )


@router.get("/scenes", response_model=List[SatelliteSceneResponse], summary="List all satellite scenes")
async def list_scenes(response: Response, db: AsyncSession = Depends(get_db)):
    """Return all satellite scenes. Falls back to mock data if DB is empty."""
    try:
        result = await db.execute(select(SatelliteScene).order_by(SatelliteScene.acquisition_date.desc()))
        scenes = result.scalars().all()
        if scenes:
            response.headers["X-Data-Source"] = "database"
            return [_db_to_response(s) for s in scenes]
    except Exception as exc:
        logger.warning("DB error, returning mock satellite scenes: %s", exc)

    # Return mock scenes formatted to match the schema
    response.headers["X-Data-Source"] = "demo_fallback"
    mock = get_mock_scenes()
    return [
        SatelliteSceneResponse(
            id=s["id"],
            satellite=s["satellite"],
            sceneId=s["scene_id"],
            acquisitionDate=s["acquisition_date"],
            cloudCoverage=s["cloud_coverage"],
            resolution=s["resolution"],
            location=s.get("location"),
            coordinates=Coordinates(**s["coordinates"]),
            processingStatus=s["processing_status"],
            previousSceneId=s.get("previous_scene_id"),
            previousDate=s.get("previous_date"),
            forestAreaId=s.get("forest_area_id"),
            previousImageUrl="/api/satellite/images/2020_rgb" if s["satellite"] == "Sentinel-2" else None,
            currentImageUrl="/api/satellite/images/2021_rgb" if s["satellite"] == "Sentinel-2" else None,
        )
        for s in mock
    ]


@router.get("/scenes/{scene_id}", response_model=SatelliteSceneResponse, summary="Get a satellite scene")
async def get_scene(scene_id: str, db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(select(SatelliteScene).where(SatelliteScene.id == scene_id))
        scene = result.scalar_one_or_none()
        if scene:
            return _db_to_response(scene)
    except Exception as exc:
        logger.warning("DB error: %s", exc)

    mock = get_mock_scene(scene_id)
    if not mock:
        raise HTTPException(status_code=404, detail=f"Scene '{scene_id}' not found")
    return SatelliteSceneResponse(
        id=mock["id"], satellite=mock["satellite"], sceneId=mock["scene_id"],
        acquisitionDate=mock["acquisition_date"], cloudCoverage=mock["cloud_coverage"],
        resolution=mock["resolution"], location=mock.get("location"),
        coordinates=Coordinates(**mock["coordinates"]),
        processingStatus=mock["processing_status"],
        previousSceneId=mock.get("previous_scene_id"),
        previousDate=mock.get("previous_date"),
        forestAreaId=mock.get("forest_area_id"),
    )


@router.get("/latest", summary="Get latest satellite scene")
async def get_latest_scene():
    """Returns the most recently acquired satellite scene (mock in demo mode)."""
    scenes = get_mock_scenes()
    return scenes[0] if scenes else {"message": "No scenes available"}


@router.post("/process", summary="Trigger satellite image processing")
async def process_scene(payload: dict):
    """Legacy process trigger."""
    import uuid
    job_id = f"JOB-{uuid.uuid4().hex[:8].upper()}"
    return {"jobId": job_id, "status": "started", "message": "Processing pipeline initiated"}

@router.get("/latest/{forest_area_id}", summary="Get latest satellite scene for an AOI")
async def get_latest_aoi_scene(forest_area_id: str, db: AsyncSession = Depends(get_db)):
    """Automatically searches Copernicus for the latest imagery for a given Forest AOI."""
    from app.models.database_models import ForestArea
    from app.services.satellite_service import get_latest_scene
    
    result = await db.execute(select(ForestArea).where(ForestArea.id == forest_area_id))
    area = result.scalar_one_or_none()
    if not area:
        raise HTTPException(status_code=404, detail="Forest AOI not found")
        
    scene_meta = await get_latest_scene(area.latitude, area.longitude, area.id)
    if not scene_meta:
        raise HTTPException(status_code=404, detail="No imagery found for this AOI")
    
    return scene_meta

from fastapi import BackgroundTasks
from app.services.pipeline_service import process_forest_area

@router.post("/acquire/{forest_area_id}", summary="Trigger automatic background acquisition & AI")
async def acquire_and_process(forest_area_id: str, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    """
    Triggers the complete automated background pipeline:
    Copernicus -> Sentinel Hub AOI -> AI Inference -> Deforestation Check -> Alert
    """
    background_tasks.add_task(process_forest_area, forest_area_id, db)
    return {"message": "Background satellite acquisition and AI processing pipeline started.", "forest_area_id": forest_area_id}

