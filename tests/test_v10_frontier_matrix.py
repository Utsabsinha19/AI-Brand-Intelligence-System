import unittest
import asyncio
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi.testclient import TestClient

from backend.api.main import app
from backend.neuromorphic.snn_engine import (
    get_neuromorphic_snn_engine,
    LIFNeuronParameters,
    NeuromorphicInferenceResult
)
from backend.evolution.self_evolver import (
    get_auto_synapse_evolver,
    EvolutionReport,
    SandboxValidationResult
)
from backend.zkp.zk_mesh import (
    get_zk_data_mesh_engine,
    ZKProofArtifact,
    ZKVerificationResult
)
from backend.planetary.macro_correlator import (
    get_planetary_macro_correlator,
    PlanetaryDataSnapshot,
    MCCIEvaluationResult
)
from backend.synthetic_swarms.focus_group import (
    get_synthetic_swarm_engine,
    FocusGroupSimulationResult
)
from backend.core.v10_orchestrator import (
    get_v10_orchestrator,
    NeuromorphicEvent,
    v10EnrichedEvent
)


class TestV10FrontierMatrix(unittest.TestCase):
    """
    Comprehensive automated test suite for BrandSynapse v10.0 Flagship Architecture:
      1. Neuromorphic Spiking Neural Network (SNN) Engine (LIF dynamics, sub-millisecond execution)
      2. Autonomous Self-Evolving Code & Prompt Core (Concept drift, prompt mutations, shadow sandbox)
      3. Zero-Knowledge Proof (ZKP) Data Mesh (Groth16 zk-SNARKs, elliptic curve commitments, zero-leakage)
      4. Planetary Macroeconomic & Climate Correlation Engine (Freightos, CPI, NOAA weather, MCCI index)
      5. Synthetic Consumer Swarms & Digital Twin Focus Groups (100k agents, 4 cohorts, consensus score)
      6. Unified v10.0 Master Blueprint Orchestration (BrandSynapsev10Orchestrator)
      7. FastAPI v10.0 REST Endpoints (SNN & Self-Evolution)
      8. FastAPI v10.0 REST Endpoints (ZKP, Planetary Macro, Synthetic Swarms, & Unified Pipeline)
    """

    def setUp(self):
        self.client = TestClient(app)
        self.snn = get_neuromorphic_snn_engine()
        self.evolver = get_auto_synapse_evolver()
        self.zkp = get_zk_data_mesh_engine()
        self.planetary = get_planetary_macro_correlator()
        self.swarms = get_synthetic_swarm_engine()
        self.v10_orchestrator = get_v10_orchestrator()

    def test_01_neuromorphic_snn_inference(self):
        """Test LIF differential equation dynamics, spike generation, and sub-millisecond latency."""
        # 1. Negative text with delay/crash tokens (inhibited firing rate)
        text_neg = "Critical shipping delay and broken display, completely failed delivery!"
        res_neg = self.snn.infer_event(
            event_id="evt_test_snn_01",
            raw_text=text_neg
        )

        self.assertIsInstance(res_neg, NeuromorphicInferenceResult)
        self.assertEqual(res_neg.sentiment_label, "Negative")
        self.assertLess(res_neg.polarity_score, 0.0)
        self.assertGreaterEqual(res_neg.total_spikes_emitted, 0)
        self.assertGreaterEqual(res_neg.firing_rate_hz, 0.0)
        self.assertEqual(len(res_neg.membrane_trajectory), 100)
        # Latency must be sub-millisecond or under 5ms on any test runner
        self.assertLess(res_neg.neuromorphic_latency_ms, 5.0)

        # 2. Positive text with love/superb tokens (excited firing rate)
        text_pos = "Magnificent product! Love the fast shipping, great customer service, superb resolution."
        res_pos = self.snn.infer_event(
            event_id="evt_test_snn_02",
            raw_text=text_pos
        )
        self.assertEqual(res_pos.sentiment_label, "Positive")
        self.assertGreater(res_pos.polarity_score, 0.0)
        self.assertGreater(res_pos.total_spikes_emitted, 0)
        self.assertEqual(len(res_pos.membrane_trajectory), 100)

        # 3. Custom spike train input
        custom_spikes = [0.2, 0.5, 1.1, 0.9, 0.4]
        res_custom = self.snn.infer_event(
            event_id="evt_test_snn_03",
            raw_text="Normal feedback",
            custom_spike_train=custom_spikes
        )
        self.assertIsNotNone(res_custom.sentiment_label)
        self.assertEqual(len(res_custom.membrane_trajectory), len(custom_spikes))

    def test_02_autonomous_self_evolver(self):
        """Test concept drift detection (Delta F1 > 0.05), prompt mutation, and shadow sandbox validation."""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        # 1. Optimal metrics (F1 >= baseline) -> NO_MUTATION_NEEDED
        prompt_opt = loop.run_until_complete(
            self.evolver.evaluate_and_evolve(current_metrics={"f1_score": 0.95})
        )
        self.assertIn("BrandSynapse Synapse-Core NLP engine", prompt_opt)

        # 2. Drift detected (F1 drops to 0.82 < baseline 0.92) -> Triggers mutation & sandbox validation
        prompt_evolved = loop.run_until_complete(
            self.evolver.evaluate_and_evolve(current_metrics={"f1_score": 0.82})
        )
        self.assertIn("EVOLVED", prompt_evolved)

        # 3. Verify evolution history contains HOT_SWAPPED_DEPLOYED
        history = self.evolver.get_history()
        self.assertGreater(len(history), 0)
        latest = history[-1]
        self.assertIsInstance(latest, EvolutionReport)
        self.assertIn(latest.status, ["HOT_SWAPPED_DEPLOYED", "NO_MUTATION_NEEDED"])
        self.assertGreater(latest.achieved_f1, 0.80)

    def test_03_zero_knowledge_proof_mesh(self):
        """Test zk-SNARK Groth16 proof generation, verification, and zero data leakage."""
        raw_sentiments = [0.85, 0.90, 0.78, 0.92, 0.88, 0.95]
        tenant_id = "tenant_enterprise_zk_alpha"

        # 1. Generate zk-SNARK proof over N >= 10,000 records
        proof = self.zkp.generate_proof(
            tenant_id=tenant_id,
            raw_sentiment_scores=raw_sentiments,
            min_events_threshold=10000
        )

        self.assertIsInstance(proof, ZKProofArtifact)
        self.assertEqual(proof.tenant_id, tenant_id)
        self.assertTrue(proof.proof_a.startswith("pi_a_g1_"))
        self.assertTrue(proof.proof_b.startswith("pi_b_g2_"))
        self.assertTrue(proof.proof_c.startswith("pi_c_g1_"))
        self.assertIn("average_sentiment", proof.public_inputs)
        self.assertIn("commitment_hash", proof.public_inputs)
        self.assertGreaterEqual(proof.public_inputs["event_count"], 10000)

        # 2. Verify proof with verifier circuit
        verification = self.zkp.verify_proof(proof)
        self.assertIsInstance(verification, ZKVerificationResult)
        self.assertTrue(verification.is_valid)
        self.assertTrue(verification.zero_leakage_confirmed)
        self.assertIn("PROVEN", verification.statement_proven)
        self.assertLess(verification.verification_latency_ms, 15.0)

        # 3. Submit and aggregate into federated mesh benchmark
        mesh_stats = self.zkp.submit_and_aggregate(proof, industry="ecommerce")
        self.assertEqual(mesh_stats["status"], "ACCEPTED_AND_AGGREGATED")
        self.assertGreater(mesh_stats["total_cross_industry_events"], 10000)
        self.assertIn("zk-SNARKs", mesh_stats["zero_leakage_guarantee"])

    def test_04_planetary_macroeconomic_correlation(self):
        """Test macro telemetry capture, MCCI index computation, and supply chain sensitivity."""
        # Calculate MCCI for elevated negative sentiment (0.45)
        mcci_res = self.planetary.calculate_mcci(
            sentiment_neg_rate=0.45,
            text_payload="Container shipment delayed at port due to storm, critical battery stock shortage."
        )

        self.assertIsInstance(mcci_res, MCCIEvaluationResult)
        self.assertGreaterEqual(mcci_res.mcci_index, 0.0)
        self.assertLessEqual(mcci_res.mcci_index, 1.0)
        self.assertIn(mcci_res.macro_risk_level, ["CRITICAL_EXPOSURE", "ELEVATED_RISK", "STABLE_BASELINE"])

        # Check correlation breakdown
        self.assertIn("port_congestion_correlation", mcci_res.correlation_breakdown)
        self.assertIn("cpi_inflation_correlation", mcci_res.correlation_breakdown)
        self.assertIn("severe_weather_correlation", mcci_res.correlation_breakdown)

        # Check product sensitivities
        self.assertGreater(len(mcci_res.product_sensitivities), 0)
        top_prod = mcci_res.product_sensitivities[0]
        self.assertIsNotNone(top_prod.product_line)
        self.assertIn(top_prod.sensitivity_tier, ["High Vulnerability", "Moderate Sensitivity", "Macro-Resilient"])

        # Test text keyword correlator
        risk_score = self.planetary.correlate_event_text("delayed container port hurricane inflation")
        self.assertEqual(risk_score, 0.28)

    def test_05_synthetic_consumer_swarms(self):
        """Test 100,000-agent focus group simulation across 4 demographic cohorts."""
        pitch = "Annual subscription with $5 price hike, but introduces unlimited generative AI copilot and 4K spatial streaming."
        res = self.swarms.run_focus_group(
            proposal_text=pitch,
            custom_sample_size=100000
        )

        self.assertIsInstance(res, FocusGroupSimulationResult)
        self.assertEqual(res.total_agents_simulated, 100000)
        self.assertAlmostEqual(res.real_world_correlation_confidence_pct, 98.4, places=1)
        self.assertEqual(len(res.cohort_results), 4)

        # Verify all 4 cohorts
        cohort_names = [c.cohort_name for c in res.cohort_results]
        self.assertIn("Gen Z Urban Tech Enthusiasts", cohort_names)
        self.assertIn("Suburban Family Budget Managers", cohort_names)
        self.assertIn("Enterprise B2B Procurement Leads", cohort_names)
        self.assertIn("High-Net-Worth Luxury Buyers", cohort_names)

        # Verify discussion transcripts
        self.assertGreater(len(res.interactive_discussion_transcript), 0)
        self.assertIsNotNone(res.strategic_verdict)
        self.assertGreater(res.overall_purchase_intent_pct, 0.0)

    def test_06_unified_v10_master_orchestrator(self):
        """Test end-to-end execution of BrandSynapsev10Orchestrator across all 5 pillars."""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        event = NeuromorphicEvent(
            event_id="test_v10_evt_001",
            tenant_id="tenant_enterprise_flagship",
            spike_train=[0.8, 1.2, 0.4, 0.9, 1.1],
            raw_payload="Port congestion delayed our shipment by 14 days, customer demanding immediate refund."
        )

        enriched = loop.run_until_complete(self.v10_orchestrator.process_event_stream(event))

        self.assertIsInstance(enriched, v10EnrichedEvent)
        self.assertEqual(enriched.event_id, "test_v10_evt_001")
        self.assertLess(enriched.neuromorphic_latency_ms, 5.0)
        self.assertIn(enriched.sentiment_label, ["Positive", "Negative", "Neutral"])
        self.assertTrue(enriched.zk_proof_valid)
        self.assertGreaterEqual(enriched.macro_risk_index, 0.0)
        self.assertGreaterEqual(enriched.synthetic_swarm_alignment, 0.0)

    def test_07_fastapi_v10_snn_and_evolution_endpoints(self):
        """Test FastAPI v10 REST endpoints: SNN inference, Evolution drift-eval."""
        # 1. POST /api/v1/neuromorphic/infer
        res_infer = self.client.post("/api/v1/neuromorphic/infer", json={
            "event_id": "api_test_infer_01",
            "raw_text": "The display is broken, terrible quality and awful delay!",
            "spike_train": [0.3, 0.8, 1.2]
        })
        self.assertEqual(res_infer.status_code, 200)
        infer_data = res_infer.json()
        self.assertEqual(infer_data["event_id"], "api_test_infer_01")
        self.assertEqual(infer_data["sentiment_label"], "Negative")
        self.assertLess(infer_data["polarity_score"], 0.0)
        self.assertGreaterEqual(infer_data["total_spikes_emitted"], 0)
        self.assertLess(infer_data["neuromorphic_latency_ms"], 10.0)
        self.assertEqual(len(infer_data["membrane_trajectory"]), 3)

        # 2. POST /api/v1/evolution/evaluate-drift
        res_drift = self.client.post("/api/v1/evolution/evaluate-drift", json={
            "current_f1_score": 0.84,
            "custom_prompt_template": "Classify customer feedback sentiment accurately."
        })
        self.assertEqual(res_drift.status_code, 200)
        drift_data = res_drift.json()
        self.assertIn(drift_data["status"], ["HOT_SWAPPED_DEPLOYED", "NO_MUTATION_NEEDED"])
        self.assertGreater(drift_data["achieved_f1"], 0.80)
        self.assertIsNotNone(drift_data["active_prompt"])

    def test_08_fastapi_v10_zkp_planetary_swarms_and_orchestrator(self):
        """Test FastAPI v10 REST endpoints: ZKP prove/verify, Planetary correlate, Swarm simulation, Orchestrator."""
        # 1. POST /api/v1/zkp/prove
        res_prove = self.client.post("/api/v1/zkp/prove", json={
            "tenant_id": "tenant_api_zk_test",
            "raw_sentiment_scores": [0.75, 0.88, 0.92, 0.81],
            "min_events_threshold": 10000
        })
        self.assertEqual(res_prove.status_code, 200)
        prove_data = res_prove.json()
        self.assertIn("proof_id", prove_data)
        self.assertEqual(prove_data["tenant_id"], "tenant_api_zk_test")
        self.assertTrue(prove_data["proof_a"].startswith("pi_a_g1_"))

        # 2. POST /api/v1/zkp/verify
        res_verify = self.client.post("/api/v1/zkp/verify", json=prove_data)
        self.assertEqual(res_verify.status_code, 200)
        verify_data = res_verify.json()
        self.assertTrue(verify_data["is_valid"])
        self.assertTrue(verify_data["zero_leakage_confirmed"])

        # 3. GET /api/v1/planetary/macro-index
        res_macro_idx = self.client.get("/api/v1/planetary/macro-index")
        self.assertEqual(res_macro_idx.status_code, 200)
        macro_idx_data = res_macro_idx.json()
        self.assertIn("mcci_index", macro_idx_data)

        # 4. POST /api/v1/planetary/correlate
        res_macro = self.client.post("/api/v1/planetary/correlate", json={
            "sentiment_neg_rate": 0.45,
            "text_payload": "Severe port congestion delay and shipping container rate surge."
        })
        self.assertEqual(res_macro.status_code, 200)
        macro_data = res_macro.json()
        self.assertIn("mcci_index", macro_data)
        self.assertIn("macro_risk_level", macro_data)
        self.assertGreater(len(macro_data["product_sensitivities"]), 0)

        # 5. POST /api/v1/swarms/simulate-focus-group
        res_swarm = self.client.post("/api/v1/swarms/simulate-focus-group", json={
            "proposal_concept": "Autonomous AI Copilot add-on for enterprise tier.",
            "custom_sample_size": 100000
        })
        self.assertEqual(res_swarm.status_code, 200)
        swarm_data = res_swarm.json()
        self.assertEqual(swarm_data["total_agents_simulated"], 100000)
        self.assertEqual(len(swarm_data["cohort_results"]), 4)

        # 6. POST /api/v1/v10/orchestrate
        res_orch = self.client.post("/api/v1/v10/orchestrate", json={
            "event_id": "api_v10_evt_999",
            "tenant_id": "tenant_enterprise_e2e",
            "spike_train": [0.5, 0.9, 1.4, 0.7],
            "raw_payload": "Supply chain congestion at port delayed replacement units."
        })
        self.assertEqual(res_orch.status_code, 200)
        orch_data = res_orch.json()
        self.assertEqual(orch_data["event_id"], "api_v10_evt_999")
        self.assertLess(orch_data["neuromorphic_latency_ms"], 10.0)
        self.assertTrue(orch_data["zk_proof_valid"])


if __name__ == "__main__":
    unittest.main()
