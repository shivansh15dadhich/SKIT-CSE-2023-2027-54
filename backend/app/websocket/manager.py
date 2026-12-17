
from __future__ import annotations

import asyncio
from collections import defaultdict

from fastapi import WebSocket


class ConnectionManager:
    """Manage active WebSocket connections grouped by session ID."""

    def __init__(self) -> None:
        self.active_connections: dict[str, set[WebSocket]] = defaultdict(set)
        self._lock = asyncio.Lock()

    async def connect(self, session_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self.active_connections[session_id].add(websocket)

    async def disconnect(self, session_id: str, websocket: WebSocket) -> None:
        async with self._lock:
            connections = self.active_connections.get(session_id)
            if connections is not None:
                connections.discard(websocket)
                if not connections:
                    self.active_connections.pop(session_id, None)

    async def send_personal_message(
        self, message: dict, websocket: WebSocket
    ) -> None:
        await websocket.send_json(message)

    async def broadcast_to_session(
        self, session_id: str, message: dict
    ) -> None:
        async with self._lock:
            recipients = list(self.active_connections.get(session_id, set()))

        disconnected = []
        for connection in recipients:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.append(connection)

        for connection in disconnected:
            await self.disconnect(session_id, connection)

    def connection_count(self, session_id: str) -> int:
        return len(self.active_connections.get(session_id, set()))


manager = ConnectionManager()
