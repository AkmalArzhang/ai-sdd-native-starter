import os
from collections.abc import AsyncIterator, Callable
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from pydantic import SecretStr

from app.config import Settings
from app.database import connect_mongo
from app.main import create_app

WEB_ORIGIN = "https://web.example.test"
CLERK_ISSUER = "https://clerk.example.test"
WEBHOOK_SECRET = "whsec_dGVzdC1zaWduaW5nLWtleQ=="


@pytest.fixture(scope="session")
def signing_key() -> rsa.RSAPrivateKey:
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


@pytest.fixture
def token(signing_key: rsa.RSAPrivateKey) -> Callable[..., str]:
    def issue(subject: str, **overrides: str | datetime | int) -> str:
        now = datetime.now(UTC)
        return jwt.encode(
            {
                "sub": subject,
                "sid": "sess_test",
                "iss": CLERK_ISSUER,
                "azp": WEB_ORIGIN,
                "iat": now,
                "nbf": now,
                "exp": now + timedelta(minutes=5),
                **overrides,
            },
            signing_key,
            algorithm="RS256",
        )

    return issue


@pytest.fixture
def settings(signing_key: rsa.RSAPrivateKey) -> Settings:
    public_key = signing_key.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
    )
    return Settings.model_construct(
        app_env="test",
        mongodb_uri=SecretStr(os.getenv("TEST_MONGODB_URI", "mongodb://127.0.0.1:27017")),
        mongodb_database=f"starter_test_{uuid4().hex}",
        cors_origins=[WEB_ORIGIN],
        clerk_secret_key=SecretStr("sk_test_placeholder"),
        clerk_issuer=CLERK_ISSUER,
        clerk_jwt_key=SecretStr(public_key.decode()),
        clerk_authorized_parties=[WEB_ORIGIN],
        clerk_webhook_signing_secret=SecretStr(WEBHOOK_SECRET),
    )


@pytest.fixture
def application(settings: Settings) -> FastAPI:
    return create_app(settings)


@pytest.fixture
async def client(settings: Settings, application: FastAPI) -> AsyncIterator[AsyncClient]:
    if not os.getenv("TEST_MONGODB_URI"):
        pytest.skip("Set TEST_MONGODB_URI or run make test to use local MongoDB.")
    try:
        async with application.router.lifespan_context(application):
            transport = ASGITransport(app=application)
            async with AsyncClient(transport=transport, base_url="http://test") as http:
                yield http
    finally:
        async with connect_mongo(settings) as mongo:
            await mongo.drop_database(settings.mongodb_database)
