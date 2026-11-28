import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid

logger = logging.getLogger("dlq")

class DeadLetterQueue:
    """
    Dead Letter Queue (DLQ) for BrandSynapse Ingestion.
    Captures malformed payloads, rate-limit violations, and unprocessable records
    for developer triage, audit compliance, and replay capabilities.
    """
    def __init__(self, max_size: int = 1000):
        self.max_size = max_size
        self.dlq_events: List[Dict[str, Any]] = []

    async def route_to_dlq(self, raw_data: Any, error_reason: str, tenant_id: str = "unknown", source: str = "unknown") -> str:
        dlq_id = f"dlq_{uuid.uuid4().hex[:10]}"
        entry = {
            "dlq_id": dlq_id,
            "tenant_id": tenant_id,
            "source": source,
            "raw_payload": str(raw_data),
            "error_reason": error_reason,
            "reason": error_reason,
            "timestamp": datetime.utcnow().isoformat(),
            "replay_status": "PENDING"
        }
        self.dlq_events.append(entry)
        if len(self.dlq_events) > self.max_size:
            self.dlq_events.pop(0)

        logger.warning(f"Routed event to DLQ [{dlq_id}]: {error_reason}")
        return dlq_id

    async def push_to_dlq(self, tenant_id: str, payload: Any, reason: str, source: str = "unknown") -> str:
        return await self.route_to_dlq(raw_data=payload, error_reason=reason, tenant_id=tenant_id, source=source)

    async def push_dlq(self, raw_payload: Any, error_reason: str = "unknown", tenant_id: str = "unknown", source: str = "unknown") -> str:
        return await self.route_to_dlq(raw_data=raw_payload, error_reason=error_reason, tenant_id=tenant_id, source=source)

    async def get_depth(self) -> int:
        return len(self.dlq_events)

    async def peek_dlq(self, limit: int = 50) -> List[Dict[str, Any]]:
        return self.get_dlq_events(limit=limit)

    def get_dlq_events(self, limit: int = 50) -> List[Dict[str, Any]]:
        return list(reversed(self.dlq_events[-limit:]))

    def clear_dlq(self):
        self.dlq_events.clear()

# Global DLQ instance
_global_dlq = DeadLetterQueue()

def get_dlq() -> DeadLetterQueue:
    return _global_dlq

def get_dead_letter_queue() -> DeadLetterQueue:
    return _global_dlq
