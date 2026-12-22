import asyncio
import os
import sys
import logging
from PIL import Image
from sqlalchemy import select
from app.database.connection import AsyncSessionLocal
from app.models.database_models import ForestArea, SatelliteScene, SystemActivity
from app.services.satellite_service import copernicus_client
from app.ai.inference import run_inference
from app.config.settings import get_settings

settings = get_settings()

async def main():
    report = {}
    
    async with AsyncSessionLocal() as db:
        try:
            # 1. Fetch ForestArea
            fa = await db.execute(select(ForestArea).limit(1))
            area = fa.scalar_one_or_none()
            if not area:
                print("FAILED: No ForestArea in DB.")
                return
            report["ForestArea ID"] = area.id
            report["AOI"] = f"lat:{area.latitude}, lng:{area.longitude}"

            # 2. Copernicus Auth
            try:
                token = await copernicus_client.get_token()
                report["Copernicus Auth"] = "SUCCESS (Token retrieved)"
            except Exception as e:
                report["Copernicus Auth"] = f"FAILED: {e}"
                print(report)
                return

            # 3. Sentinel-2 Search
            try:
                scene_meta = await copernicus_client.search_imagery(
                    lat=area.latitude, lng=area.longitude, max_cloud_cover=20.0, days_back=30
                )
                if not scene_meta:
                    report["Sentinel-2 Search"] = "FAILED: No scenes found"
                    print(report)
                    return
                report["Sentinel-2 Search"] = "SUCCESS"
                report["Selected Scene/Product ID"] = scene_meta["scene_id"]
                report["Acquisition Date"] = scene_meta["acquisition_date"]
                report["Cloud Coverage"] = f"{scene_meta['cloud_coverage']}%"
            except Exception as e:
                report["Sentinel-2 Search"] = f"FAILED: {e}"
                print(report)
                return

            # 4. Acquire AOI Image
            try:
                image_path = await copernicus_client.acquire_aoi_image(
                    lat=area.latitude, lng=area.longitude, date_str=scene_meta["acquisition_date"]
                )
                report["Image Acquisition"] = "SUCCESS"
                report["Actual Local File Path"] = image_path
                
                # Verify Image
                if os.path.exists(image_path) and os.path.getsize(image_path) > 0:
                    report["File Exists"] = "YES"
                    report["File Size"] = f"{os.path.getsize(image_path) / 1024:.2f} KB"
                    with Image.open(image_path) as img:
                        img.verify()
                    with Image.open(image_path) as img:
                        report["Image Readable"] = "YES"
                        report["Image Dimensions"] = f"{img.width}x{img.height}"
                        report["Image Format"] = img.format
                        report["Image Validation"] = "SUCCESS"
                else:
                    report["Image Validation"] = "FAILED: File missing or empty"
            except Exception as e:
                report["Image Acquisition"] = f"FAILED: {e}"
                print(report)
                return

            # 5. PostgreSQL SatelliteScene (We will test pipeline execution instead to verify actual logic)
            # We already confirmed pipeline fails at AI stage, so let's call the pipeline logic to verify DB updates
        except Exception as e:
            print(f"ERROR: {e}")
            return
            
    print("--- RAW REPORT ---")
    for k, v in report.items():
        print(f"{k}: {v}")

if __name__ == "__main__":
    asyncio.run(main())
