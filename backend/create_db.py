import asyncio
import sys
import asyncpg
from app.config.settings import get_settings

async def create_db():
    settings = get_settings()
    # The URL is something like: postgresql+asyncpg://postgres:saravanan#4455@localhost:5432/deforestation_db
    url = settings.database_url
    
    # Extract user, password, host, port
    # A simple string parse since we know the format
    try:
        # Strip scheme
        url_without_scheme = url.split("://")[1]
        credentials, rest = url_without_scheme.split("@")
        user, password = credentials.split(":")
        host_port, dbname = rest.split("/")
        host, port = host_port.split(":")
    except Exception as e:
        print(f"Error parsing database URL: {e}")
        sys.exit(1)

    print(f"Connecting to default 'postgres' database to create {dbname}...")
    try:
        # Connect to the default 'postgres' database to issue CREATE DATABASE
        conn = await asyncpg.connect(user=user, password=password, host=host, port=port, database='postgres')
        # Check if database exists
        exists = await conn.fetchval("SELECT 1 FROM pg_database WHERE datname = $1", dbname)
        if not exists:
            # We must not be in a transaction to run CREATE DATABASE
            await conn.execute(f'CREATE DATABASE "{dbname}"')
            print(f"Database {dbname} created successfully.")
        else:
            print(f"Database {dbname} already exists.")
        await conn.close()
    except Exception as e:
        print(f"Failed to create database: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(create_db())
