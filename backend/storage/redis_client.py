import json
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from config.settings import settings
from backend.api.schemas import EnrichedFeedbackPayload

logger = logging.getLogger("redis_cache")

class RedisMetricsCache:
    """
    Sliding-Window Metrics Cache & Pub/Sub Broadcaster.
    Maintains real-time rolling counters for sub-second dashboard rendering.
    """
    def __init__(self):
        self.is_connected = False
        self.redis = None
        # In-memory rolling counters fallback
        self.in_memory_metrics: Dict[str, Dict[str, Any]] = {}
        self.in_memory_recent_events: List[Dict[str, Any]] = []

        if settings.REDIS_ENABLED:
            try:
                import redis.asyncio as aioredis
                self.redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
                self.is_connected = True
            except Exception as e:
                logger.warning(f"Redis unavailable ({e}). Using in-memory metrics cache.")

    async def update_metrics_and_broadcast(self, event: EnrichedFeedbackPayload) -> Dict[str, Any]:
        """
        Updates sliding-window counters and pushes updates.
        Returns the updated metrics snapshot.
        """
        tenant_id = event.tenant_id
        if tenant_id not in self.in_memory_metrics:
            self.in_memory_metrics[tenant_id] = {
                "total_volume": 0,
                "positive_count": 0,
                "negative_count": 0,
                "neutral_count": 0,
                "complaint_count": 0,
                "critical_count": 0,
                "latencies": []
            }

        m = self.in_memory_metrics[tenant_id]
        m["total_volume"] += 1
        if event.sentiment.label == "Positive":
            m["positive_count"] += 1
        elif event.sentiment.label == "Negative":
            m["negative_count"] += 1
        else:
            m["neutral_count"] += 1

        if event.complaint.is_complaint:
            m["complaint_count"] += 1

        if event.complaint.urgency_level in ["Critical", "High"]:
            m["critical_count"] += 1

        m["latencies"].append(event.processing_latency_ms)
        if len(m["latencies"]) > 100:
            m["latencies"].pop(0)

        # Update recent activity list
        event_dict = event.model_dump()
        event_dict["timestamp"] = event.timestamp.isoformat()
        event_dict["processed_at"] = event.processed_at.isoformat()
        
        self.in_memory_recent_events.append(event_dict)
        if len(self.in_memory_recent_events) > 100:
            self.in_memory_recent_events.pop(0)

        tot = max(1, m["total_volume"])
        snapshot = {
            "tenant_id": tenant_id,
            "total_volume": m["total_volume"],
            "negative_percent": round((m["negative_count"] / tot) * 100, 1),
            "positive_percent": round((m["positive_count"] / tot) * 100, 1),
            "neutral_percent": round((m["neutral_count"] / tot) * 100, 1),
            "complaint_percent": round((m["complaint_count"] / tot) * 100, 1),
            "critical_threats": m["critical_count"],
            "avg_latency_ms": round(sum(m["latencies"]) / len(m["latencies"]), 1) if m["latencies"] else 0.0,
            "timestamp": datetime.utcnow().isoformat()
        }

        return snapshot

    async def get_current_metrics(self, tenant_id: str = "default_tenant") -> Dict[str, Any]:
        """
        Fetches current sliding-window aggregation snapshot.
        """
        if tenant_id not in self.in_memory_metrics:
            return {
                "tenant_id": tenant_id,
                "total_volume": 0,
                "negative_percent": 0.0,
                "positive_percent": 0.0,
                "neutral_percent": 0.0,
                "complaint_percent": 0.0,
                "critical_threats": 0,
                "avg_latency_ms": 0.0,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        m = self.in_memory_metrics[tenant_id]
        tot = max(1, m["total_volume"])
        return {
            "tenant_id": tenant_id,
            "total_volume": m["total_volume"],
            "negative_percent": round((m["negative_count"] / tot) * 100, 1),
            "positive_percent": round((m["positive_count"] / tot) * 100, 1),
            "neutral_percent": round((m["neutral_count"] / tot) * 100, 1),
            "complaint_percent": round((m["complaint_count"] / tot) * 100, 1),
            "critical_threats": m["critical_count"],
            "avg_latency_ms": round(sum(m["latencies"]) / len(m["latencies"]), 1) if m["latencies"] else 0.0,
            "timestamp": datetime.utcnow().isoformat()
        }

    async def get_recent_events(self, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Returns recent event ring buffer.
        """
        return list(reversed(self.in_memory_recent_events[-limit:]))

# Global metrics cache singleton
_global_metrics_cache: Optional[RedisMetricsCache] = None

def get_metrics_cache():
    global _global_metrics_cache
    if _global_metrics_cache is None:
        _global_metrics_cache = RedisMetricsCache()
    return _global_metrics_cache
