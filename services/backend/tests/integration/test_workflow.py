import asyncio
import json
from collections.abc import Callable
from datetime import UTC, datetime, timedelta

import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from pydantic_ai.models.test import TestModel
from svix.webhooks import Webhook

from app.clients.clerk import ClerkProfile
from app.config import Settings
from app.models.agent import AgentRun
from app.models.user import User
from app.services import users
from app.services.users import upsert_profile


async def test_real_mongo_readiness(client: AsyncClient) -> None:
    response = await client.get("/api/v1/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert response.headers["X-Request-ID"]


async def test_clerk_token_validation_and_concurrent_signup(
    client: AsyncClient, token: Callable[..., str], monkeypatch: pytest.MonkeyPatch
) -> None:
    async def profile(clerk_id: str, _: Settings) -> ClerkProfile:
        return ClerkProfile(id=clerk_id, first_name="Taylor", updated_at=100)

    monkeypatch.setattr(users, "fetch_profile", profile)
    path = "/api/v1/users/me"
    unauthenticated = await client.get(path)
    assert unauthenticated.status_code == 401
    assert unauthenticated.json()["error"]["code"] == "missing_session"

    for claims in (
        {"iss": "https://wrong.example.test"},
        {"azp": "https://wrong.example.test"},
        {"exp": datetime.now(UTC) - timedelta(minutes=3)},
    ):
        response = await client.get(
            path, headers={"Authorization": f"Bearer {token('user_alice', **claims)}"}
        )
        assert response.status_code == 401

    headers = {"Authorization": f"Bearer {token('user_alice')}"}
    profiles = await asyncio.gather(*(client.get(path, headers=headers) for _ in range(5)))
    assert all(profile.status_code == 200 for profile in profiles)
    assert {profile.json()["id"] for profile in profiles} == {profiles[0].json()["id"]}
    assert await User.find({"clerk_id": "user_alice"}).count() == 1


async def test_private_notes_and_mocked_agent(
    client: AsyncClient, token: Callable[..., str], application: FastAPI
) -> None:
    await upsert_profile(ClerkProfile(id="user_alice", updated_at=100))
    await upsert_profile(ClerkProfile(id="user_bob", updated_at=100))
    alice = {"Authorization": f"Bearer {token('user_alice')}"}
    bob = {"Authorization": f"Bearer {token('user_bob')}"}
    notes = "/api/v1/notes"
    invalid = await client.post(notes, headers=alice, json={"title": " "})
    assert invalid.status_code == 422
    assert invalid.json()["error"]["fields"] == ["body.title"]

    first = await client.post(notes, headers=alice, json={"title": " First "})
    second = await client.post(notes, headers=alice, json={"title": "Second", "body": "Two words."})
    assert first.status_code == second.status_code == 201
    assert first.json()["title"] == "First"
    note_id = second.json()["id"]
    note_url = f"{notes}/{note_id}"
    summary_url = f"/api/v1/agents/notes/{note_id}/summary"

    page = await client.get(notes, headers=alice, params={"limit": 1})
    assert [item["id"] for item in page.json()["items"]] == [note_id]
    next_page = await client.get(
        notes, headers=alice, params={"cursor": page.json()["next_cursor"]}
    )
    assert [item["id"] for item in next_page.json()["items"]] == [first.json()["id"]]
    assert (await client.get(notes, headers=bob)).json()["items"] == []
    assert (await client.get(note_url, headers=bob)).status_code == 404
    assert (await client.put(note_url, headers=bob, json={"title": "Hidden"})).status_code == 404
    assert (await client.delete(note_url, headers=bob)).status_code == 404
    assert (await client.post(summary_url, headers=bob)).status_code == 404
    assert (await client.post(summary_url, headers=alice)).status_code == 503

    model = TestModel(
        call_tools=["count_words"],
        custom_output_args={"summary": "A short test note.", "themes": ["Testing"]},
    )
    application.state.ai_model = model
    summarized = await client.post(summary_url, headers=alice)
    assert summarized.status_code == 200, summarized.text
    assert summarized.json()["output"]["themes"] == ["Testing"]
    assert await AgentRun.find().count() == 1

    updated = await client.put(note_url, headers=alice, json={"title": "Revised", "body": "Edit."})
    assert updated.json()["title"] == "Revised"
    assert (await client.delete(note_url, headers=alice)).status_code == 204
    assert (await client.get(note_url, headers=alice)).status_code == 404


async def test_signed_webhook_handles_duplicates_and_out_of_order_events(
    client: AsyncClient, settings: Settings
) -> None:
    assert settings.clerk_webhook_signing_secret is not None
    webhook = Webhook(settings.clerk_webhook_signing_secret.get_secret_value())
    path = "/api/v1/webhooks/clerk"
    assert (await client.post(path, content="{}")).status_code == 400

    for message_id, name, updated_at in (
        ("msg_new", "Latest", 300),
        ("msg_new", "Latest", 300),
        ("msg_old", "Earlier", 100),
    ):
        body = json.dumps(
            {
                "type": "user.updated",
                "data": {"id": "user_webhook", "first_name": name, "updated_at": updated_at},
            }
        )
        now = datetime.now(UTC)
        response = await client.post(
            path,
            content=body,
            headers={
                "svix-id": message_id,
                "svix-timestamp": str(int(now.timestamp())),
                "svix-signature": webhook.sign(message_id, now, body),
            },
        )
        assert response.status_code == 204, response.text

    profile = await User.find_one({"clerk_id": "user_webhook"})
    assert profile is not None
    assert profile.name == "Latest"
    assert profile.clerk_updated_at == 300
