import socket
import httpx
import asyncio

# Test 1: Python DNS resolution using AF_INET (IPv4)
print("=== Test 1: Python IPv4 DNS ===")
try:
    results = socket.getaddrinfo('identity.dataspace.copernicus.eu', 443, socket.AF_INET)
    print(f"SUCCESS: {results}")
except Exception as e:
    print(f"FAIL: {e}")

# Test 2: Python DNS resolution using default (may pick IPv6)
print("\n=== Test 2: Python Default DNS ===")
try:
    results = socket.getaddrinfo('identity.dataspace.copernicus.eu', 443)
    for r in results:
        print(f"  Family: {r[0].name}, Address: {r[4]}")
except Exception as e:
    print(f"FAIL: {e}")

# Test 3: Direct httpx connection to Copernicus identity token endpoint (no credentials)
print("\n=== Test 3: httpx HTTPS connect ===")
async def test_https():
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                "https://identity.dataspace.copernicus.eu/auth/realms/CDSE/protocol/openid-connect/token",
                data={}
            )
            print(f"HTTP Status: {resp.status_code}")
            print(f"Response snippet: {resp.text[:150]}")
    except Exception as e:
        print(f"FAIL: {type(e).__name__}: {e}")

asyncio.run(test_https())
