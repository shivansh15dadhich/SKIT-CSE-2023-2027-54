
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.websocket.manager import manager

router = APIRouter()


@router.websocket("/ws/{session_id}")
async def session_websocket(websocket: WebSocket, session_id: str):
    await manager.connect(session_id, websocket)

    try:
        await manager.send_personal_message(
            {
                "type": "connection",
                "status": "connected",
                "session_id": session_id,
            },
            websocket,
        )

        while True:
            message = await websocket.receive_json()

            if not isinstance(message, dict):
                await manager.send_personal_message(
                    {"type": "error", "detail": "Message must be a JSON object."},
                    websocket,
                )
                continue

            if message.get("type") == "ping":
                await manager.send_personal_message(
                    {"type": "pong", "session_id": session_id},
                    websocket,
                )
                continue

            outgoing_message = {
                **message,
                "session_id": session_id,
            }
            await manager.broadcast_to_session(session_id, outgoing_message)

    except WebSocketDisconnect:
        pass
    finally:
        await manager.disconnect(session_id, websocket)
