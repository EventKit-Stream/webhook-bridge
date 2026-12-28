from __future__ import annotations

from unittest.mock import AsyncMock

import pytest
from starlette.websockets import WebSocketDisconnect

from webhook_bridge.connections import ConnectionManager


@pytest.mark.unit
@pytest.mark.asyncio
async def test_broadcast_sends_payload_to_all_connections() -> None:
    manager = ConnectionManager()
    first = AsyncMock()
    second = AsyncMock()
    payload = {"message": "hello"}
    await manager.connect("token", first)
    await manager.connect("token", second)

    assert await manager.broadcast("token", payload) == 2
    first.send_json.assert_awaited_once_with(payload)
    second.send_json.assert_awaited_once_with(payload)


@pytest.mark.unit
@pytest.mark.asyncio
async def test_broadcast_cleans_up_failed_connections() -> None:
    manager = ConnectionManager()
    disconnected = AsyncMock()
    disconnected.send_json.side_effect = WebSocketDisconnect()
    connected = AsyncMock()
    await manager.connect("token", disconnected)
    await manager.connect("token", connected)

    assert await manager.broadcast("token", {"message": "hello"}) == 1
    assert await manager.broadcast("token", {"message": "again"}) == 1
    assert disconnected.send_json.await_count == 1
    assert connected.send_json.await_count == 2


@pytest.mark.unit
@pytest.mark.asyncio
async def test_broadcast_without_connections_is_a_noop() -> None:
    assert await ConnectionManager().broadcast("token", {"message": "hello"}) == 0


@pytest.mark.unit
@pytest.mark.asyncio
async def test_disconnect_is_safe_for_unknown_client() -> None:
    manager = ConnectionManager()
    await manager.disconnect("unknown", AsyncMock())
