from beanie import init_beanie
from pymongo import AsyncMongoClient
from pymongo.asynchronous.database import AsyncDatabase

from app.config import Settings
from app.models.agent import AgentRun
from app.models.note import Note
from app.models.user import User

DOCUMENTS = [User, Note, AgentRun]


def connect_mongo(settings: Settings) -> AsyncMongoClient[dict[str, object]]:
    return AsyncMongoClient(
        settings.mongodb_uri.get_secret_value(),
        maxPoolSize=settings.mongodb_max_pool_size,
        serverSelectionTimeoutMS=3000,
        timeoutMS=5000,
        tz_aware=True,
    )


async def initialize_documents(
    database: AsyncDatabase[dict[str, object]], *, create_indexes: bool
) -> None:
    await database.command("ping")
    await init_beanie(database=database, document_models=DOCUMENTS, skip_indexes=not create_indexes)
