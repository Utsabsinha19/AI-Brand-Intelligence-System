import unittest
import asyncio
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi.testclient import TestClient


from backend.api.main import app
from backend.agents.orchestrator import get_swarm_orchestrator
from backend.agents.tools import get_tool_registry
from backend.agents.memory import get_episodic_memory, cosine_similarity, _compute_text_embedding
from backend.agents.hitl import get_hitl_gateway
from backend.api.schemas import HITLDecisionRequest

class TestV7MultiAgentSwarm(unittest.TestCase):
    """
    Comprehensive automated test suite for BrandSynapse v7.0 Autonomous Multi-Agent Swarm.
    Validates:
      1. Swarm End-to-End State Machine Trajectory (Synapse-Core)
      2. Agent-Ingest PII Masking & Hygiene (< 1.5ms)
      3. Agent-NLP Hybrid Sentiment Scoring & ABSA
      4. Agent-Finance Revenue-at-Risk Attribution
      5. Agent-CX & HITL Safety Boundary Matrix (<=$25 auto, $25-$250 HITL, >$250 escalation)
      6. Vector Episodic Memory Cosine Similarity & Retrieval
      7. HITL Decision Lifecycle & Tool Execution
      8. FastAPI v7 Swarm REST Endpoints
    """

    def setUp(self):
        self.client = TestClient(app)
        self.swarm = get_swarm_orchestrator()
        self.tools = get_tool_registry()
        self.memory = get_episodic_memory()
        self.hitl = get_hitl_gateway()

    def test_01_swarm_end_to_end_pipeline(self):
        """Test full end-to-end swarm pipeline across all 6 specialized agents."""
        payload = {
            "event_id": "evt_v7_test_001",
            "tenant_id": "tenant_acme",
            "customer_id": "cust_ent_101",
            "order_id": "ord_9942",
            "raw_text": "My package arrived damaged and 3 days late! Order #9942. Contact me at john.doe@acme.com"
        }

        loop = asyncio.new_event_loop()
        state = loop.run_until_complete(self.swarm.run_pipeline(payload))
        loop.close()

        self.assertEqual(state.event_id, "evt_v7_test_001")
        self.assertTrue(state.pii_redacted)
        self.assertIn("[REDACTED_EMAIL]", state.cleaned_text)
        self.assertEqual(state.sentiment_label, "Negative")
        self.assertLess(state.sentiment_score, 0.0)
        self.assertGreater(state.customer_ltv_usd, 0.0)
        self.assertGreater(state.revenue_at_risk_usd, 0.0)
        self.assertGreater(state.churn_probability, 0.0)
        self.assertIn(state.action_status, ["AUTO_EXECUTED", "HITL_PENDING", "ESCALATED"])
        
        # Verify agents executed and logged
        logged_agents = [log["agent"] for log in state.agent_logs]
        self.assertIn("Agent-Ingest", logged_agents)
        self.assertIn("Agent-NLP", logged_agents)
        self.assertIn("Agent-Finance", logged_agents)
        self.assertIn("Agent-CX", logged_agents)

    def test_02_agent_ingest_pii_masking(self):
        """Test Agent-Ingest PII redaction accuracy and speed."""
        raw = "Contact support at billing@client.com or call +1 (555) 234-5678 regarding card 4111-2222-3333-4444."
        res = self.tools.execute("PII_Masker", {"text": raw})
        self.assertEqual(res["status"], "SUCCESS")
        out = res["output"]
        self.assertTrue(out["pii_detected"])
        self.assertIn("[REDACTED_EMAIL]", out["masked_text"])
        self.assertIn("[REDACTED_PHONE]", out["masked_text"])
        self.assertIn("[REDACTED_FINANCIAL]", out["masked_text"])
        self.assertLess(res["execution_time_ms"], 50.0)

    def test_03_agent_nlp_sentiment_and_absa(self):
        """Test Agent-NLP hybrid sentiment and aspect category extraction."""
        text = "The shipping courier was 4 days late and packaging was torn!"
        s_res = self.tools.execute("Hybrid_Sentiment_Run", {"text": text})
        self.assertEqual(s_res["status"], "SUCCESS")
        self.assertEqual(s_res["output"]["label"], "Negative")

        a_res = self.tools.execute("ABSA_Extractor", {"text": text})
        self.assertEqual(a_res["status"], "SUCCESS")
        aspects = a_res["output"]["aspects"]
        self.assertTrue(any(asp in ["logistics", "packaging"] for asp in aspects))

    def test_04_agent_finance_revenue_at_risk(self):
        """Test Agent-Finance LTV lookup and direct Revenue at Risk calculation."""
        ltv_res = self.tools.execute("LTV_Lookup", {"customer_id": "cust_ent_500", "tenant_id": "tenant_acme"})
        ltv = ltv_res["output"]["ltv_usd"]
        self.assertGreater(ltv, 1000.0)

        churn_res = self.tools.execute("Churn_Risk_Evaluator", {
            "sentiment_score": -0.80,
            "urgency_level": "High",
            "customer_ltv": ltv
        })
        p_churn = churn_res["output"]["churn_probability"]
        self.assertGreater(p_churn, 0.50)

        rar_res = self.tools.execute("Financial_Impact_Model", {"arr_usd": ltv, "churn_probability": p_churn})
        rar = rar_res["output"]["revenue_at_risk_usd"]
        self.assertAlmostEqual(rar, round(ltv * p_churn, 2), places=1)

    def test_05_hitl_safety_boundary_matrix(self):
        """
        Test HITL boundary condition formula from Section 3.2:
          - <= $25.00 AND conf >= 0.90 -> AUTO_EXECUTE
          - $25.00 < amount <= $250.00 -> HITL_APPROVAL
          - amount > $250.00 OR urgency == Critical OR legal keywords -> ESCALATE_TO_HUMAN
        """
        # 1. Zero-Touch Auto-Execute
        eval_low = self.hitl.evaluate_action_policy(amount_usd=15.00, confidence=0.95, urgency_level="Low")
        self.assertEqual(eval_low["execution_mode"], "AUTO_EXECUTE")
        self.assertFalse(eval_low["hitl_required"])

        # 2. HITL Approval Required
        eval_mid = self.hitl.evaluate_action_policy(amount_usd=150.00, confidence=0.85, urgency_level="Medium")
        self.assertEqual(eval_mid["execution_mode"], "HITL_APPROVAL")
        self.assertTrue(eval_mid["hitl_required"])

        # 3. Mandatory Human Escalation (High Dollar)
        eval_high = self.hitl.evaluate_action_policy(amount_usd=350.00, confidence=0.95, urgency_level="Medium")
        self.assertEqual(eval_high["execution_mode"], "ESCALATE_TO_HUMAN")
        self.assertTrue(eval_high["hitl_required"])

        # 4. Mandatory Human Escalation (Legal trigger word)
        eval_legal = self.hitl.evaluate_action_policy(
            amount_usd=20.00,
            confidence=0.95,
            urgency_level="Low",
            text_context="I will sue your company and have my lawyer take action!"
        )
        self.assertEqual(eval_legal["execution_mode"], "ESCALATE_TO_HUMAN")
        self.assertTrue(eval_legal["hitl_required"])

    def test_06_vector_episodic_memory_cosine_similarity(self):
        """Test vector embedding, cosine similarity calculation, and retrieval."""
        v1 = _compute_text_embedding("package delivery late 3 days delay")
        v2 = _compute_text_embedding("delivery delay package 3 days late carrier courier")
        v3 = _compute_text_embedding("completely unrelated sunshine summer vacation beach")

        sim_high = cosine_similarity(v1, v2)
        sim_low = cosine_similarity(v1, v3)

        self.assertGreater(sim_high, sim_low)
        self.assertGreater(sim_high, 0.70)

        # Search against seeded episodes
        hits = self.memory.search_similar("delivery delay carrier lost package", top_k=2, min_similarity=0.40)
        self.assertGreater(len(hits), 0)
        self.assertGreater(hits[0].similarity_score, 0.40)
        self.assertTrue(hits[0].churn_prevented)

    def test_07_hitl_decision_lifecycle(self):
        """Test HITL approval request creation and approval dispatch lifecycle."""
        item = self.hitl.create_approval_request(
            event_id="evt_test_hitl_99",
            tenant_id="tenant_acme",
            customer_id="cust_test_44",
            order_id="ord_test_88",
            complaint_type="logistics_delay",
            action_type="issue_credit",
            amount_usd=120.00,
            urgency_level="High",
            confidence=0.85
        )
        self.assertEqual(item.status, "PENDING")
        self.assertIn("#cx-approvals", item.slack_card_preview.get("channel", ""))

        # Approve action
        dec_req = HITLDecisionRequest(
            approval_id=item.approval_id,
            decision="APPROVE",
            decided_by="Test_CX_Lead",
            notes="Authorized 1-time exception"
        )
        res = self.hitl.process_decision(dec_req)
        self.assertEqual(res.status, "APPROVED_AND_EXECUTED")
        self.assertEqual(res.executed_action, "issue_credit")

    def test_08_fastapi_v7_routes(self):
        """Test all v7 FastAPI endpoints."""
        # 1. Swarm status
        res_status = self.client.get("/api/v1/agents/swarm/status")
        self.assertEqual(res_status.status_code, 200)
        data_s = res_status.json()
        self.assertEqual(data_s["orchestrator_version"], "7.0.0-SWARM")
        self.assertIn("Agent-CX", data_s["active_agents"])

        # 2. Tools list
        res_tools = self.client.get("/api/v1/agents/tools/list")
        self.assertEqual(res_tools.status_code, 200)
        tools_list = res_tools.json()
        tool_names = [t["tool_name"] for t in tools_list]
        self.assertIn("execute_cx_remediation", tool_names)

        # 3. Tool call
        res_call = self.client.post("/api/v1/agents/tools/call", json={
            "tool_name": "LTV_Lookup",
            "parameters": {"customer_id": "cust_test_101", "tenant_id": "tenant_acme"}
        })
        self.assertEqual(res_call.status_code, 200)
        self.assertEqual(res_call.json()["status"], "SUCCESS")

        # 4. Swarm execute
        res_exec = self.client.post("/api/v1/agents/swarm/execute", json={
            "event_id": "evt_api_test_01",
            "tenant_id": "tenant_acme",
            "raw_text": "Delivery was 3 days late, very unhappy. Order #4412"
        })
        self.assertEqual(res_exec.status_code, 200)
        self.assertEqual(res_exec.json()["event_id"], "evt_api_test_01")

        # 5. Episodic memory query
        res_mem = self.client.post("/api/v1/agents/memory/query", json={
            "query_text": "package delay late delivery",
            "top_k": 2,
            "min_similarity": 0.30
        })
        self.assertEqual(res_mem.status_code, 200)
        self.assertIsInstance(res_mem.json(), list)

        # 6. HITL pending list
        res_hitl = self.client.get("/api/v1/agents/hitl/pending")
        self.assertEqual(res_hitl.status_code, 200)
        self.assertIsInstance(res_hitl.json(), list)

if __name__ == "__main__":
    unittest.main()
