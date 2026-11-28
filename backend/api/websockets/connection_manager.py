import logging
from fastapi import WebSocket
from typing import List, Dict

from backend.metrics.exporter import increment_ws_connections, decrement_ws_connections

logger = logging.getLogger("websocket_manager")

class ConnectionManager:
    """
    WebSocket Client Connection Registry & Broadcaster.
    Maintains active client connections per tenant and pushes real-time updates.
    """
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, tenant_id: str, websocket: WebSocket):
        await websocket.accept()
        if tenant_id not in self.active_connections:
            self.active_connections[tenant_id] = []
        self.active_connections[tenant_id].append(websocket)
        increment_ws_connections(tenant_id)
        logger.info(f"WebSocket client connected to tenant '{tenant_id}'. Active: {len(self.active_connections[tenant_id])}")

    def disconnect(self, tenant_id: str, websocket: WebSocket):
        if tenant_id in self.active_connections:
            if websocket in self.active_connections[tenant_id]:
                self.active_connections[tenant_id].remove(websocket)
                decrement_ws_connections(tenant_id)
                logger.info(f"WebSocket client disconnected from tenant '{tenant_id}'.")
            if not self.active_connections[tenant_id]:
                del self.active_connections[tenant_id]

    async def broadcast_to_tenant(self, tenant_id: str, message: dict):
        """
        Broadcasts message payload to all active clients of a specific tenant.
        """
        targets = self.active_connections.get(tenant_id, [])
        disconnected = []
        for connection in targets:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.warning(f"Error sending WebSocket message: {e}")
                disconnected.append(connection)

        for conn in disconnected:
            self.disconnect(tenant_id, conn)

    async def broadcast_all(self, message: dict):
        """
        Broadcasts message payload across all tenants.
        """
        for tenant_id in list(self.active_connections.keys()):
            await self.broadcast_to_tenant(tenant_id, message)

    def get_connection_count(self) -> int:
        return sum(len(conns) for conns in self.active_connections.values())

# Global singleton connection manager
_global_connection_manager = ConnectionManager()

def get_connection_manager():
    return _global_connection_manager
