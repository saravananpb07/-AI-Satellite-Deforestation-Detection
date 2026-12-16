import asyncio
import sys
from sqlalchemy import text
from app.database.connection import engine

async def main():
    try:
        async with engine.begin() as conn:
            await conn.execute(text("SELECT 1"))
        print("SUCCESS: Database connected")
    except Exception as e:
        print(f"ERROR: Database connection failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
