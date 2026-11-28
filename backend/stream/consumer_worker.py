import asyncio
import time
import logging
from backend.stream.broker import get_stream_broker
from backend.nlp.streaming_pipeline import StreamingNLPPipeline
from backend.storage.clickhouse_client import get_clickhouse_storage
from backend.storage.redis_client import get_metrics_cache
from backend.api.websockets.connection_manager import get_connection_manager
from backend.metrics.exporter import record_nlp_latency, set_queue_lag
from config.settings import settings

logger = logging.getLogger("stream_consumer")

class StreamConsumerWorker:
    """
    Continuous background consumer processing events from Redis Streams / Broker.
    Executes sub-5ms streaming NLP, persists to ClickHouse, updates Redis cache,
    and broadcasts to WebSocket hub.
    """
    def __init__(self, worker_id: str = "worker_1"):
        self.worker_id = worker_id
        self.is_running = False
        self.broker = get_stream_broker()
        self.storage = get_clickhouse_storage()
        self.cache = get_metrics_cache()
        self.nlp = StreamingNLPPipeline()
        self.ws_manager = get_connection_manager()

    async def start(self):
        self.is_running = True
        logger.info(f"Stream consumer {self.worker_id} started.")

        # Touch health check file for Kubernetes liveness probe
        try:
            with open("/tmp/worker_healthy", "w") as f:
                f.write("healthy")
        except Exception:
            pass

        while self.is_running:
            try:
                # 1. Read batch from stream queue (up to 50 items or 100ms timeout)
                batch = await self.broker.read_raw_batch(count=50, timeout_ms=100)
                set_queue_lag("stream:raw.feedback.events", len(batch))
                
                if not batch:
                    await asyncio.sleep(0.01)
                    continue

                for raw_event in batch:
                    start_ts = time.time()
                    
                    # 2. Enrich through streaming NLP pipeline
                    enriched = await self.nlp.process(raw_event, start_ts=start_ts)
                    record_nlp_latency(enriched.processing_latency_ms / 1000.0, enriched.sentiment.label)
                    
                    # 3. Persist to storage layer
                    await self.storage.insert_enriched_event(enriched)
                    
                    # 4. Update sliding window cache
                    metric_snapshot = await self.cache.update_metrics_and_broadcast(enriched)
                    
                    # 5. Broadcast to WebSocket subscribers
                    event_dict = enriched.model_dump()
                    event_dict["timestamp"] = enriched.timestamp.isoformat()
                    event_dict["processed_at"] = enriched.processed_at.isoformat()
                    
                    # Push individual feed item
                    await self.ws_manager.broadcast_to_tenant(
                        enriched.tenant_id,
                        {
                            "type": "FEED_EVENT",
                            "tenant_id": enriched.tenant_id,
                            "data": event_dict
                        }
                    )
                    
                    # Push updated rolling metrics snapshot
                    await self.ws_manager.broadcast_to_tenant(
                        enriched.tenant_id,
                        {
                            "type": "METRIC_UPDATE",
                            "tenant_id": enriched.tenant_id,
                            "data": metric_snapshot
                        }
                    )
                    
                    # Push emergency alert if Critical urgency detected
                    if enriched.complaint.urgency_level == "Critical":
                        await self.ws_manager.broadcast_to_tenant(
                            enriched.tenant_id,
                            {
                                "type": "ALERT",
                                "tenant_id": enriched.tenant_id,
                                "data": {
                                    "severity": "CRITICAL",
                                    "event_id": enriched.event_id,
                                    "source": enriched.source,
                                    "categories": enriched.complaint.categories,
                                    "snippet": enriched.raw_text[:120]
                                }
                            }
                        )

            except Exception as e:
                logger.error(f"Consumer worker loop exception: {e}")
                await asyncio.sleep(0.1)

    def stop(self):
        self.is_running = False
        logger.info(f"Stream consumer {self.worker_id} stopped.")

async def run_worker():
    worker = StreamConsumerWorker()
    await worker.start()

if __name__ == "__main__":
    asyncio.run(run_worker())
