from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.agents.assistant import configured_model
from app.config import Settings
from app.database import connect_mongo, initialize_documents
from app.exceptions import COMMON_ERRORS, register_error_handlers
from app.middleware.request_logging import log_request
from app.routers import agents, health, notes, users, webhooks


def create_app(settings: Settings | None = None) -> FastAPI:
    config = settings if settings is not None else Settings()

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        application.state.ai_model = configured_model(config)
        async with connect_mongo(config) as client:
            database = client[config.mongodb_database]
            await initialize_documents(database, create_indexes=config.app_env != "production")
            application.state.database = database
            yield

    application = FastAPI(
        title="AI Native Starter API",
        version="1.0.0",
        description="Private notes, Clerk user profiles and typed AI summaries.",
        responses=COMMON_ERRORS,
        lifespan=lifespan,
    )
    application.state.settings = config
    register_error_handlers(application)
    application.middleware("http")(log_request)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=config.cors_origins,
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
        expose_headers=["X-Request-ID"],
    )

    api = APIRouter(prefix="/api/v1")
    api.include_router(health.router)
    api.include_router(users.router)
    api.include_router(notes.router)
    api.include_router(agents.router)
    api.include_router(webhooks.router)
    application.include_router(api)
    return application
