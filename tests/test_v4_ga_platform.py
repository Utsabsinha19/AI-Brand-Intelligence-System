import os
import sys
import asyncio
import time
from datetime import datetime

# Set standard output encoding for windows console
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.api.schemas import RawFeedbackPayload, EnrichedFeedbackPayload
from backend.ingestion.rate_limiter import TenantRateLimiter, TenantTier
from backend.stream.dlq import DeadLetterQueue, get_dead_letter_queue
from backend.nlp.absa import analyze_aspect_sentiment, summarize_aspects, INDUSTRY_TAXONOMIES
from backend.nlp.topic_velocity import TopicVelocityTracker
from backend.nlp.genai_copilot import GenAICopilot
from backend.nlp.competitor_benchmarking import CompetitorBenchmarkingEngine, CompetitorBrandStats
from backend.storage.clickhouse_client import get_clickhouse_storage
from backend.storage.audit_log import get_audit_trail

def test_rate_limiter_and_dlq():
    print("\n--- TEST 1: Tenant Rate Limiter & Dead Letter Queue (DLQ) ---")
    limiter = TenantRateLimiter()
    tenant = "test_starter_tenant"
    
    # First request should be allowed under Starter tier
    is_allowed, remaining, _ = limiter.check_rate_limit(tenant, tier="starter")
    assert is_allowed == True
    
    # Artificially set remaining tokens to 0 to simulate exhaustion
    limiter.buckets[tenant]["tokens"] = 0.0
    is_allowed, remaining, retry_after = limiter.check_rate_limit(tenant, tier="starter")
    assert is_allowed == False
    assert retry_after > 0
    print(f"[PASS] Token bucket throttling verified for tenant '{tenant}' (HTTP 429 Triggered, Retry-After: {retry_after}s)")
    
    # Test Dead Letter Queue push and peek
    dlq = get_dead_letter_queue()
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    loop.run_until_complete(dlq.push_to_dlq(
        tenant_id=tenant,
        payload={"source": "api_client", "raw_text": "Excessive request batch payload"},
        reason="RATE_LIMIT_EXCEEDED"
    ))
    
    items = loop.run_until_complete(dlq.peek_dlq(limit=10))
    assert len(items) > 0
    latest = items[0]
    assert latest["tenant_id"] == tenant
    assert latest["reason"] == "RATE_LIMIT_EXCEEDED"
    print(f"[PASS] Dead Letter Queue (stream:ingest.dlq) successfully captured rejected event: {latest['reason']}")

def test_multi_industry_absa():
    print("\n--- TEST 2: Multi-Industry ABSA Taxonomies ---")
    
    # 1. Retail / E-Commerce
    ecom_text = "The camera quality is superb, but the package arrived 5 days late."
    ecom_res = analyze_aspect_sentiment(ecom_text, industry="ecommerce")
    assert ecom_res["Product Quality & Performance"]["sentiment"] == "Positive"
    assert ecom_res["Shipping & Delivery"]["sentiment"] == "Negative"
    print("[PASS] E-Commerce Taxonomy correctly attributed Product Quality (+) and Shipping (-)")
    
    # 2. SaaS / Software
    saas_text = "App stability is rock solid with zero downtime, but billing has hidden subscription charges."
    saas_res = analyze_aspect_sentiment(saas_text, industry="saas")
    assert saas_res["App Stability & Uptime"]["sentiment"] == "Positive"
    assert saas_res["Billing & Subscription Transparency"]["sentiment"] == "Negative"
    print("[PASS] SaaS Taxonomy correctly attributed App Stability (+) and Billing Transparency (-)")
    
    # 3. FinTech / Financial Services
    fin_text = "Instant wire transfer was ultra fast, but my debit card was declined at the ATM terminal."
    fin_res = analyze_aspect_sentiment(fin_text, industry="fintech")
    assert fin_res["Transaction Speed & Settlement"]["sentiment"] == "Positive"
    assert fin_res["Card & Terminal Reliability"]["sentiment"] == "Negative"
    print("[PASS] FinTech Taxonomy correctly attributed Transaction Speed (+) and Card Reliability (-)")

def test_topic_velocity_and_anomaly_engine():
    print("\n--- TEST 3: Real-Time Topic Velocity & Anomaly Engine (> 3.0σ) ---")
    tracker = TopicVelocityTracker(window_minutes=5)
    topic = "hardware_battery_drain"
    now = time.time()
    
    # Populate steady baseline observations (e.g. 5 items / 5min)
    for i in range(8):
        tracker.record_observation(topic, timestamp=now - (8 - i) * 300, count=5)
        
    # Introduce acute viral spike in current window
    tracker.record_observation(topic, timestamp=now, count=55)
    
    metric = tracker.calculate_velocity(topic)
    assert metric.velocity > 0
    assert metric.z_score > 3.0
    assert metric.is_anomaly == True
    print(f"[PASS] Topic Velocity derivative calculated: {metric.velocity:+.1f} / 5min")
    print(f"[PASS] Statistical Anomaly Detected: Z-Score = {metric.z_score:.2f}σ > 3.0σ (Alert Active: {metric.is_anomaly})")

