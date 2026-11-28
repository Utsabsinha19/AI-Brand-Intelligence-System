import unittest
import asyncio
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi.testclient import TestClient

from backend.api.main import app
from backend.spatial.telemetry_engine import (
    get_spatial_telemetry_engine,
    SpatialTelemetryPayload,
    GazeTelemetry,
    SpatialAudioTelemetry,
    ObjectInteraction,
    SpatialDeviceContext
)
from backend.biometrics.sensor_fusion import (
    get_biometric_fusion_engine,
    BiometricStreamPayload,
    GSRReading,
    HRVReading,
    ThermalReading
)
from backend.security.pqc import (
    get_kyber_kem,
    get_dilithium_signer,
    get_pqc_tokenizer,
    get_pqc_vault
)
from backend.governance.eu_ai_act import (
    get_governance_engine,
    RiskTier
)
from backend.graph.causal_reasoner import get_graph_causal_reasoner
from backend.core.v9_orchestrator import (
    get_v9_cognitive_engine,
    AdvancedEventPayload,
    BiometricReading,
    SpatialTelemetry
)


class TestV9FrontierIntelligence(unittest.TestCase):
    """
    Comprehensive automated test suite for BrandSynapse v9.0:
      1. Spatial Computing & AR/VR Telemetry Engine (GSI, IRV, 3D Point-Cloud Heatmaps)
      2. Biometric & Physiological Emotion Intelligence (GSR Spikes, HRV RMSSD, Stress Score)
      3. Post-Quantum Cryptography Architecture (NIST Kyber-1024, Dilithium-5, SHA3-512, AES-256 Vault)
      4. Autonomous EU AI Act & Global Governance (Model Cards, Disparate Impact 80% Rule, SHA3 Ledger)
      5. GraphRAG Causal Semantic Knowledge Graph (Cypher Multi-Hop Causal Reasoning)
      6. Unified v9.0 Cognitive Event Orchestration (V9CognitiveEngine)
      7. FastAPI v9.0 REST Endpoints Integration
    """

    def setUp(self):
        self.client = TestClient(app)
        self.spatial = get_spatial_telemetry_engine()
        self.biometrics = get_biometric_fusion_engine()
        self.kyber = get_kyber_kem()
        self.dilithium = get_dilithium_signer()
        self.pqc_tok = get_pqc_tokenizer()
        self.pqc_vault = get_pqc_vault()
        self.governance = get_governance_engine()
        self.graph = get_graph_causal_reasoner()
        self.v9_orchestrator = get_v9_cognitive_engine()

    def test_01_spatial_telemetry_gsi_and_irv(self):
        """Test Gaze Sentiment Index (GSI) calculation, rejection velocity (IRV), and 3D point cloud."""
        # GSI Formula verification: (Dwell / Scene) * log(1 + Pupil_Delta) * Valence
        gsi = self.spatial.calculate_gsi(
            dwell_time_focused=3.0,
            total_scene_time=6.0,
            pupil_dilation_delta=0.8,
            audio_valence=0.5
        )
        self.assertGreater(gsi, 0.0)

        # Negative audio valence should produce negative GSI
        gsi_neg = self.spatial.calculate_gsi(
            dwell_time_focused=3.0,
            total_scene_time=6.0,
            pupil_dilation_delta=0.8,
            audio_valence=-0.6
        )
        self.assertLess(gsi_neg, 0.0)

        # Full telemetry processing
        payload = SpatialTelemetryPayload(
            session_id="spat_test_01",
            tenant_id="tenant_acme_xr",
            device_context=SpatialDeviceContext(platform="Apple Vision Pro"),
            gaze=GazeTelemetry(fixation_duration_sec=2.5, total_scene_time_sec=5.0, pupil_dilation_delta_mm=0.7),
            audio=SpatialAudioTelemetry(audio_valence=0.4),
            interaction=ObjectInteraction(dwell_time_sec=2.5, rejection_velocity_m_s=0.3, spatial_coords={"x": 0.5, "y": 0.8, "z": 1.2})
        )
        res = self.spatial.process_telemetry(payload)
        self.assertEqual(res.session_id, "spat_test_01")
        self.assertFalse(res.aversion_detected)
        self.assertIn(res.attention_engagement_level, ["High", "Moderate", "Low"])
        self.assertIn("x", res.heatmap_point)
        self.assertLess(res.processing_latency_ms, 50.0)

        # Test high rejection velocity triggers aversion
        payload_averse = SpatialTelemetryPayload(
            session_id="spat_test_02",
            tenant_id="tenant_acme_xr",
            device_context=SpatialDeviceContext(platform="Meta Quest 3"),
            gaze=GazeTelemetry(fixation_duration_sec=0.4, total_scene_time_sec=5.0, pupil_dilation_delta_mm=0.2),
            audio=SpatialAudioTelemetry(audio_valence=-0.5),
            interaction=ObjectInteraction(dwell_time_sec=0.4, rejection_velocity_m_s=2.2)
        )
        res_averse = self.spatial.process_telemetry(payload_averse)
        self.assertTrue(res_averse.aversion_detected)
        self.assertEqual(res_averse.attention_engagement_level, "Disengaged")

    def test_02_biometric_sensor_fusion(self):
        """Test Biometric & Physiological Emotion Fusion (GSR, HRV RMSSD, Stress Score, Quadrant)."""
        # Test Stress Score formula: (GSR / 10) * (100 / max(HRV, 1))
        stress = self.biometrics.calculate_stress_score(gsr_us=4.0, hrv_rmssd=20.0)
        self.assertAlmostEqual(stress, 2.0, places=2)

        # Baseline calm participant
        payload_calm = BiometricStreamPayload(
            tenant_id="tenant_enterprise_01",
            session_id="bio_calm_01",
            opt_in_consent=True,
            gsr=GSRReading(microsiemens=1.8, recent_delta_300ms=0.2),
            hrv=HRVReading(rmssd_ms=55.0),
            thermal=ThermalReading(facial_temp_c=36.6, periorbital_delta_c=0.0)
        )
        res_calm = self.biometrics.process_biometrics(payload_calm)
        self.assertTrue(res_calm.consent_valid)
        self.assertFalse(res_calm.frustration_escalation)
        self.assertFalse(res_calm.arousal_spike_detected)
        self.assertLess(res_calm.biometric_stress_score, 1.5)

        # Clear history to evaluate isolated acute stress response
        self.biometrics._history.clear()

        # Acute stress / frustration escalation (High GSR + Low HRV)
        payload_stress = BiometricStreamPayload(
            tenant_id="tenant_enterprise_01",
            session_id="bio_stress_01",
            opt_in_consent=True,
            gsr=GSRReading(microsiemens=5.8, recent_delta_300ms=3.1),
            hrv=HRVReading(rmssd_ms=18.0),
            thermal=ThermalReading(facial_temp_c=37.2, periorbital_delta_c=0.3)
        )
        res_stress = self.biometrics.process_biometrics(payload_stress)
        self.assertTrue(res_stress.arousal_spike_detected)
        self.assertTrue(res_stress.frustration_escalation)
        self.assertEqual(res_stress.quadrant, "Frustration/Crisis")
        self.assertGreater(res_stress.biometric_stress_score, 2.0)

        # Test consent enforcement
        payload_no_consent = BiometricStreamPayload(
            tenant_id="tenant_enterprise_01",
            session_id="bio_no_consent",
            opt_in_consent=False
        )
        res_no_consent = self.biometrics.process_biometrics(payload_no_consent)
        self.assertFalse(res_no_consent.consent_valid)
        self.assertEqual(res_no_consent.quadrant, "Opt-In Consent Missing")

    def test_03_post_quantum_cryptography_enclave(self):
        """Test NIST FIPS 203 Kyber-1024 KEM, FIPS 204 Dilithium-5 Signatures, SHA3-512 Tokenizer, and Vault."""
        # 1. Kyber-1024 KEM
        kp = self.kyber.generate_keypair(tenant_id="tenant_qsafe_corp")
        self.assertTrue(kp.public_encapsulation_key.startswith("kyber1024_pub_"))
        self.assertTrue(kp.private_decapsulation_key.startswith("kyber1024_sec_"))

        encap = self.kyber.encapsulate(kp.public_encapsulation_key)
        self.assertTrue(encap.ciphertext_token.startswith("kyber1024_ct_"))
        self.assertEqual(len(encap.shared_secret_hex), 64)

        # 2. Dilithium-5 Digital Signatures
        dil_kp = self.dilithium.generate_keypair()
        message = "MODEL_AUDIT_CHECK: RoBERTa sentiment v3.2 validated against EU AI Act Article 11"
        sig = self.dilithium.sign(message, dil_kp.private_signing_key, dil_kp.key_id)
        self.assertTrue(sig.signature_b64.startswith("dil5_sig_"))
        verified = self.dilithium.verify(message, sig, dil_kp.public_verifying_key)
        self.assertTrue(verified)

        # Tampered message should fail verification
        tampered_verified = self.dilithium.verify("TAMPERED MESSAGE", sig, dil_kp.public_verifying_key)
        self.assertFalse(tampered_verified)

        # 3. HMAC-SHA3-512 Quantum-Safe Tokenizer
        pii = "user.secret@enterprise.com"
        tok1 = self.pqc_tok.tokenize(pii, tenant_id="tenant_alpha")
        tok2 = self.pqc_tok.tokenize(pii, tenant_id="tenant_alpha")
        tok_beta = self.pqc_tok.tokenize(pii, tenant_id="tenant_beta")
        self.assertTrue(tok1.startswith("pqc_tok_"))
        self.assertEqual(tok1, tok2)  # Deterministic per tenant
        self.assertNotEqual(tok1, tok_beta)  # Isolated across tenants

        # 4. PQC Data Vault AES-256-GCM
        enc_res = self.pqc_vault.encrypt_payload("Sensitive Business Plan", tenant_id="tenant_alpha")
        self.assertEqual(enc_res["status"], "ENCRYPTED_PQC")
        self.assertIn("ciphertext_b64", enc_res)
        self.assertIn("kyber_encapsulation_token", enc_res)

        # Key rotation
        self.pqc_vault.get_or_rotate_key("tenant_alpha", force_rotation=True)
        logs = self.pqc_vault.get_rotation_logs("tenant_alpha")
        self.assertGreaterEqual(len(logs), 2)

    def test_04_eu_ai_act_governance_engine(self):
        """Test EU AI Act Risk Tiers, ISO/IEC 42001 Model Cards, Disparate Impact (80% rule), and Chained Ledger."""
        # 1. Model Registry and Risk Tiers
        cards = self.governance.list_model_cards()
        self.assertGreaterEqual(len(cards), 3)
        risk_tiers = [c.risk_tier for c in cards]
        self.assertIn(RiskTier.HIGH, risk_tiers)
        self.assertIn(RiskTier.LIMITED, risk_tiers)

        sentiment_card = self.governance.get_model_card("model_hybrid_sentiment")
        self.assertIsNotNone(sentiment_card)
        self.assertEqual(sentiment_card.conformity_assessment_status, "CERTIFIED_COMPLIANT")
        self.assertGreater(sentiment_card.accuracy_score, 0.90)

        # 2. Disparate Impact & 80% Rule
        # Balanced distribution: Unprotected negative rate = 20%, Protected negative rate = 20% -> DI = 1.0 (Pass)
        di_balanced = self.governance.calculate_disparate_impact(
            unprotected_total=1000,
            unprotected_negatives=200,
            protected_total=800,
            protected_negatives=160
        )
        self.assertEqual(di_balanced.disparate_impact_ratio, 1.0)
        self.assertTrue(di_balanced.four_fifths_rule_passed)
        self.assertFalse(di_balanced.alert_triggered)

        # Biased distribution: Unprotected negative rate = 10%, Protected negative rate = 30% -> DI = 0.333 (< 0.80 Fail)
        di_biased = self.governance.calculate_disparate_impact(
            unprotected_total=1000,
            unprotected_negatives=100,
            protected_total=1000,
            protected_negatives=300
        )
        self.assertLess(di_biased.disparate_impact_ratio, 0.80)
        self.assertFalse(di_biased.four_fifths_rule_passed)
        self.assertTrue(di_biased.alert_triggered)
        self.assertIsNotNone(di_biased.remediation_recommendation)

        # 3. Cryptographic Ledger Chain Integrity
        self.assertTrue(self.governance.verify_ledger_integrity())
        ledger_blocks = self.governance.get_audit_ledger()
        self.assertGreaterEqual(len(ledger_blocks), 2)
        # Block 1 previous_hash must equal Block 0 current_hash
        self.assertEqual(ledger_blocks[1].previous_hash, ledger_blocks[0].current_hash)

        # Status check
        gov_status = self.governance.get_compliance_status()
        self.assertEqual(gov_status.eu_ai_act_compliance_status, "HEALTHY_COMPLIANT")
        self.assertTrue(gov_status.ledger_integrity_verified)

    def test_05_graphrag_causal_reasoner(self):
        """Test GraphRAG Knowledge Graph Cypher multi-hop traversal and causal root cause attribution."""
        res = self.graph.execute_cypher_causal_query(
            tenant_id="tenant_enterprise_01",
            sentiment_threshold=-0.6
        )
        self.assertEqual(res.tenant_id, "tenant_enterprise_01")
        self.assertIn("MATCH (b:Brand", res.cypher_query_executed)
        self.assertGreater(len(res.causal_findings), 0)

        top_finding = res.causal_findings[0]
        self.assertIn(top_finding.product, ["ProPhone 15", "VisionWatch Ultra"])
        self.assertIn(top_finding.component, ["OLED Panel X", "Li-Poly Battery 4500mAh"])
        self.assertIn(top_finding.supplier, ["DisplayTech Global", "VoltPower Energy"])
        self.assertGreater(top_finding.causal_confidence, 0.5)
        self.assertIn("traces directly to component", top_finding.explanation)
        self.assertLess(res.execution_time_ms, 50.0)

    def test_06_unified_v9_cognitive_engine(self):
        """Test Unified v9.0 Cognitive Engine event execution blueprint from Section 7."""
        sample_event = AdvancedEventPayload(
            event_id="evt_v9_9981",
            tenant_id="tenant_quantum_corp",
            text_content="The VR product demo was sluggish and made me feel motion sick.",
            biometrics=BiometricReading(gsr_microsiemens=4.2, hrv_rmssd_ms=22.5, thermal_facial_temp_c=36.8),
            spatial=SpatialTelemetry(gaze_dwell_time_sec=1.2, pupil_dilation_mm=0.8, rejection_velocity_m_s=2.4)
        )

        loop = asyncio.new_event_loop()
        res = loop.run_until_complete(self.v9_orchestrator.process_event(sample_event))
        loop.close()

        self.assertEqual(res["status"], "PROCESSED_V9")
        self.assertEqual(len(res["pqc_token"]), 32)
        self.assertGreater(res["biometric_stress_score"], 0.0)
        self.assertGreater(res["spatial_engagement_index"], 0.0)
        self.assertEqual(res["eu_ai_act_compliance"]["risk_tier"], "Minimal-Low")
        self.assertTrue(res["eu_ai_act_compliance"]["bias_audit_passed"])
        self.assertIn("causal_graph_insights", res)

    def test_07_fastapi_v9_spatial_and_biometric_endpoints(self):
        """Test FastAPI v9 Spatial and Biometric REST Endpoints."""
        # 1. Spatial Telemetry
        spat_payload = {
            "session_id": "api_spat_001",
            "tenant_id": "tenant_test_api",
            "platform": "Apple Vision Pro",
            "dwell_time_focused_sec": 3.0,
            "total_scene_time_sec": 6.0,
            "pupil_dilation_delta_mm": 0.5,
            "rejection_velocity_m_s": 0.4,
            "audio_valence": 0.3
        }
        spat_resp = self.client.post("/api/v1/spatial/telemetry", json=spat_payload)
        self.assertEqual(spat_resp.status_code, 200)
        data = spat_resp.json()
        self.assertEqual(data["session_id"], "api_spat_001")
        self.assertGreater(data["gaze_sentiment_index"], 0.0)
        self.assertFalse(data["aversion_detected"])

        # Heatmap query
        hm_resp = self.client.get("/api/v1/spatial/heatmap?limit=10")
        self.assertEqual(hm_resp.status_code, 200)
        self.assertIsInstance(hm_resp.json(), list)

        # 2. Biometric stream
        bio_payload = {
            "tenant_id": "tenant_test_api",
            "session_id": "api_bio_001",
            "participant_id": "part_101",
            "opt_in_consent": True,
            "gsr_microsiemens": 3.5,
            "gsr_delta_300ms": 0.2,
            "hrv_rmssd_ms": 35.0,
            "thermal_facial_temp_c": 36.7,
            "periorbital_delta_c": 0.1
        }
        bio_resp = self.client.post("/api/v1/biometrics/process", json=bio_payload)
        self.assertEqual(bio_resp.status_code, 200)
        bio_data = bio_resp.json()
        self.assertTrue(bio_data["consent_valid"])
        self.assertGreater(bio_data["biometric_stress_score"], 0.0)

    def test_08_fastapi_v9_pqc_governance_and_graph_endpoints(self):
        """Test FastAPI v9 Post-Quantum, EU AI Act Governance, GraphRAG, and Orchestration Endpoints."""
        # 1. PQC Tokenize
        tok_resp = self.client.post("/api/v1/security/pqc/tokenize", json={"tenant_id": "tenant_api", "raw_pii": "ceo@corp.com"})
        self.assertEqual(tok_resp.status_code, 200)
        self.assertTrue(tok_resp.json()["token"].startswith("pqc_tok_"))

        # 2. PQC Encrypt
        enc_resp = self.client.post("/api/v1/security/pqc/encrypt", json={"tenant_id": "tenant_api", "plaintext_payload": "Top Secret"})
        self.assertEqual(enc_resp.status_code, 200)
        self.assertEqual(enc_resp.json()["status"], "ENCRYPTED_PQC")

        # 3. Governance Status
        gov_resp = self.client.get("/api/v1/governance/compliance-status")
        self.assertEqual(gov_resp.status_code, 200)
        self.assertEqual(gov_resp.json()["eu_ai_act_compliance_status"], "HEALTHY_COMPLIANT")

        # 4. Model Lineage
        model_resp = self.client.get("/api/v1/governance/lineage/model_hybrid_sentiment")
        self.assertEqual(model_resp.status_code, 200)
        self.assertEqual(model_resp.json()["model_id"], "model_hybrid_sentiment")

        # 5. Disparate Impact Audit
        di_resp = self.client.post("/api/v1/governance/audit/disparate-impact", json={
            "unprotected_total": 1000,
            "unprotected_negatives": 200,
            "protected_total": 800,
            "protected_negatives": 160
        })
        self.assertEqual(di_resp.status_code, 200)
        self.assertTrue(di_resp.json()["four_fifths_rule_passed"])

        # 6. GraphRAG Causal Reasoning
        graph_resp = self.client.post("/api/v1/graph/causal-reasoning", json={"tenant_id": "tenant_enterprise_01", "sentiment_threshold": -0.6})
        self.assertEqual(graph_resp.status_code, 200)
        self.assertGreater(len(graph_resp.json()["causal_findings"]), 0)

        # 7. Unified v9 Event Orchestrate
        orch_resp = self.client.post("/api/v1/v9/orchestrate", json={
            "tenant_id": "tenant_api",
            "text_content": "The VR headset had a severe battery drain.",
            "gsr_microsiemens": 4.0,
            "hrv_rmssd_ms": 25.0,
            "gaze_dwell_time_sec": 2.0
        })
        self.assertEqual(orch_resp.status_code, 200)
        orch_data = orch_resp.json()
        self.assertEqual(orch_data["status"], "PROCESSED_V9")
        self.assertTrue(orch_data["pqc_token"].isalnum())


if __name__ == "__main__":
    unittest.main()
