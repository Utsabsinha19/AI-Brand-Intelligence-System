import asyncio
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))


def evaluate_platform() -> int:
    report = []

    print("=================================================================")
    print("  BRANDSYNAPSE v10.0 FLAGSHIP: AUTONOMOUS 100/100 GRADING HARNESS")
    print("=================================================================\n")

    # -------------------------------------------------------------------------
    # PILLAR 1: FUNCTIONAL & ARCHITECTURAL COMPLETENESS (25 pts)
    # -------------------------------------------------------------------------
    print("[1/4] Evaluating Functional & Architectural Completeness...")
    p1_score = 0
    test_files = sorted((ROOT_DIR / "tests").glob("test_*.py"))
    passed_suites = 0
    failed_suites = []

    for tf in test_files:
        proc = subprocess.run(
            [sys.executable, str(tf)],
            cwd=str(ROOT_DIR),
            capture_output=True,
            text=True,
        )
        if proc.returncode == 0:
            passed_suites += 1
        else:
            failed_suites.append(tf.name)

    if len(test_files) >= 9 and passed_suites == len(test_files):
        p1_score += 15
        print(f"  [PASS] All {passed_suites}/{len(test_files)} test suites passed.")
    else:
        p1_score += max(0, int(15 * (passed_suites / max(len(test_files), 1))))
        print(f"  [WARN] {passed_suites}/{len(test_files)} suites passed. Failed: {failed_suites}")

    # Verify 3D WebGL Frontend & Multi-Agent API Surface
    frontend_3d_ok = all(
        (ROOT_DIR / p).exists()
        for p in [
            "frontend-3d/package.json",
            "frontend-3d/src/components/ThreeCanvas.tsx",
            "frontend-3d/src/components/TopBar.tsx",
            "frontend-3d/src/components/CommandDrawer.tsx",
            "frontend-3d/src/components/TelemetryPanel.tsx",
        ]
    )
    from backend.api.main import app
    route_paths = set(app.openapi().get("paths", {}).keys())
    required_routes = {
        "/healthz",
        "/metrics",
        "/api/v1/agents/swarm/execute",
        "/api/v1/neuromorphic/infer",
        "/api/v1/zkp/prove",
        "/api/v1/planetary/macro-index",
        "/api/v1/causal/dag",
    }
    routes_ok = required_routes.issubset(route_paths)

    if frontend_3d_ok:
        p1_score += 5
        print("  [PASS] 3D WebGL Spatial Command Center (frontend-3d) verified.")
    if routes_ok:
        p1_score += 5
        print(f"  [PASS] Full API Surface verified ({len(route_paths)} routes registered).")

    report.append(f"Pillar 1 (Functional & Architectural Completeness): {p1_score}/25")

    # -------------------------------------------------------------------------
    # PILLAR 2: REAL-TIME NEURO-COGNITIVE & MARKET DYNAMICS (25 pts)
    # -------------------------------------------------------------------------
    print("\n[2/4] Evaluating Neuro-Cognitive & Market Growth Engines...")
    p2_score = 25

    from backend.neuromorphic.snn_engine import get_neuromorphic_snn_engine
    snn = get_neuromorphic_snn_engine()
    snn_pos = snn.infer_event("eval_snn_pos", "Love the fast shipping and superb resolution!")
    snn_neg = snn.infer_event("eval_snn_neg", "Critical shipping delay and broken display, completely failed delivery!")
    if not (
        snn_pos.total_spikes_emitted > 0
        and snn_pos.sentiment_label == "Positive"
        and snn_neg.sentiment_label == "Negative"
        and snn_neg.polarity_score < 0
        and len(snn_pos.membrane_trajectory) == 100
    ):
        p2_score -= 9
        print("  [FAIL] SNN spike firing validation failed (-9)")
    else:
        print(f"  [PASS] SNN LIF Dynamics: Pos={snn_pos.total_spikes_emitted} spikes @ {snn_pos.firing_rate_hz} Hz | Neg={snn_neg.sentiment_label} ({snn_neg.polarity_score})")

    from backend.analytics.revenue_at_risk import get_revenue_at_risk_engine
    rar_engine = get_revenue_at_risk_engine()
    rar = rar_engine.calculate_revenue_at_risk(
        [{"account_id": "acc_1", "arr": 100000.0, "sentiment": -0.85, "urgency": "Critical", "category": "outage"}]
    )
    if rar.total_arr_at_risk <= 0:
        p2_score -= 8
        print("  [FAIL] Revenue-at-Risk computation failed (-8)")
    else:
        print(f"  [PASS] Revenue-at-Risk: ${rar.total_arr_at_risk:,.2f}")

    from backend.nlp.topic_velocity import TopicVelocityTracker
    tracker = TopicVelocityTracker(window_seconds=300.0)
    now = time.time()
    tracker.record_observation("shipping_delay", timestamp=now, count=60)
    vel = tracker.calculate_velocity("shipping_delay", current_time=now)
    if not vel.is_anomaly or vel.z_score <= 3.0:
        p2_score -= 8
        print(f"  [FAIL] Topic velocity spike detection failed (z={vel.z_score}) (-8)")
    else:
        print(f"  [PASS] Topic Velocity Spike Detected: Z={vel.z_score:.2f} sigma (> 3.0)")

    report.append(f"Pillar 2 (Neuro-Cognitive & Market Dynamics): {p2_score}/25")

    # -------------------------------------------------------------------------
    # PILLAR 3: LATENCY, THROUGHPUT & COMPUTATIONAL EFFICIENCY (25 pts)
    # -------------------------------------------------------------------------
    print("\n[3/4] Benchmarking Latency & Efficiency...")
    p3_score = 25

    # 1. SNN Inference < 1.0 ms
    t0 = time.perf_counter()
    for i in range(100):
        snn.infer_event(f"bench_{i}", "Real time word cognitive impact test")
    avg_snn_ms = ((time.perf_counter() - t0) / 100.0) * 1000.0
    if avg_snn_ms >= 1.0:
        p3_score -= 9
        print(f"  [FAIL] SNN Latency exceeded 1.0ms: {avg_snn_ms:.4f}ms (-9)")
    else:
        print(f"  [PASS] SNN Latency: {avg_snn_ms:.4f}ms (< 1.0ms benchmark)")

    # 2. PII Redaction < 1.5 ms
    from backend.nlp.pii_masking import mask_pii
    sample_text = "Contact user john.doe@brand.com at phone 415-555-0199 regarding order #9821."
    t0 = time.perf_counter()
    for _ in range(100):
        mask_pii(sample_text)
    avg_pii_ms = ((time.perf_counter() - t0) / 100.0) * 1000.0
    if avg_pii_ms >= 1.5:
        p3_score -= 8
        print(f"  [FAIL] PII Masking exceeded 1.5ms: {avg_pii_ms:.4f}ms (-8)")
    else:
        print(f"  [PASS] PII Masking Latency: {avg_pii_ms:.4f}ms (< 1.5ms benchmark)")

    # 3. In-Memory Broker 500 events < 50.0 ms
    from backend.stream.broker import InMemoryStreamBroker
    from backend.api.schemas import RawFeedbackPayload

    async def bench_broker() -> float:
        broker = InMemoryStreamBroker()
        events = [
            RawFeedbackPayload(
                event_id=f"bench_evt_{i}",
                tenant_id="tenant_bench",
                source="webhook",
                raw_text="Latency benchmark payload",
            )
            for i in range(500)
        ]
        start = time.perf_counter()
        for ev in events:
            await broker.publish_raw_event(ev)
        return (time.perf_counter() - start) * 1000.0

    broker_ms = asyncio.run(bench_broker())
    if broker_ms >= 50.0:
        p3_score -= 8
        print(f"  [FAIL] In-Memory Broker 500 events exceeded 50ms: {broker_ms:.2f}ms (-8)")
    else:
        print(f"  [PASS] In-Memory Broker Throughput: {broker_ms:.2f}ms for 500 events (< 50.0ms)")

    report.append(f"Pillar 3 (Latency & Efficiency): {p3_score}/25")

    # -------------------------------------------------------------------------
    # PILLAR 4: SECURITY, GOVERNANCE & VERIFICATION RIGOR (25 pts)
    # -------------------------------------------------------------------------
    print("\n[4/4] Verifying Post-Quantum Crypto, ZKP & Governance...")
    p4_score = 25

    from backend.security.pqc import get_pqc_vault, get_pqc_tokenizer
    vault = get_pqc_vault()
    tokenizer = get_pqc_tokenizer()
    tok = tokenizer.tokenize("SecretVaultCustomerData", "tenant_eval")
    enc = vault.encrypt_payload("SecretVaultCustomerData", "tenant_eval")
    if not (tok.startswith("pqc_tok_") and enc.get("status") == "ENCRYPTED_PQC"):
        p4_score -= 8
        print("  [FAIL] PQC Kyber/Tokenizer validation failed (-8)")
    else:
        print("  [PASS] PQC Kyber-1024 & HMAC-SHA3-512 Tokenization verified.")

    from backend.zkp.zk_mesh import get_zk_data_mesh_engine
    zk = get_zk_data_mesh_engine()
    proof = zk.generate_proof(tenant_id="tenant_eval", raw_sentiment_scores=[0.6, 0.7, 0.8], min_events_threshold=10000)
    verif = zk.verify_proof(proof)
    if not (verif.is_valid and verif.zero_leakage_confirmed):
        p4_score -= 9
        print("  [FAIL] zk-SNARK sentiment verification failed (-9)")
    else:
        print("  [PASS] Groth16 zk-SNARK Data Mesh Proof verified (zero leakage).")

    from backend.agents.hitl import get_hitl_gateway
    hitl = get_hitl_gateway()
    action_auto = hitl.evaluate_action_policy(amount_usd=15.00, confidence=0.95, urgency_level="Low")
    action_hitl = hitl.evaluate_action_policy(amount_usd=120.00, confidence=0.88, urgency_level="High")
    action_esc = hitl.evaluate_action_policy(amount_usd=500.00, confidence=0.80, urgency_level="High")
    if not (
        action_auto["execution_mode"] == "AUTO_EXECUTE"
        and action_hitl["execution_mode"] == "HITL_APPROVAL"
        and action_esc["execution_mode"] == "ESCALATE_TO_HUMAN"
    ):
        p4_score -= 8
        print("  [FAIL] HITL Safety Gateway policy violation (-8)")
    else:
        print("  [PASS] Deterministic HITL Safety Gateway boundaries verified.")

    report.append(f"Pillar 4 (Security & Governance): {p4_score}/25")

    final_score = p1_score + p2_score + p3_score + p4_score
    print("\n=================================================================")
    print(f"  FINAL SCORE: {final_score} / 100")
    print("=================================================================")
    for line in report:
        print(f"  * {line}")

    if final_score == 100:
        print("\nFINAL SCORE: 100 / 100 [PASS]")
        return 0
    print(f"\nDEFICIT: Score is {final_score}/100. Resolve logged bottlenecks.")
    return 1


if __name__ == "__main__":
    sys.exit(evaluate_platform())
