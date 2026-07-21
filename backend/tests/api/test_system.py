"""Non-network API contract tests."""

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_response_is_standardized() -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["success"] is True
    assert response.json()["data"]["status"] == "healthy"
    assert response.headers["X-Request-ID"]


def test_query_rejects_invalid_index_before_network_call() -> None:
    response = client.post("/api/query", json={"index": "bad index", "query": {"query": {}}})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


def test_settings_requires_authentication() -> None:
    response = client.put("/api/settings", json={"default_connection": "wazuh", "dark_mode": True, "timezone": "Asia/Calcutta"})
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "http_error"
