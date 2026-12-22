import asyncio
import os
import sys
import logging
import traceback
from PIL import Image
from sqlalchemy import select
from app.database.connection import AsyncSessionLocal
from app.models.database_models import ForestArea, SatelliteScene, SystemActivity
from app.services.satellite_service import copernicus_client
from app.ai.inference import run_inference
from app.config.settings import get_settings

settings = get_settings()

async def main():
    async with AsyncSessionLocal() as db:
        try:
            # 1. Fetch ForestArea
            fa = await db.execute(select(ForestArea).limit(1))
            area = fa.scalar_one_or_none()
            if not area:
                print("FAILED: No ForestArea in DB.")
                return

            # 2. Sentinel-2 Search
            try:
                print("Searching imagery...")
                scene_meta = await copernicus_client.search_imagery(
                    lat=area.latitude, lng=area.longitude, max_cloud_cover=20.0, days_back=30
                )
                print(scene_meta)
            except Exception as e:
                print(f"FAILED: {e}")
                traceback.print_exc()
                return

        except Exception as e:
            print(f"ERROR: {e}")
            traceback.print_exc()
            return
            
if __name__ == "__main__":
    asyncio.run(main())
