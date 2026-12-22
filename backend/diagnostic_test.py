import asyncio
import os
import sys
import logging
from PIL import Image
from sqlalchemy import select
from app.database.connection import AsyncSessionLocal
from app.models.database_models import ForestArea, SatelliteScene
from app.services.satellite_service import copernicus_client
from app.ai.inference import run_inference
from app.config.settings import get_settings

settings = get_settings()

async def run_diagnostics():
    report = {}
    
    async with AsyncSessionLocal() as db:
        fa = await db.execute(select(ForestArea).limit(1))
        area = fa.scalar_one_or_none()
        if not area:
            print("ERROR: No ForestArea in DB.")
            return

        report["ForestArea ID"] = area.id
        report["AOI"] = f"lat:{area.latitude}, lng:{area.longitude}"

        # 2. Copernicus Auth
        print("Testing Copernicus Authentication...")
        try:
            token = await copernicus_client.get_token()
            report["Copernicus Auth"] = "PASS"
            report["Auth HTTP Result"] = "200 OK (Token retrieved)"
        except Exception as e:
            report["Copernicus Auth"] = "FAIL"
            report["Auth HTTP Result"] = str(e)
            print(report)
            return

        # 3. Sentinel-2 Catalogue Search
        print("Searching Sentinel-2 Catalogue...")
        try:
            # Expand search criteria to ensure we find a scene for the acquisition test
            scene_meta = await copernicus_client.search_imagery(
                lat=area.latitude, lng=area.longitude, max_cloud_cover=100.0, days_back=180
            )
            if not scene_meta:
                report["Sentinel-2 Search"] = "FAIL: No matching scenes found."
                print(report)
                return
                
            report["Sentinel-2 Search"] = "PASS"
            report["Date range"] = "180 days"
            report["Cloud threshold"] = "100.0%"
            report["Selected scene/product ID"] = scene_meta["scene_id"]
            report["Acquisition date"] = scene_meta["acquisition_date"]
            report["Cloud coverage"] = f"{scene_meta['cloud_coverage']}%"
        except Exception as e:
            report["Sentinel-2 Search"] = f"FAIL: {e}"
            print(report)
            return

        # 4. Real Image Acquisition
        print("Acquiring Image...")
        try:
            image_path = await copernicus_client.acquire_aoi_image(
                lat=area.latitude, lng=area.longitude, date_str=scene_meta["acquisition_date"]
            )
            report["Real Image Acquisition"] = "PASS"
            report["Actual local file path"] = image_path
            
            # Validate Image
            if os.path.exists(image_path):
                report["File exists"] = "YES"
                report["File size"] = f"{os.path.getsize(image_path) / 1024:.2f} KB"
                with Image.open(image_path) as img:
                    img.verify()
                with Image.open(image_path) as img:
                    report["Image readable"] = "YES"
                    report["Image dimensions"] = f"{img.width}x{img.height}"
                    report["Image format"] = img.format
            else:
                report["File exists"] = "NO"
        except Exception as e:
            report["Real Image Acquisition"] = f"FAIL: {e}"
            print(report)
            return
            
    print("\n--- DIAGNOSTICS COMPLETE ---")
    for k, v in report.items():
        print(f"{k}: {v}")

if __name__ == "__main__":
    asyncio.run(run_diagnostics())
