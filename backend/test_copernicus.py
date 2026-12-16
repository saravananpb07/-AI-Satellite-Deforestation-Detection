import asyncio
import sys
from app.services.satellite_service import copernicus_client

async def main():
    try:
        token = await copernicus_client.get_token()
        print("SUCCESS:", token)
    except Exception as e:
        print("ERROR:", str(e))
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
