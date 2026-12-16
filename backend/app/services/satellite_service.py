"""Satellite data acquisition service integrating Copernicus Data Space Ecosystem API."""

import logging
import json
import socket
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import List, Optional, Tuple, Dict, Any

import httpx
from fastapi import HTTPException

from app.config.settings import get_settings

# Force IPv4 for all httpx clients to avoid intermittent IPv6 failures on this network.
# Python's getaddrinfo sometimes prefers the IPv6 NAT64 address (64:ff9b::...) which
# may not be reachable, causing ConnectError/ReadTimeout.
_IPv4_TRANSPORT = httpx.AsyncHTTPTransport(local_address="0.0.0.0")

logger = logging.getLogger(__name__)
settings = get_settings()

# ---------------------------------------------------------------------------
# Mock satellite data
# ---------------------------------------------------------------------------
MOCK_SCENES = [
    {
        "id": "S2-001",
        "scene_id": "S2A_MSIL2A_20260923T051751",
        "satellite": "Sentinel-2",
        "acquisition_date": "2026-09-23T05:17:51Z",
        "cloud_coverage": 8.2,
        "resolution": "10m",
        "location": "Nilgiri Biosphere Reserve - Zone A",
        "coordinates": {"lat": 11.4916, "lng": 76.7337},
        "processing_status": "completed",
        "previous_scene_id": "S2A_MSIL2A_20260913T051751",
        "previous_date": "2026-09-13T05:17:51Z",
        "forest_area_id": "FA-001",
        "image_path": "mock"
    }
]

def get_mock_scenes() -> List[dict]:
    logger.info("[DEMO] Returning mock satellite scenes")
    return MOCK_SCENES

def get_mock_scene(scene_id: str) -> Optional[dict]:
    return next((s for s in MOCK_SCENES if s["id"] == scene_id), None)

