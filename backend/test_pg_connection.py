import asyncio
import sys
import logging
from sqlalchemy import text, select
from app.database.connection import engine, init_db, AsyncSessionLocal
from app.models.database_models import ForestArea, SatelliteScene
from app.config.settings import get_settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_database():
    settings = get_settings()
    logger.info(f"Using DB URL: {settings.database_url}")
    
    try:
        # Test 1: Simple SELECT 1
        logger.info("Testing connection with SELECT 1...")
        async with engine.begin() as conn:
            result = await conn.execute(text("SELECT 1"))
            assert result.scalar() == 1
        logger.info("SELECT 1 successful.")

        # Test 2: Run schema setup (create tables)
        logger.info("Running schema initialization (init_db)...")
        await init_db()
        logger.info("Schema initialized successfully.")

        # Test 3: Query ForestArea and SatelliteScene
        logger.info("Testing model queries...")
        async with AsyncSessionLocal() as session:
            # Query ForestArea
            fa_result = await session.execute(select(ForestArea).limit(1))
            fa_record = fa_result.scalar_one_or_none()
            logger.info(f"ForestArea query successful. Record found: {fa_record is not None}")

            # Query SatelliteScene
            ss_result = await session.execute(select(SatelliteScene).limit(1))
            ss_record = ss_result.scalar_one_or_none()
            logger.info(f"SatelliteScene query successful. Record found: {ss_record is not None}")

        print("\n--- ALL TESTS PASSED ---")

    except Exception as e:
        logger.error(f"Database test failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(test_database())
