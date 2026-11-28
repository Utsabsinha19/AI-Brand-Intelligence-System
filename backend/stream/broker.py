import asyncio
import json
import logging
from typing import List, Tuple, Optional, Any
from config.settings import settings
from backend.api.schemas import RawFeedbackPayload, EnrichedFeedbackPayload

logger = logging.getLogger("stream_broker")

class InMemoryStreamBroker:
    """
    High-performance in-memory async broker fallback.
    Guarantees seamless zero-config local operation without requiring an external Redis server.
    """
    def __init__(self):
        self.raw_queue: asyncio.Queue = asyncio.Queue(maxsize=50000)
        self.enriched_queue: asyncio.Queue = asyncio.Queue(maxsize=50000)

    async def publish_raw_event(self, event: RawFeedbackPayload):
        await self.raw_queue.put(event)

    async def read_raw_batch(self, count: int = 50, timeout_ms: int = 100) -> List[RawFeedbackPayload]:
        batch = []
        try:
            # Get first item with timeout
            first = await asyncio.wait_for(self.raw_queue.get(), timeout=timeout_ms / 1000.0)
            batch.append(first)
            # Drain up to count - 1 remaining items immediately
            while len(batch) < count and not self.raw_queue.empty():
                batch.append(self.raw_queue.get_nowait())
        except asyncio.TimeoutError:
            pass
        return batch

    async def publish_enriched_event(self, event: EnrichedFeedbackPayload):
        if not self.enriched_queue.full():
            await self.enriched_queue.put(event)

    async def read_enriched_batch(self, count: int = 50, timeout_ms: int = 100) -> List[EnrichedFeedbackPayload]:
        batch = []
        try:
            first = await asyncio.wait_for(self.enriched_queue.get(), timeout=timeout_ms / 1000.0)
            batch.append(first)
            while len(batch) < count and not self.enriched_queue.empty():
                batch.append(self.enriched_queue.get_nowait())
        except asyncio.TimeoutError:
            pass
        return batch

class RedisStreamBroker:
    """
    Production-grade Redis Streams Broker implementing consumer groups and message persistence.
    """
    def __init__(self):
        import redis.asyncio as redis
        self.r = redis.from_url(settings.REDIS_URL, decode_responses=True)
        self.raw_stream = settings.STREAM_RAW_TOPIC
        self.enriched_stream = settings.STREAM_PROCESSED_TOPIC

    async def publish_raw_event(self, event: RawFeedbackPayload):
        await self.r.xadd(
            self.raw_stream,
            {"data": event.model_dump_json()},
            maxlen=100000
        )

    async def read_raw_batch(self, consumer_group: str = "nlp_workers", consumer_name: str = "worker_1", count: int = 50) -> List[RawFeedbackPayload]:
        try:
            entries = await self.r.xreadgroup(
                consumer_group,
                consumer_name,
                {self.raw_stream: ">"},
                count=count,
                block=settings.CONSUMER_BLOCK_MS
            )
            events = []
            if entries:
                for stream_name, messages in entries:
                    for msg_id, msg_data in messages:
                        data = json.loads(msg_data["data"])
                        events.append(RawFeedbackPayload(**data))
            return events
        except Exception as e:
            logger.warning(f"Redis stream read error: {e}")
            return []

    async def publish_enriched_event(self, event: EnrichedFeedbackPayload):
        await self.r.xadd(
            self.enriched_stream,
            {"data": event.model_dump_json()},
            maxlen=100000
        )

# Global singleton broker instance
_global_broker: Optional[Any] = None

def get_stream_broker():
    global _global_broker
    if _global_broker is None:
        if settings.REDIS_ENABLED:
            try:
                _global_broker = RedisStreamBroker()
            except Exception as e:
                logger.warning(f"Failed to connect to Redis. Falling back to InMemoryStreamBroker: {e}")
                _global_broker = InMemoryStreamBroker()
        else:
            _global_broker = InMemoryStreamBroker()
    return _global_broker
