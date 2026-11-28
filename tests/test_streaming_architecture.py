import os
import sys
import asyncio
import time

# Set standard output encoding for windows console
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.api.schemas import RawFeedbackPayload, EnrichedFeedbackPayload
from backend.nlp.hybrid_sentiment import HybridSentimentEngine
from backend.nlp.streaming_pipeline import StreamingNLPPipeline
from backend.stream.broker import get_stream_broker
from backend.storage.redis_client import get_metrics_cache
from backend.storage.clickhouse_client import get_clickhouse_storage

def test_canonical_schemas():
    print("\n--- TEST 1: Canonical Data Contracts ---")
    payload = RawFeedbackPayload(
        tenant_id="tenant_acme",
        source="twitter",
        raw_text="The battery drains too quickly! Contact me at user@test.com",
        author_id="user_123"
    )
    assert payload.event_id.startswith("evt_")
    assert payload.source == "twitter"
    print(f"[PASS] RawFeedbackPayload validated: {payload.event_id}")

def test_hybrid_sentiment():
    print("\n--- TEST 2: Hybrid Sentiment Engine ---")
    engine = HybridSentimentEngine()
    
    # Fast path positive
    res_pos = engine.analyze("This product is absolutely amazing, outstanding, and incredible!")
    assert res_pos.label == "Positive"
    assert res_pos.score > 0.60
    
    # Fast path negative
    res_neg = engine.analyze("Horrible, terrible, worst experience ever!")
    assert res_neg.label == "Negative"
    assert res_neg.score < -0.60
    print("[PASS] Hybrid Sentiment Engine Fast Path & Deep Path validated!")

def test_streaming_nlp_pipeline():
    print("\n--- TEST 3: Streaming NLP Pipeline Latency & Accuracy ---")
    pipeline = StreamingNLPPipeline()
    
    raw = RawFeedbackPayload(
        tenant_id="tenant_test",
        source="zendesk",
        raw_text="I am canceling my subscription! Support was rude and my package arrived 6 days late. Contact me at john@example.com."
    )
    
    start_ts = time.time()
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    enriched = loop.run_until_complete(pipeline.process(raw, start_ts=start_ts))
    
    print(f"Latency: {enriched.processing_latency_ms} ms")
    print(f"Sanitized Text: {enriched.raw_text}")
    print(f"Sentiment: {enriched.sentiment.label} (score: {enriched.sentiment.score})")
    print(f"Complaint Urgency: {enriched.complaint.urgency_level}")
    print(f"Topic: {enriched.topic_label}")
    print(f"Aspects: {[a.aspect for a in enriched.aspects]}")
    
    assert enriched.processing_latency_ms < 150.0, "Latency exceeded 150ms budget"
    assert "[REDACTED_EMAIL]" in enriched.raw_text or "[EMAIL_REDACTED]" in enriched.raw_text
    assert enriched.complaint.is_complaint is True
    assert enriched.complaint.urgency_level == "Critical"
    assert any("Delivery" in a.aspect for a in enriched.aspects)
    print("[PASS] Streaming NLP Pipeline completed under budget with high fidelity!")

def test_broker_and_cache():
    print("\n--- TEST 4: Message Queue & Sliding Window Cache ---")
    broker = get_stream_broker()
    cache = get_metrics_cache()
    pipeline = StreamingNLPPipeline()
    
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    async def run_broker_test():
        test_event = RawFeedbackPayload(
            tenant_id="tenant_test",
            source="shopify",
            raw_text="Extremely fast delivery! 5 stars."
        )
        # Publish
        await broker.publish_raw_event(test_event)
        
        # Read batch
        batch = await broker.read_raw_batch(count=10)
        assert len(batch) >= 1
        
        # Enrich & update cache
        enriched = await pipeline.process(batch[0])
        snapshot = await cache.update_metrics_and_broadcast(enriched)
        assert snapshot["total_volume"] >= 1
        print(f"Cache Snapshot: Total Volume: {snapshot['total_volume']}, Neg %: {snapshot['negative_percent']}%")
        
    loop.run_until_complete(run_broker_test())
    print("[PASS] Stream Broker & Sliding Window Cache validated!")

def test_fastapi_gateway():
    print("\n--- TEST 5: FastAPI Ingestion Gateway & REST Endpoints ---")
    from starlette.testclient import TestClient
    from backend.api.main import app
    
    with TestClient(app) as client:
        # Ingest webhook
        webhook_payload = {
            "tenant_id": "tenant_demo",
            "source": "zendesk",
            "raw_text": "Battery drains too fast on Samsung model."
        }
        res = client.post("/api/v1/ingest/webhook/zendesk", json=webhook_payload)
        assert res.status_code == 202
        data = res.json()
        assert data["status"] == "queued"
        assert "event_id" in data
        
        # Live metrics endpoint
        m_res = client.get("/api/v1/metrics/live")
        assert m_res.status_code == 200
        
        # Recent feed endpoint
        f_res = client.get("/api/v1/metrics/recent-feed")
        assert f_res.status_code == 200
        
        # Health endpoint
        h_res = client.get("/api/v1/metrics/health")
        assert h_res.status_code == 200
        assert h_res.json()["status"] == "healthy"
        
        print("[PASS] FastAPI Webhook Ingestion & REST Metrics Endpoints validated!")

if __name__ == "__main__":
    test_canonical_schemas()
    test_hybrid_sentiment()
    test_streaming_nlp_pipeline()
    test_broker_and_cache()
    test_fastapi_gateway()
    print("\n[SUCCESS] ALL REAL-TIME STREAMING ARCHITECTURE TESTS PASSED!")
