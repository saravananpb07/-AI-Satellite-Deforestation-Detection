"""Forest Areas CRUD routes."""

import logging
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.models.database_models import ForestArea, Detection, Alert
from app.models.schemas import ForestAreaCreate, ForestAreaUpdate, ForestAreaResponse, Coordinates

router = APIRouter()
logger = logging.getLogger(__name__)

# ── Mock seed data (mirrors frontend mockData.js exactly) ────────────────────
_MOCK_AREAS = [
    {"id":"FA-001","name":"Nilgiri Biosphere Reserve - Zone A","location":"Tamil Nadu, India",
     "coordinates":{"lat":11.4916,"lng":76.7337},"forestArea":124.5,"monitoringStatus":"active",
     "lastScan":"2026-09-23T08:15:00Z","lastChange":"2026-09-20T10:32:00Z",
     "status":"deforestation_detected","deforestation":18.7,"affectedArea":23.3,
     "satellite":"Sentinel-2","alertId":"DF-2026-001"},
    {"id":"FA-002","name":"Western Ghats Corridor - Sector 7","location":"Kerala, India",
     "coordinates":{"lat":10.8505,"lng":76.2711},"forestArea":289.2,"monitoringStatus":"active",
     "lastScan":"2026-09-23T09:45:00Z","lastChange":None,
     "status":"normal","deforestation":None,"affectedArea":None,
     "satellite":"Landsat-9","alertId":None},
    {"id":"FA-003","name":"Anamalai Tiger Reserve - Buffer Zone","location":"Tamil Nadu, India",
     "coordinates":{"lat":10.5672,"lng":76.9347},"forestArea":178.6,"monitoringStatus":"active",
     "lastScan":"2026-09-23T11:20:00Z","lastChange":"2026-09-22T14:10:00Z",
     "status":"monitoring","deforestation":None,"affectedArea":None,
     "satellite":"Sentinel-2","alertId":None},
    {"id":"FA-004","name":"Mudumalai National Park - East Zone","location":"Tamil Nadu, India",
     "coordinates":{"lat":11.5624,"lng":76.6284},"forestArea":203.4,"monitoringStatus":"active",
     "lastScan":"2026-09-23T07:30:00Z","lastChange":"2026-09-19T09:45:00Z",
     "status":"deforestation_detected","deforestation":7.3,"affectedArea":14.8,
     "satellite":"Landsat-8","alertId":"DF-2026-002"},
    {"id":"FA-005","name":"Silent Valley National Park","location":"Kerala, India",
     "coordinates":{"lat":11.078,"lng":76.456},"forestArea":152.8,"monitoringStatus":"active",
     "lastScan":"2026-09-23T10:05:00Z","lastChange":None,
     "status":"normal","deforestation":None,"affectedArea":None,
     "satellite":"Sentinel-2","alertId":None},
    {"id":"FA-006","name":"Agasthyamalai Biosphere Reserve","location":"Tamil Nadu/Kerala, India",
     "coordinates":{"lat":8.6279,"lng":77.2141},"forestArea":312.1,"monitoringStatus":"active",
     "lastScan":"2026-09-23T06:50:00Z","lastChange":None,
     "status":"normal","deforestation":None,"affectedArea":None,
     "satellite":"Landsat-9","alertId":None},
]


def _db_to_response(
    fa: ForestArea,
    latest_detection: Optional[Detection] = None,
    latest_alert: Optional[Alert] = None,
) -> ForestAreaResponse:
    fa_status = fa.forest_status.value if hasattr(fa.forest_status, "value") else str(fa.forest_status)
    deforestation = fa.deforestation_ratio
    affected = fa.affected_area
    last_scan = fa.last_scan
    last_change = fa.last_change
    alert_id = fa.alert_id

    if latest_detection is not None and deforestation is None:
        deforestation = latest_detection.deforestation_ratio
        affected = latest_detection.affected_area
        last_scan = last_scan or latest_detection.detection_date or latest_detection.created_at
        last_change = last_change or latest_detection.detection_date or latest_detection.created_at
        if fa_status == "normal":
            fa_status = "deforestation_detected"

    if latest_alert is not None and alert_id is None:
        alert_id = latest_alert.id

    return ForestAreaResponse(
        id=fa.id,
        name=fa.name,
        location=fa.location,
        coordinates=Coordinates(lat=fa.latitude, lng=fa.longitude),
        forestArea=fa.total_area,
        monitoringStatus=fa.monitoring_status.value if hasattr(fa.monitoring_status, "value") else str(fa.monitoring_status),
        lastScan=last_scan,
        lastChange=last_change,
        status=fa_status,
        deforestation=deforestation,
        affectedArea=affected,
        satellite=fa.satellite.value if hasattr(fa.satellite, "value") else str(fa.satellite),
        alertId=alert_id,
    )


