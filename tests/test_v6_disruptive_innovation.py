import unittest
import asyncio
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi.testclient import TestClient
from backend.api.main import app
from backend.simulation.digital_twin import get_digital_twin_simulator
from backend.resolution.autonomous_agent import get_autonomous_cx_agent
from backend.analytics.revenue_at_risk import get_revenue_at_risk_engine
from backend.multimodal.pipeline import get_multimodal_engine
from backend.competitive.vulnerability_radar import get_competitive_radar
from backend.causal.root_cause_graph import get_causal_engine
from backend.geospatial.heatmapping import get_geospatial_engine
from backend.api.schemas import (
    SimulationRequest,
    MultimodalFeedbackPayload,
    CompetitiveVulnerabilityAlert
)

class TestV6DisruptiveInnovation(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)

    def test_01_brand_digital_twin_simulation(self):
        """Feature 1: Test Brand Digital Twin counterfactual simulation."""
        simulator = get_digital_twin_simulator()
        req = SimulationRequest(
            tenant_id="tenant_acme_corp",
            scenario_prompt="Increase monthly subscription price from $29 to $32 for Tier 1 users",
            cohort_sample_size=10000
        )
        res = simulator.simulate_scenario(req)

        self.assertEqual(res.tenant_id, "tenant_acme_corp")
        self.assertLess(res.projected_metrics.sentiment_shift, 0)
        self.assertIn("+", res.projected_metrics.projected_churn_rate_delta)
        self.assertIn("billing_pricing_transparency", res.projected_metrics.predicted_top_complaint)
        self.assertIn(res.projected_metrics.risk_level, ["Medium", "Medium-High", "High", "Critical"])
        self.assertGreaterEqual(len(res.synthetic_feedback_samples), 3)

        cohort_names = [s.cohort for s in res.synthetic_feedback_samples]
        self.assertIn("Enterprise 2+ Years", cohort_names)
        self.assertIn("SMB Power User", cohort_names)

    def test_02_autonomous_self_healing_cx(self):
        """Feature 2: Test Autonomous CX Resolution Agents and Tiered Autonomy Matrix."""
        agent = get_autonomous_cx_agent()

        # 1. Low risk (< $25): Zero-touch autonomous
        act_low = agent.evaluate_complaint(
            complaint_text="Delivery was 4 days late, refund my express shipping fee.",
            category="shipping_delay",
            estimated_cost_usd=14.99
        )
        self.assertEqual(act_low.tier, "ZERO_TOUCH_AUTONOMOUS")
        self.assertEqual(act_low.connector, "shopify")

        # 2. Medium risk ($25 - $150): One-click approval
        act_med = agent.evaluate_complaint(
            complaint_text="My order arrived with damaged exterior box, requesting partial discount.",
            category="product_defect",
            estimated_cost_usd=45.00
        )
        self.assertEqual(act_med.tier, "ONE_CLICK_APPROVAL_REQUIRED")

        # 3. High risk (> $150): Executive escalation
        act_high = agent.evaluate_complaint(
            complaint_text="Severe hardware malfunction ruined batch of materials, claiming $450 in damages.",
            category="hardware_damage",
            estimated_cost_usd=450.00
        )
        self.assertEqual(act_high.tier, "ESCALATE_TO_HUMAN_EXECUTIVE")

        # 4. Legal keyword trigger: Escalates regardless of dollar amount
        act_legal = agent.evaluate_complaint(
            complaint_text="I will have my attorney file a lawsuit in small claims court.",
            category="billing_dispute",
            estimated_cost_usd=12.00
        )
        self.assertEqual(act_legal.tier, "ESCALATE_TO_HUMAN_EXECUTIVE")

        # 5. Execution test
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        exec_res = loop.run_until_complete(agent.execute_remediation(act_low, approver_actor="autonomous_worker"))
        self.assertTrue(exec_res.success)
        self.assertEqual(exec_res.status, "EXECUTED")
        self.assertIn("BS-AUTOREMEDY-", exec_res.tracking_reference)

    def test_03_revenue_at_risk_financial_attribution(self):
        """Feature 3: Test Revenue-At-Risk Financial Attribution Engine."""
        engine = get_revenue_at_risk_engine()
        breakdown = engine.calculate_revenue_at_risk(tenant_id="tenant_fin_corp")

        self.assertGreater(breakdown.total_arr_at_risk, 0.0)
        self.assertGreater(breakdown.impacted_accounts_total, 0)
        self.assertGreaterEqual(len(breakdown.categories), 2)

        top_cat = breakdown.categories[0]
        self.assertGreater(top_cat.total_arr_exposed, 0.0)
        self.assertGreater(top_cat.net_revenue_at_risk, 0.0)
        self.assertLessEqual(top_cat.avg_churn_probability, 1.0)
        self.assertIn("SELECT", breakdown.clickhouse_query)
        self.assertIn("sum(a.arr_value * b.churn_probability)", breakdown.clickhouse_query)

    def test_04_multimodal_emotion_and_vision(self):
        """Feature 4: Test Multimodal Emotion & Vision Intelligence."""
        engine = get_multimodal_engine()

        # 1. Audio prosody & distress evaluation
        prosody = engine.analyze_audio_prosody("Support recording", simulated_pitch_hz=280.0, simulated_volume_db=85.0, simulated_wpm=220.0)
        self.assertGreaterEqual(prosody.vocal_distress_score, 0.70)

        # 2. Vision & OCR defect evaluation
        vision = engine.analyze_vision_and_ocr("Customer uploaded photo with cracked screen and HTTP 500 Internal Server Error")
        self.assertEqual(vision.detected_defect, "cracked_screen")
        self.assertIsNotNone(vision.ocr_error_code)

        # 3. Fused event processing
        payload = MultimodalFeedbackPayload(
            media_type="voice_audio",
            raw_text="Customer screamed about constant downtime and angry delays",
            media_metadata={"prosody": {"pitch_hz": 290.0, "volume_db": 88.0, "wpm": 230.0}}
        )
        fused = engine.process_multimodal_event(payload)
        self.assertEqual(fused.fused_sentiment.label, "Negative")
        self.assertEqual(fused.fused_urgency, "Critical")

    def test_05_competitive_vulnerability_radar(self):
        """Feature 5: Test Competitive Vulnerability Radar & Counter-Strikes."""
        radar = get_competitive_radar()

        # 1. Competitor drop alert
        alert = radar.evaluate_competitor(
            brand_sentiment=0.45,
            competitor_name="CloudScale Inc",
            competitor_sentiment=-0.30,
            competitor_drop_1h_pct=36.5
        )
        self.assertTrue(alert.vulnerability_detected)
        self.assertGreater(alert.sentiment_gap, 0.50)

        # 2. Counter-strike campaign trigger
        playbook = radar.trigger_conquest_campaign(alert, budget_allocated_usd=8000.0)
        self.assertEqual(playbook.status, "ACTIVATED")
        self.assertEqual(playbook.budget_allocated_usd, 8000.0)
        self.assertGreater(len(playbook.target_keywords), 0)

        # 3. Slack battlecard generation
        battlecard = radar.generate_sales_battlecard(alert)
        self.assertEqual(battlecard["channel"], "#sales-competitive-intel")
        self.assertIn("talking_points", battlecard)

    def test_06_causal_dag_and_pr_crisis_brief(self):
        """Feature 6: Test Causal Root-Cause Graph (DAG) & PR Crisis Simulator."""
        engine = get_causal_engine()

        # 1. DAG structure
        dag = engine.get_causal_dag()
        self.assertGreaterEqual(len(dag.nodes), 4)
        self.assertGreaterEqual(len(dag.edges), 3)
        self.assertIn("node_1_release", dag.critical_path)

        # 2. PR Crisis briefing generation
        brief = engine.generate_pr_crisis_brief(spike_rate_events_per_min=640.0)
        self.assertEqual(brief.spike_rate_events_per_min, 640.0)
        self.assertGreaterEqual(len(brief.event_timeline), 4)
        self.assertGreaterEqual(len(brief.viral_customer_quotes), 2)
        self.assertIn("FOR IMMEDIATE RELEASE", brief.press_release_draft)
        self.assertIn("Dear Valued Customer", brief.customer_response_template)

    def test_07_geospatial_environmental_correlation(self):
        """Feature 7: Test Geo-Spatial Heatmapping & Environmental Correlation."""
        engine = get_geospatial_engine()

        # 1. Regional clusters
        clusters = engine.get_regional_clusters()
        self.assertGreaterEqual(len(clusters), 5)
        chicago = next((c for c in clusters if "Chicago" in c.city), None)
        self.assertIsNotNone(chicago)
        self.assertEqual(chicago.primary_complaint, "delivery_courier_delay")
        self.assertIn("882754", chicago.h3_index)

        # 2. Environmental correlation
        correlations = engine.correlate_environmental_factors()
        self.assertGreaterEqual(len(correlations), 2)
        blizzard = next((ec for ec in correlations if "Midwest" in ec.region), None)
        self.assertIsNotNone(blizzard)
        self.assertGreaterEqual(blizzard.pearson_correlation, 0.90)
        self.assertTrue(blizzard.external_causality_confirmed)

    def test_08_fastapi_v6_rest_endpoints(self):
        """Verify that all FastAPI v6.0 REST routes respond with valid status and schemas."""
        # 1. What-If Simulation
        res_sim = self.client.post("/api/v1/simulation/what-if", json={
            "tenant_id": "tenant_test",
            "scenario_prompt": "Increase prices by $5 across all tiers"
        })
        self.assertEqual(res_sim.status_code, 200)
        self.assertIn("projected_metrics", res_sim.json())

        # 2. Autonomous CX Evaluation
        res_eval = self.client.post("/api/v1/resolution/evaluate", json={
            "complaint_text": "Late delivery refund request",
            "estimated_cost_usd": 15.0
        })
        self.assertEqual(res_eval.status_code, 200)
        self.assertIn("tier", res_eval.json())

        # 3. Revenue-at-Risk
        res_arr = self.client.get("/api/v1/analytics/revenue-at-risk")
        self.assertEqual(res_arr.status_code, 200)
        self.assertIn("total_arr_at_risk", res_arr.json())

        # 4. Multimodal Feedback
        res_mm = self.client.post("/api/v1/multimodal/analyze", json={
            "media_type": "product_image",
            "raw_text": "cracked screen photo"
        })
        self.assertEqual(res_mm.status_code, 200)
        self.assertIn("fused_sentiment", res_mm.json())

        # 5. Competitive Radar
        res_radar = self.client.get("/api/v1/competitive/radar?competitor=CloudScale%20Inc")
        self.assertEqual(res_radar.status_code, 200)
        self.assertIn("sentiment_gap", res_radar.json())

        # 6. Causal DAG
        res_dag = self.client.get("/api/v1/causal/dag")
        self.assertEqual(res_dag.status_code, 200)
        self.assertIn("nodes", res_dag.json())

        # 7. Geo-Spatial Heatmap
        res_geo = self.client.get("/api/v1/geospatial/heatmap")
        self.assertEqual(res_geo.status_code, 200)
        self.assertIn("clusters", res_geo.json())

if __name__ == '__main__':
    unittest.main()
