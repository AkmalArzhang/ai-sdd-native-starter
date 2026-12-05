"""Apply the versioned database migrations in order."""

import asyncio

from migrations.v001_baseline import main as apply_baseline


async def migrate() -> None:
    await apply_baseline()


if __name__ == "__main__":
    asyncio.run(migrate())