@router.get("", response_model=List[ForestAreaResponse], summary="List all forest areas")
async def list_forest_areas(
    response: Response,
    status: Optional[str] = Query(None, description="Filter by status"),
    db: AsyncSession = Depends(get_db),
):
    """Returns all monitored forest areas. Falls back to seed data when DB is empty."""
    try:
        result = await db.execute(select(ForestArea))
        areas = result.scalars().all()
        if areas:
            det_res = await db.execute(
                select(Detection).order_by(Detection.detection_date.desc())
            )
            latest_det_by_area = {}
            for det in det_res.scalars().all():
                if det.forest_area_id not in latest_det_by_area:
                    latest_det_by_area[det.forest_area_id] = det

            al_res = await db.execute(
                select(Alert).order_by(Alert.timestamp.desc())
            )
            latest_al_by_area = {}
            for al in al_res.scalars().all():
                if al.forest_area_id and al.forest_area_id not in latest_al_by_area:
                    latest_al_by_area[al.forest_area_id] = al

            enriched = [
                _db_to_response(
                    a,
                    latest_detection=latest_det_by_area.get(a.id),
                    latest_alert=latest_al_by_area.get(a.id),
                )
                for a in areas
            ]
            if status:
                enriched = [a for a in enriched if a.status == status]
            response.headers["X-Data-Source"] = "database"
            return enriched
    except Exception as exc:
        logger.warning("DB error in list_forest_areas, returning mock: %s", exc)

    # Return mock data filtered by status if requested
    response.headers["X-Data-Source"] = "demo_fallback"
    data = _MOCK_AREAS
    if status:
        data = [a for a in data if a["status"] == status]
    return data


@router.get("/{area_id}", response_model=ForestAreaResponse, summary="Get a forest area by ID")
async def get_forest_area(area_id: str, db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(select(ForestArea).where(ForestArea.id == area_id))
        area = result.scalar_one_or_none()
        if area:
            return _db_to_response(area)
    except Exception as exc:
        logger.warning("DB error: %s", exc)

    mock = next((a for a in _MOCK_AREAS if a["id"] == area_id), None)
    if not mock:
        raise HTTPException(status_code=404, detail=f"Forest area '{area_id}' not found")
    return mock


@router.post("", response_model=ForestAreaResponse, status_code=201, summary="Create a forest area")
async def create_forest_area(body: ForestAreaCreate, db: AsyncSession = Depends(get_db)):
    area = ForestArea(
        name=body.name,
        location=body.location,
        latitude=body.latitude,
        longitude=body.longitude,
        total_area=body.total_area,
    )
    db.add(area)
    await db.flush()
    return _db_to_response(area)


@router.put("/{area_id}", response_model=ForestAreaResponse, summary="Update a forest area")
async def update_forest_area(area_id: str, body: ForestAreaUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ForestArea).where(ForestArea.id == area_id))
    area = result.scalar_one_or_none()
    if not area:
        raise HTTPException(status_code=404, detail=f"Forest area '{area_id}' not found")
    if body.name is not None:
        area.name = body.name
    if body.location is not None:
        area.location = body.location
    await db.flush()
    return _db_to_response(area)


@router.delete("/{area_id}", status_code=204, summary="Delete a forest area")
async def delete_forest_area(area_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ForestArea).where(ForestArea.id == area_id))
    area = result.scalar_one_or_none()
    if not area:
        raise HTTPException(status_code=404, detail=f"Forest area '{area_id}' not found")
    await db.delete(area)
