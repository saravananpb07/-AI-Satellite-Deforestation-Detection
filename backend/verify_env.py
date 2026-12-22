import os
from dotenv import load_dotenv

load_dotenv()

print("DEMO_MODE:", os.getenv("DEMO_MODE"))
print("USE_MOCK_SATELLITE:", os.getenv("USE_MOCK_SATELLITE"))
client_id = os.getenv("COPERNICUS_CLIENT_ID")
client_secret = os.getenv("COPERNICUS_CLIENT_SECRET")
print("COPERNICUS_CLIENT_ID:", "PRESENT" if client_id else "MISSING")
print("COPERNICUS_CLIENT_SECRET:", "PRESENT" if client_secret else "MISSING")
