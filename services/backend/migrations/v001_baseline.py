"""Version 001. Initialize collections and indexes for the starter schema."""

import asyncio

from app.config import Settings
from app.database import connect_mongo, initialize_documents


async def main() -> None:
    settings = Settings()
    async with connect_mongo(settings) as client:
        await initialize_documents(client[settings.mongodb_database], create_indexes=True)


if __name__ == "__main__":
    asyncio.run(main())
