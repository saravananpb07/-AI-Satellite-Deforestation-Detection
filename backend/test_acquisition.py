import asyncio
import logging
import sys
from sqlalchemy import select
from app.database.connection import AsyncSessionLocal
from app.models.database_models import ForestArea
from app.services.pipeline_service import process_forest_area

logging.basicConfig(level=logging.INFO)

async def test_acquisition_pipeline():
    async with AsyncSessionLocal() as db:
        # First ensure we have a ForestArea to test with
        fa = await db.execute(select(ForestArea).limit(1))
        forest_area = fa.scalar_one_or_none()
        
        if not forest_area:
            print("ERROR: No ForestArea found in the database. Cannot test.")
            sys.exit(1)
            
        print(f"Testing pipeline for Forest Area: {forest_area.id} ({forest_area.name})")
        
        try:
            await process_forest_area(forest_area.id, db)
        except Exception as e:
            print(f"PIPELINE EXCEPTION: {e}")
            sys.exit(1)

if __name__ == "__main__":
    asyncio.run(test_acquisition_pipeline())