# ---------------------------------------------------------------------------
# Real Copernicus Integration
# ---------------------------------------------------------------------------
class CopernicusClient:
    def __init__(self):
        self.client_id = settings.copernicus_client_id
        self.client_secret = settings.copernicus_client_secret
        self.token_url = settings.copernicus_token_url
        self.catalogue_url = settings.copernicus_catalogue_url
        self.processing_url = settings.copernicus_processing_url
        self._access_token = None
        self._token_expiry = None

    async def get_token(self) -> str:
        """Fetch or return cached OAuth2 token from Copernicus."""
        if not self.client_id or not self.client_secret:
            raise ValueError("Copernicus credentials are not configured in environment variables.")

        if self._access_token and self._token_expiry and datetime.now(timezone.utc) < self._token_expiry:
            return self._access_token

        logger.info("Requesting new Copernicus access token...")
        async with httpx.AsyncClient(timeout=30.0, transport=_IPv4_TRANSPORT) as client:
            response = await client.post(
                self.token_url,
                data={
                    "grant_type": "client_credentials",
                    "client_id": self.client_id,
                    "client_secret": self.client_secret
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )

            if response.status_code != 200:
                logger.error(f"Copernicus Auth Failed: {response.text}")
                raise HTTPException(status_code=500, detail="Failed to authenticate with Copernicus Data Space.")

            data = response.json()
            self._access_token = data["access_token"]
            expires_in = data.get("expires_in", 3600)
            self._token_expiry = datetime.now(timezone.utc) + timedelta(seconds=expires_in - 60)
            return self._access_token

    def _get_bbox(self, lat: float, lng: float, distance_km: float = 2.5) -> Tuple[float, float, float, float]:
        """Calculate a simple bounding box around a coordinate. 1 deg lat is ~111km."""
        offset = distance_km / 111.0
        return (lng - offset, lat - offset, lng + offset, lat + offset)

    async def search_imagery(self, lat: float, lng: float, max_cloud_cover: float = 20.0, days_back: int = 30) -> Optional[Dict[str, Any]]:
        """
        Search the Copernicus OData Catalogue for the latest Sentinel-2 L2A scene.
        """
        token = await self.get_token()
        
        # Calculate time range
        end_date = datetime.now(timezone.utc)
        start_date = end_date - timedelta(days=days_back)
        start_str = start_date.strftime("%Y-%m-%dT%H:%M:%S.000Z")
        end_str = end_date.strftime("%Y-%m-%dT%H:%M:%S.000Z")
        
        # Point intersection for OData
        filter_query = (
            f"Collection/Name eq 'SENTINEL-2' and "
            f"Attributes/OData.CSC.StringAttribute/any(att:att/Name eq 'productType' and att/OData.CSC.StringAttribute/Value eq 'S2MSI2A') and "
            f"OData.CSC.Intersects(area=geography'SRID=4326;POINT({lng} {lat})') and "
            f"ContentDate/Start ge {start_str} and ContentDate/Start le {end_str} and "
            f"Attributes/OData.CSC.DoubleAttribute/any(att:att/Name eq 'cloudCover' and att/OData.CSC.DoubleAttribute/Value le {max_cloud_cover})"
        )

        async with httpx.AsyncClient(timeout=30.0, transport=_IPv4_TRANSPORT) as client:
            # We use top=1 and orderby ContentDate/Start desc to get the most recent valid scene
            response = await client.get(
                self.catalogue_url,
                params={"$filter": filter_query, "$top": 1, "$orderby": "ContentDate/Start desc"},
                headers={"Authorization": f"Bearer {token}"}
            )

            if response.status_code != 200:
                logger.error(f"Catalogue search failed: {response.text}")
                raise Exception("Failed to search Copernicus catalogue")

            data = response.json()
            if not data.get("value"):
                return None
            
            product = data["value"][0]
            
            # Extract cloud cover from attributes
            cloud_cover = 0.0
            for attr in product.get("Attributes", []):
                if attr.get("Name") == "cloudCover":
                    cloud_cover = attr.get("Value", 0.0)

            return {
                "scene_id": product["Name"],
                "product_id": product["Id"],
                "acquisition_date": product["ContentDate"]["Start"],
                "satellite": "Sentinel-2",
                "cloud_coverage": cloud_cover
            }

    async def acquire_aoi_image(self, lat: float, lng: float, date_str: str) -> str:
        """
        Use the Copernicus Sentinel Hub Processing API to download ONLY the clipped AOI.
        Returns the local file path where the image was saved.
        """
        token = await self.get_token()
        bbox = self._get_bbox(lat, lng, distance_km=2.5) # 5x5km bounding box
        
        # Simple True Color Evalscript
        evalscript = """
        //VERSION=3
        function setup() {
            return {
                input: ["B04", "B03", "B02", "dataMask"],
                output: { bands: 3 }
            };
        }
        function evaluatePixel(sample) {
            return [2.5 * sample.B04, 2.5 * sample.B03, 2.5 * sample.B02];
        }
        """

        # Convert date to start/end of that specific day
        acq_date = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        start_of_day = acq_date.strftime("%Y-%m-%dT00:00:00Z")
        end_of_day = acq_date.strftime("%Y-%m-%dT23:59:59Z")

        request_payload = {
            "input": {
                "bounds": {
                    "bbox": bbox,
                    "properties": {"crs": "http://www.opengis.net/def/crs/EPSG/0/4326"}
                },
                "data": [{
                    "type": "sentinel-2-l2a",
                    "dataFilter": {
                        "timeRange": {"from": start_of_day, "to": end_of_day}
                    }
                }]
            },
            "output": {
                "width": 640,
                "height": 640,
                "responses": [{"identifier": "default", "format": {"type": "image/jpeg"}}]
            },
            "evalscript": evalscript
        }

        async with httpx.AsyncClient(timeout=60.0, transport=_IPv4_TRANSPORT) as client:
            response = await client.post(
                self.processing_url,
                json=request_payload,
                headers={"Authorization": f"Bearer {token}", "Accept": "image/jpeg"}
            )

            if response.status_code != 200:
                logger.error(f"Processing API failed: {response.text}")
                raise Exception("Failed to acquire clipped image from Copernicus")

            # Save the image to disk
            save_dir = Path(settings.satellite_data_dir)
            save_dir.mkdir(parents=True, exist_ok=True)
            
            import uuid
            filename_stem = f"scene_{acq_date.strftime('%Y%m%d')}_{uuid.uuid4().hex[:6]}"
            filename = f"{filename_stem}.jpg"
            file_path = save_dir / filename
            
            with open(file_path, "wb") as f:
                f.write(response.content)

            temporal_path = save_dir / f"{filename_stem}_rgbnir.tif"
            await self.acquire_aoi_temporal_image(
                lat=lat,
                lng=lng,
                date_str=date_str,
                output_path=temporal_path,
            )
            return str(file_path)

    async def acquire_aoi_temporal_image(
        self,
        lat: float,
        lng: float,
        date_str: str,
        output_path: Path,
    ) -> str:
        """Acquire aligned B04/B03/B02/B08 reflectance bands as a GeoTIFF."""
        token = await self.get_token()
        bbox = self._get_bbox(lat, lng, distance_km=2.5)
        evalscript = """
        //VERSION=3
        function setup() {
            return {
                input: ["B04", "B03", "B02", "B08", "dataMask"],
                output: { bands: 4, sampleType: "UINT16" }
            };
        }
        function evaluatePixel(sample) {
            return [
                sample.B04 * 10000,
                sample.B03 * 10000,
                sample.B02 * 10000,
                sample.B08 * 10000
            ];
        }
        """
        acq_date = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        start_of_day = acq_date.strftime("%Y-%m-%dT00:00:00Z")
        end_of_day = acq_date.strftime("%Y-%m-%dT23:59:59Z")
        request_payload = {
            "input": {
                "bounds": {
                    "bbox": bbox,
                    "properties": {"crs": "http://www.opengis.net/def/crs/EPSG/0/4326"},
                },
                "data": [{
                    "type": "sentinel-2-l2a",
                    "dataFilter": {"timeRange": {"from": start_of_day, "to": end_of_day}},
                }],
            },
            "output": {
                "width": 167,
                "height": 167,
                "responses": [{
                    "identifier": "default",
                    "format": {"type": "image/tiff"},
                }],
            },
            "evalscript": evalscript,
        }
        async with httpx.AsyncClient(timeout=60.0, transport=_IPv4_TRANSPORT) as client:
            response = await client.post(
                self.processing_url,
                json=request_payload,
                headers={"Authorization": f"Bearer {token}", "Accept": "image/tiff"},
            )
            if response.status_code != 200:
                logger.error("Copernicus four-band processing failed: %s", response.text)
                raise RuntimeError("Failed to acquire Sentinel-2 four-band temporal image.")
            output_path.write_bytes(response.content)
        return str(output_path)

copernicus_client = CopernicusClient()

async def get_latest_scene(lat: float, lng: float, forest_area_id: str) -> Optional[dict]:
    """
    Main entry point for retrieving the latest imagery.
    Respects DEMO_MODE setting.
    """
    if settings.demo_mode or settings.use_mock_satellite:
        logger.info(f"DEMO_MODE is True. Returning mock satellite scene for AOI {forest_area_id}.")
        scenes = get_mock_scenes()
        return scenes[0] if scenes else None

    logger.info(f"REAL MODE: Searching Copernicus Data Space for lat:{lat}, lng:{lng}")
    try:
        scene_meta = await copernicus_client.search_imagery(lat, lng)
        if not scene_meta:
            logger.warning("No suitable Copernicus imagery found.")
            return None
        
        logger.info(f"Found suitable scene: {scene_meta['scene_id']}. Acquiring AOI clip...")
        
        image_path = await copernicus_client.acquire_aoi_image(
            lat=lat, lng=lng, date_str=scene_meta["acquisition_date"]
        )
        scene_meta["image_path"] = image_path
        
        return scene_meta
    except Exception as exc:
        logger.error(f"Copernicus integration failed: {exc}")
        raise HTTPException(status_code=502, detail=str(exc))
