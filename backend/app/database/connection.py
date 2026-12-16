"""Async PostgreSQL database connection using SQLAlchemy + asyncpg."""

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config.settings import get_settings

settings = get_settings()

engine = create_async_engine(
    settings.database_url,
    pool_size=settings.database_pool_size,
    max_overflow=settings.database_max_overflow,
    echo=settings.debug,
    future=True,
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


class Base(DeclarativeBase):
    """Declarative base for all ORM models."""
    pass


async def get_db() -> AsyncSession:
    """FastAPI dependency — yields an async database session."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db() -> None:
    """Create all tables. Called on application startup."""
    # Import all models so Base.metadata knows about them
    from app.models import database_models  # noqa: F401
    import logging
    logger = logging.getLogger(__name__)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        
    if settings.demo_mode:
        # Seed DEMO data if tables are empty
        async with AsyncSessionLocal() as session:
            from sqlalchemy import select
            result = await session.execute(select(database_models.ForestArea).limit(1))
            if not result.scalar_one_or_none():
                logger.info("DEMO_MODE is True and DB is empty. Seeding demo records...")
                demo_area = database_models.ForestArea(
                    id="FA-DEMO-001", name="[DEMO] Nilgiri Biosphere Reserve",
                    location="Tamil Nadu", latitude=11.4916, longitude=76.7337,
                    total_area=124.5, monitoring_status="active", forest_status="normal"
                )
                session.add(demo_area)
                await session.commit()
                logger.info("Demo records seeded successfully.")
