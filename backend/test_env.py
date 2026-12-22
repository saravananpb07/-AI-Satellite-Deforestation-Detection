import asyncio
from app.config.settings import get_settings

settings = get_settings()
print(f"DEMO_MODE: {settings.demo_mode}")
print(f"USE_MOCK_SATELLITE: {settings.use_mock_satellite}")
print(f"COPERNICUS_CLIENT_ID: {bool(settings.copernicus_client_id)}")
