from __future__ import annotations

import json
import socket
import threading
import time
import urllib.parse
import urllib.request
from collections.abc import Iterator
from typing import Any

import pytest
import uvicorn
from websockets.sync.client import connect

from tests.conftest import TEST_TOKEN
from webhook_bridge.config import Settings
from webhook_bridge.main import create_app


@pytest.fixture
def live_server() -> Iterator[str]:
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(("127.0.0.1", 0))
    server_socket.listen()
    port = server_socket.getsockname()[1]
    server = uvicorn.Server(
        uvicorn.Config(
            create_app(Settings()),
            log_level="error",
            lifespan="off",
        )
    )
    thread = threading.Thread(
        target=server.run,
        kwargs={"sockets": [server_socket]},
        daemon=True,
    )
    thread.start()
    base_url = f"http://127.0.0.1:{port}"
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(f"{base_url}/health", timeout=0.2) as response:
                if response.status == 200:
                    break
        except OSError:
            time.sleep(0.05)
    else:
        server.should_exit = True
        thread.join(timeout=5)
        raise RuntimeError("The end-to-end test server did not start")

    yield base_url
    server.should_exit = True
    thread.join(timeout=5)
    server_socket.close()
    assert not thread.is_alive(), "The end-to-end test server did not shut down"


@pytest.mark.e2e
def test_kofi_webhook_reaches_live_websocket(live_server: str) -> None:
    payload: dict[str, Any] = {
        "verification_token": "Ko-fi payload fields do not authenticate the route",
        "message_id": "e2e-001",
        "type": "Donation",
        "from_name": "Live test",
        "message": "Delivered over a real WebSocket",
        "amount": "12.50",
        "currency": "USD",
    }
    encoded_payload = urllib.parse.urlencode({"data": json.dumps(payload)}).encode()

    with connect(f"ws://{live_server.removeprefix('http://')}/ws/{TEST_TOKEN}") as websocket:
        websocket.send("ping")
        assert websocket.recv() == "pong"
        request = urllib.request.Request(
            f"{live_server}/webhook/{TEST_TOKEN}",
            data=encoded_payload,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=2) as response:
            assert response.status == 200
            assert json.loads(response.read()) == {"status": "success"}
        assert json.loads(websocket.recv()) == payload
