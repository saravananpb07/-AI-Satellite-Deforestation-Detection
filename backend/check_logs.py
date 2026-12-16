import asyncio
from sqlalchemy import select
from app.database.connection import AsyncSessionLocal
from app.models.database_models import SystemActivity

async def check_logs():
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(SystemActivity).order_by(SystemActivity.timestamp.desc()).limit(5))
        logs = result.scalars().all()
        for log in logs:
            print(f"[{log.timestamp}] {log.event_type} | {log.status} | {log.description} | {log.details}")

if __name__ == "__main__":
    asyncio.run(check_logs())
