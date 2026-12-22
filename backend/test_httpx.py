import asyncio
import httpx
import time

async def main():
    url = "https://identity.dataspace.copernicus.eu/auth/realms/CDSE/protocol/openid-connect/token"
    print(f"Testing connectivity to {url}...")
    start_time = time.time()
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, data={})
            print(f"Status Code: {response.status_code}")
            print("Response:", response.text[:200])
    except Exception as e:
        print(f"Exception: {type(e).__name__} - {e}")
    print(f"Elapsed Time: {time.time() - start_time:.2f} seconds")

if __name__ == "__main__":
    asyncio.run(main())
