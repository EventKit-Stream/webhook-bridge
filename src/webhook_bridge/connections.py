"""Track WebSocket clients and broadcast webhook events."""

from __future__ import annotations

import asyncio
from collections import defaultdict
from typing import Any

from fastapi import WebSocket
from starlette.websockets import WebSocketDisconnect


class ConnectionManager:
    def __init__(self) -> None:
        self._connections: dict[str, set[WebSocket]] = defaultdict(set)
        self._lock = asyncio.Lock()

    async def connect(self, token: str, websocket: WebSocket) -> None:
        async with self._lock:
            self._connections[token].add(websocket)

    async def disconnect(self, token: str, websocket: WebSocket) -> None:
        async with self._lock:
            clients = self._connections.get(token)
            if clients is not None:
                clients.discard(websocket)
                if not clients:
                    self._connections.pop(token)

    async def broadcast(self, token: str, payload: dict[str, Any]) -> int:
        async with self._lock:
            clients = tuple(self._connections.get(token, ()))

        if not clients:
            return 0

        results = await asyncio.gather(*(self._send(websocket, payload) for websocket in clients))
        disconnected = [
            websocket for websocket, sent in zip(clients, results, strict=True) if not sent
        ]
        for websocket in disconnected:
            await self.disconnect(token, websocket)
        return len(clients) - len(disconnected)

    @staticmethod
    async def _send(websocket: WebSocket, payload: dict[str, Any]) -> bool:
        try:
            await websocket.send_json(payload)
        except (WebSocketDisconnect, RuntimeError, OSError):
            return False
        return True
