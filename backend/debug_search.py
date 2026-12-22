import asyncio
import traceback
from app.models.database_models import ForestArea
from sqlalchemy import select
from app.database.connection import AsyncSessionLocal
from app.services.satellite_service import copernicus_client

async def debug_search():
    async with AsyncSessionLocal() as db:
        fa = await db.execute(select(ForestArea).limit(1))
        area = fa.scalar_one_or_none()
        
        try:
            print("Fetching token...")
            token = await copernicus_client.get_token()
            print("Token acquired.")
            
            print("Searching imagery...")
            scene_meta = await copernicus_client.search_imagery(
                lat=area.latitude, lng=area.longitude, max_cloud_cover=100.0, days_back=180
            )
            print(f"Scene Meta: {scene_meta}")
        except Exception as e:
            print(f"EXCEPTION CAUGHT: {e}")
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(debug_search())
