from __future__ import annotations

import json
from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient

from webhook_bridge.config import Settings
from webhook_bridge.main import create_app

TEST_TOKEN = "test-tenant-secret-token"
OTHER_TOKEN = "another-tenant-secret-token"


@pytest.fixture
def payload() -> dict[str, Any]:
    return {
        "verification_token": "Ko-fi payload field is not used for routing",
        "message_id": "message-123",
        "type": "Donation",
        "from_name": "Test supporter",
        "message": "Thanks for the stream!",
        "amount": "5.00",
        "currency": "USD",
    }


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(create_app(Settings())) as test_client:
        yield test_client


def post_webhook(client: TestClient, payload: dict[str, Any], token: str = TEST_TOKEN):
    return client.post(f"/webhook/{token}", data={"data": json.dumps(payload)})