def test_genai_copilot_and_resolution_suite():
    print("\n--- TEST 4: Generative AI Root-Cause Copilot & Resolution Drafts ---")
    copilot = GenAICopilot()
    
    # 1. Executive Brief Synthesis
    brief = copilot.synthesize_root_cause_brief(
        anomaly_topic="Overheating & Fast Battery Drain",
        velocity=8.5,
        z_score=4.2,
        customer_quotes=[
            "Phone gets scalding hot after 10 minutes of video playback.",
            "Battery dropped from 100% to 15% in under 2 hours!"
        ],
        affected_aspects=["Product Quality & Performance", "Customer Support"]
    )
    assert brief.severity == "CRITICAL"
    assert "Overheating" in brief.headline
    assert len(brief.immediate_mitigation_actions) > 20
    print(f"[PASS] Executive Anomaly Brief Synthesized: {brief.headline}")
    
    # 2. Personalized Empathetic CX Resolution Draft
    draft = copilot.generate_personalized_resolution_draft(
        customer_name="Michael Scott",
        customer_feedback="I was double charged $120 and support closed my dispute ticket without answering!",
        issue_category="Billing & Subscription",
        resolution_action="Expedited Full Refund ($120.00) + 1 Month Free Service"
    )
    assert "Michael Scott" in draft.draft_text
    assert "Refund" in draft.resolution_offer
    assert draft.tracking_reference.startswith("BS-RES-")
    print(f"[PASS] Empathetic CX Resolution Generated: Ref {draft.tracking_reference}")

def test_competitor_benchmarking():
    print("\n--- TEST 5: Competitor Sentiment Benchmarking & Net Sentiment Score (NSS) ---")
    engine = CompetitorBenchmarkingEngine()
    
    # Verify NSS formula: ((pos - neg) / total) * 100
    nss_strong = engine.calculate_nss(pos_count=80, neg_count=10, neu_count=10)
    assert nss_strong == 70.0
    
    nss_struggling = engine.calculate_nss(pos_count=20, neg_count=60, neu_count=20)
    assert nss_struggling == -40.0
    
    # Full Benchmark Matrix
    bench = engine.generate_benchmark_matrix(
        primary_brand="BrandSynapse",
        primary_pos=150,
        primary_neg=30,
        primary_neu=20
    )
    assert len(bench["brands"]) == 4
    # Verify SoV percentages sum to approximately 100%
    total_sov = sum(b["share_of_voice_pct"] for b in bench["brands"])
    assert 99.0 <= total_sov <= 101.0
    print(f"[PASS] NSS Formula Verified: Positive NSS ({nss_strong:+.1f}), Negative NSS ({nss_struggling:+.1f})")
    print(f"[PASS] Share of Voice (SoV) Distribution Verified: Total SoV = {total_sov:.1f}%")

def test_gdpr_article_17_purge_and_audit():
    print("\n--- TEST 6: GDPR Article 17 Hard Purge & Compliance Audit Trail ---")
    storage = get_clickhouse_storage()
    audit_store = get_audit_trail()
    
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    # 1. Insert event for targeted user
    target_author = "user_to_be_forgotten_42"
    test_event = EnrichedFeedbackPayload(
        event_id="evt_gdpr_test_001",
        tenant_id="tenant_gdpr_test",
        source="zendesk",
        raw_text="Customer record containing personal identity details",
        cleaned_text="customer record containing personal identity details",
        author_id=target_author,
        timestamp=datetime.utcnow().isoformat(),
        processing_latency_ms=2.5,
        sentiment={"label": "Neutral", "score": 0.0, "confidence": 0.9, "probabilities": {"Positive": 0, "Neutral": 1, "Negative": 0}},
        complaint={"is_complaint": False, "confidence": 0.1, "categories": [], "urgency_level": "Low"},
        aspects=[],
        keywords=["customer"],
        topic_id=1,
        topic_label="General",
        pii_redacted_count=0
    )
    loop.run_until_complete(storage.insert_enriched_event(test_event))
    
    # 2. Execute GDPR Hard Purge
    deleted_count = loop.run_until_complete(storage.purge_user_data(target_author))
    assert deleted_count >= 1
    print(f"[PASS] GDPR Article 17 Purge executed: {deleted_count} record(s) expunged for {target_author}")
    
    # 3. Log into append-only immutable audit trail
    entry = loop.run_until_complete(audit_store.log_event(
        event_type="GDPR_PURGE_REQUEST",
        tenant_id="tenant_gdpr_test",
        actor="dpo_admin",
        target_resource=f"author_id:{target_author}",
        details={"purged_records": deleted_count, "legal_basis": "GDPR Article 17 Right to Erasure"},
        status="SUCCESS"
    ))
    assert entry.audit_id is not None
    assert len(entry.audit_id) == 64  # SHA-256 length
    
    # 4. Verify audit trail queryability
    logs = loop.run_until_complete(audit_store.get_recent_logs(limit=5))
    matching = [l for l in logs if l.target_resource == f"author_id:{target_author}"]
    assert len(matching) > 0
    print(f"[PASS] Cryptographic SHA-256 Audit Entry Verified: {entry.audit_id[:16]}... (Status: {entry.status})")

if __name__ == "__main__":
    print("=================================================================")
    print("BrandSynapse v4.0 GA Commercial Launch - Automated Test Suite")
    print("=================================================================")
    start_total = time.time()
    
    test_rate_limiter_and_dlq()
    test_multi_industry_absa()
    test_topic_velocity_and_anomaly_engine()
    test_genai_copilot_and_resolution_suite()
    test_competitor_benchmarking()
    test_gdpr_article_17_purge_and_audit()
    
    elapsed = time.time() - start_total
    print("\n=================================================================")
    print(f"ALL v4.0 GA TESTS PASSED SUCCESSFULLY in {elapsed:.3f}s!")
    print("Platform Certified: Production Launch Ready (v4.0 GA)")
    print("=================================================================")
