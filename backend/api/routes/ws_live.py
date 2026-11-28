from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from backend.api.websockets.connection_manager import get_connection_manager
import logging

router = APIRouter(tags=["WebSockets"])
logger = logging.getLogger("ws_live")

@router.websocket("/api/v1/ws/live-feed")
async def websocket_live_feed(
    websocket: WebSocket,
    tenant_id: str = Query(default="default_tenant")
):
    """
    Live WebSocket Stream Endpoint.
    Streams real-time feedback events, sliding-window metric updates, and critical alerts.
    """
    manager = get_connection_manager()
    await manager.connect(tenant_id, websocket)

    # Send initial welcome / status packet
    await websocket.send_json({
        "type": "CONNECTION_ESTABLISHED",
        "tenant_id": tenant_id,
        "status": "active",
        "message": "Connected to BrandSynapse Real-Time Consumer Feed"
    })

    try:
        while True:
            # Keep connection open and accept optional client control frames
            data = await websocket.receive_text()
            # Respond to ping or filter requests
            if "ping" in data.lower():
                await websocket.send_json({"type": "PONG"})
    except WebSocketDisconnect:
        manager.disconnect(tenant_id, websocket)
    except Exception as e:
        logger.warning(f"WebSocket client error: {e}")
        manager.disconnect(tenant_id, websocket)
