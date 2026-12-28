from __future__ import annotations

from typing import Any

import pytest
from fastapi.testclient import TestClient

from tests.conftest import OTHER_TOKEN, TEST_TOKEN, post_webhook


@pytest.mark.integration
def test_webhook_forwards_original_event(client: TestClient, payload: dict[str, Any]) -> None:
    with client.websocket_connect(f"/ws/{TEST_TOKEN}") as websocket:
        response = post_webhook(client, payload)
        assert response.status_code == 200
        assert response.json() == {"status": "success"}
        assert websocket.receive_json() == payload


@pytest.mark.integration
def test_webhook_succeeds_without_connected_clients(
    client: TestClient, payload: dict[str, Any]
) -> None:
    response = post_webhook(client, payload)
    assert response.status_code == 200
    assert response.json() == {"status": "success"}


@pytest.mark.integration
@pytest.mark.parametrize(
    ("data", "status", "detail"),
    [
        ("not-json", 400, "Invalid JSON in data field"),
        ("[]", 400, "Webhook data must be a JSON object"),
    ],
)
def test_webhook_rejects_invalid_events(
    client: TestClient, data: str, status: int, detail: str
) -> None:
    response = client.post(f"/webhook/{TEST_TOKEN}", data={"data": data})
    assert response.status_code == status
    assert response.json()["detail"] == detail


@pytest.mark.integration
def test_webhook_routes_by_url_token_not_payload_token(
    client: TestClient, payload: dict[str, Any]
) -> None:
    payload.pop("verification_token")
    with client.websocket_connect(f"/ws/{TEST_TOKEN}") as websocket:
        response = post_webhook(client, payload)
        assert response.status_code == 200
        assert websocket.receive_json() == payload


@pytest.mark.integration
def test_websocket_ping_pong_and_multiple_clients(
    client: TestClient, payload: dict[str, Any]
) -> None:
    with (
        client.websocket_connect(f"/ws/{TEST_TOKEN}") as first,
        client.websocket_connect(f"/ws/{TEST_TOKEN}") as second,
    ):
        first.send_text("ping")
        assert first.receive_text() == "pong"
        response = post_webhook(client, payload)
        assert response.status_code == 200
        assert first.receive_json() == payload
        assert second.receive_json() == payload


@pytest.mark.integration
def test_webhook_keeps_tenant_streams_isolated(client: TestClient, payload: dict[str, Any]) -> None:
    other_payload = {**payload, "message_id": "other-tenant-message"}
    with (
        client.websocket_connect(f"/ws/{TEST_TOKEN}") as first,
        client.websocket_connect(f"/ws/{OTHER_TOKEN}") as second,
    ):
        assert post_webhook(client, payload).status_code == 200
        assert first.receive_json() == payload
        assert post_webhook(client, other_payload, token=OTHER_TOKEN).status_code == 200
        assert second.receive_json() == other_payload


@pytest.mark.integration
def test_health_and_version_endpoints(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/version").json() == {"version": "0.1.0"}
