"""HTTP and WebSocket application endpoints."""

from __future__ import annotations

import json
import logging
from typing import Annotated, Any

from fastapi import FastAPI, Form, WebSocket
from fastapi.exceptions import HTTPException
from starlette.websockets import WebSocketDisconnect

from webhook_bridge import __version__
from webhook_bridge.config import Settings
from webhook_bridge.connections import ConnectionManager

logger = logging.getLogger(__name__)


def create_app(settings: Settings | None = None) -> FastAPI:
    app_settings = settings or Settings.from_env()
    manager = ConnectionManager()
    application = FastAPI(
        title="Webhook Bridge",
        version=__version__,
        docs_url=None,
        redoc_url=None,
    )
    application.state.settings = app_settings
    application.state.connections = manager

    @application.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @application.get("/version")
    async def version() -> dict[str, str]:
        return {"version": application.version}

    @application.post("/webhook/{token}")
    async def webhook(token: str, data: Annotated[str, Form()]) -> dict[str, str]:
        try:
            payload: Any = json.loads(data)
        except json.JSONDecodeError as error:
            raise HTTPException(status_code=400, detail="Invalid JSON in data field") from error

        if not isinstance(payload, dict):
            raise HTTPException(status_code=400, detail="Webhook data must be a JSON object")

        delivered = await manager.broadcast(token, payload)
        logger.info("Accepted Ko-fi webhook; delivered to %d WebSocket client(s)", delivered)
        return {"status": "success"}

    @application.websocket("/ws/{token}")
    async def websocket(websocket: WebSocket, token: str) -> None:
        await websocket.accept()
        await manager.connect(token, websocket)
        try:
            while True:
                message = await websocket.receive_text()
                if message == "ping":
                    await websocket.send_text("pong")
        except WebSocketDisconnect:
            pass
        finally:
            await manager.disconnect(token, websocket)

    return application


app = create_app()
