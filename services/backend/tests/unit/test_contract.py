from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app
from app.tools.text import count_words


def test_openapi_documents_clerk_and_error_shape() -> None:
    app = create_app(Settings.model_construct(app_env="test"))
    response = TestClient(app).get("/openapi.json")
    assert response.status_code == 200
    schema = response.json()
    profile = schema["paths"]["/api/v1/users/me"]["get"]
    assert profile["operationId"] == "getCurrentUser"
    assert profile["security"] == [{"ClerkSession": []}]
    assert profile["responses"]["401"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/ErrorResponse"
    }


def test_count_words_handles_whitespace() -> None:
    assert count_words(" One\n\t two  three ") == 3
    assert count_words("  ") == 0
