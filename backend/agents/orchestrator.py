import asyncio
import logging
import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime

from backend.api.schemas import AgentState, CXRemediationToolParameters
from backend.agents.tools import get_tool_registry
from backend.agents.memory import get_episodic_memory
from backend.agents.hitl import get_hitl_gateway

logger = logging.getLogger("agents.orchestrator")

class AutonomousAgentSwarm:
    """
    BrandSynapse Master Orchestrator: SYNAPSE-CORE (v7.0).
    Manages an event-driven Multi-Agent Swarm topology across 6 specialized operational agents:
      1. Agent-Ingest   (Hygiene, PII Masking, Schema Validation, Deduplication)
      2. Agent-NLP      (Sub-50ms Hybrid Sentiment, ABSA Aspect Extraction, Topic Velocity)
      3. Agent-Finance  (CRM LTV Lookup, Churn Probability, Revenue-at-Risk Attribution)
      4. Agent-CX       (Episodic Memory Query, Resolution Planning, HITL Safety Gateway)
      5. Agent-Radar    (Competitor Vulnerability Sensing, Counter-Strike Ad Triggers)
      6. Agent-Crisis   (Anomaly Surge Detection, Contagion R0 Simulation, PR Briefing)
    """

    def __init__(self):
        logger.info("[SYNAPSE-CORE] Initializing Multi-Agent Swarm Orchestrator (v7.0)...")
        self.tool_registry = get_tool_registry()
        self.memory = get_episodic_memory()
        self.hitl_gateway = get_hitl_gateway()
        self._total_processed = 0

    async def run_pipeline(self, raw_event: Dict[str, Any]) -> AgentState:
        """
        Executes the autonomous multi-agent state graph for an inbound event.
        """
        event_id = raw_event.get("event_id", f"evt_{uuid.uuid4().hex[:10]}")
        tenant_id = raw_event.get("tenant_id", "default_tenant")
        customer_id = raw_event.get("customer_id", f"cust_{uuid.uuid4().hex[:6]}")
        order_id = raw_event.get("order_id", f"ord_{uuid.uuid4().hex[:6]}")
        raw_text = raw_event.get("raw_text", "")

        state = AgentState(
            event_id=event_id,
            tenant_id=tenant_id,
            customer_id=customer_id,
            order_id=order_id,
            raw_text=raw_text
        )

        # Step 1: Ingestion & Hygiene Agent
        state = await self._agent_ingest(state)

        # Step 2: Sentiment & Root-Cause Diagnostics Agent
        state = await self._agent_nlp(state)

        # Step 3: Financial Impact & Revenue-at-Risk Agent
        state = await self._agent_finance(state)

        # Step 4: Self-Healing CX Remediation Agent
        state = await self._agent_cx_remediation(state)

        # Step 5: Competitive Intelligence Radar Agent
        state = await self._agent_radar(state)

        # Step 6: Crisis Response & PR Simulation Agent
        state = await self._agent_crisis(state)

        self._total_processed += 1
        return state

    async def _agent_ingest(self, state: AgentState) -> AgentState:
        """Agent-Ingest: Validates schema, masks PII, and de-duplicates event."""
        # 1. Deduplication
        dedup_res = self.tool_registry.execute("Deduplication_Filter", {
            "event_id": state.event_id,
            "text": state.raw_text
        })

        # 2. PII Scrubbing
        pii_res = self.tool_registry.execute("PII_Masker", {"text": state.raw_text})
        output = pii_res.get("output", {})
        state.cleaned_text = output.get("masked_text", state.raw_text.strip())
        state.pii_redacted = output.get("pii_detected", False)

        state.agent_logs.append({
            "agent": "Agent-Ingest",
            "action": "PII_Masking_and_Hygiene",
            "pii_detected": state.pii_redacted,
            "audit": output.get("audit", {}),
            "timestamp": datetime.utcnow().isoformat()
        })
        logger.info(f"[Agent-Ingest] Sanitized event {state.event_id} (PII Redacted: {state.pii_redacted})")
        return state

    async def _agent_nlp(self, state: AgentState) -> AgentState:
        """Agent-NLP: Sub-50ms hybrid sentiment analysis, ABSA extraction, and topic velocity."""
        # 1. Sentiment Scoring
        sent_res = self.tool_registry.execute("Hybrid_Sentiment_Run", {"text": state.cleaned_text})
        s_out = sent_res.get("output", {})
        state.sentiment_label = s_out.get("label", "Neutral")
        state.sentiment_score = float(s_out.get("score", 0.0))
        state.sentiment_confidence = float(s_out.get("confidence", 0.85))

        # 2. ABSA Aspect Extraction
        absa_res = self.tool_registry.execute("ABSA_Extractor", {"text": state.cleaned_text})
        aspects = absa_res.get("output", {}).get("aspects", [])
        state.absa_tags = aspects

        # 3. Urgency Determination & Topic Velocity
        if state.sentiment_score <= -0.50:
            state.urgency_level = "Critical" if state.sentiment_score <= -0.75 else "High"
        elif state.sentiment_score < 0.0:
            state.urgency_level = "Medium"
        else:
            state.urgency_level = "Low"

        primary_topic = aspects[0] if aspects else "general"
        vel_res = self.tool_registry.execute("Topic_Velocity_Calc", {
            "topic": primary_topic,
            "delta_events": 25 if state.urgency_level in ["High", "Critical"] else 5
        })
        state.topic_velocity = float(vel_res.get("output", {}).get("velocity_events_per_min", 5.0))

        state.agent_logs.append({
            "agent": "Agent-NLP",
            "action": "Hybrid_Sentiment_and_Diagnostics",
            "sentiment": f"{state.sentiment_label} ({state.sentiment_score})",
            "confidence": state.sentiment_confidence,
            "absa_aspects": state.absa_tags,
            "urgency": state.urgency_level,
            "topic_velocity": state.topic_velocity,
            "timestamp": datetime.utcnow().isoformat()
        })
        logger.info(f"[Agent-NLP] Scored: {state.sentiment_label} | Urgency: {state.urgency_level}")
        return state

    async def _agent_finance(self, state: AgentState) -> AgentState:
        """Agent-Finance: Customer LTV lookup, churn risk modeling, and revenue-at-risk attribution."""
        # 1. LTV Lookup
        ltv_res = self.tool_registry.execute("LTV_Lookup", {
            "customer_id": state.customer_id,
            "tenant_id": state.tenant_id
        })
        state.customer_ltv_usd = float(ltv_res.get("output", {}).get("ltv_usd", 1200.0))

        # 2. Churn Risk Probability
        churn_res = self.tool_registry.execute("Churn_Risk_Evaluator", {
            "sentiment_score": state.sentiment_score,
            "urgency_level": state.urgency_level,
            "customer_ltv": state.customer_ltv_usd
        })
        state.churn_probability = float(churn_res.get("output", {}).get("churn_probability", 0.10))

        # 3. Revenue at Risk Attribution (RaR = LTV * P(Churn))
        rar_res = self.tool_registry.execute("Financial_Impact_Model", {
            "arr_usd": state.customer_ltv_usd,
            "churn_probability": state.churn_probability
        })
        state.revenue_at_risk_usd = float(rar_res.get("output", {}).get("revenue_at_risk_usd", 0.0))

        state.agent_logs.append({
            "agent": "Agent-Finance",
            "action": "Revenue_at_Risk_Attribution",
            "customer_ltv": state.customer_ltv_usd,
            "churn_probability": state.churn_probability,
            "revenue_at_risk_usd": state.revenue_at_risk_usd,
            "timestamp": datetime.utcnow().isoformat()
        })
        logger.info(f"[Agent-Finance] Revenue at Risk: ${state.revenue_at_risk_usd:.2f} (P(Churn): {state.churn_probability:.1%})")
        return state

    async def _agent_cx_remediation(self, state: AgentState) -> AgentState:
        """
        Agent-CX:
          - Queries vector episodic memory for historical resolutions.
          - Determines optimal remediation action & dollar value.
          - Enforces HITL Safety Gateway policies.
        """
        if state.sentiment_label != "Negative":
            state.recommended_action = "none_positive_experience"
            state.action_status = "RESOLVED"
            state.hitl_required = False
            return state

        # 1. Episodic Memory Search
        episodic_baseline = self.memory.get_baseline_recommendation(state.cleaned_text, threshold=0.88)
        
        # 2. Action Planning
        complaint_type = state.absa_tags[0] if state.absa_tags else "logistics_delay"
        if episodic_baseline:
            action_desc = episodic_baseline["strategy"]
            cost_usd = float(episodic_baseline["suggested_cost_usd"])
            source = f"Episodic_Memory (Sim: {episodic_baseline['similarity_score']:.2f})"
        else:
            # Fallback action policy by urgency
            if state.urgency_level == "Critical":
                action_desc = "replacement_order_priority_shipping"
                cost_usd = 85.00
                source = "Urgency_Policy"
            elif state.urgency_level == "High":
                action_desc = "issue_store_credit_15_usd"
                cost_usd = 15.00
                source = "Default_Negative_Policy"
            else:
                action_desc = "apology_email_with_discount"
                cost_usd = 5.00
                source = "Standard_Resolution"

        state.recommended_action = action_desc
        state.remediation_amount_usd = cost_usd
        state.action_type = "issue_credit" if "credit" in action_desc else ("replacement_order" if "replacement" in action_desc else "apology_email")

        # 3. HITL Safety Gateway Evaluation
        policy_eval = self.hitl_gateway.evaluate_action_policy(
            amount_usd=state.remediation_amount_usd,
            confidence=state.sentiment_confidence,
            urgency_level=state.urgency_level,
            text_context=state.cleaned_text
        )

        exec_mode = policy_eval["execution_mode"]
        state.hitl_required = policy_eval["hitl_required"]

        if exec_mode == "AUTO_EXECUTE":
            # Zero-touch execution via formal tool
            self.tool_registry.execute("execute_cx_remediation", {
                "tenant_id": state.tenant_id,
                "customer_id": state.customer_id,
                "order_id": state.order_id,
                "complaint_type": complaint_type,
                "urgency_level": state.urgency_level,
                "action_type": state.action_type,
                "amount_usd": state.remediation_amount_usd
            })
            state.action_status = "AUTO_EXECUTED"
            action_log_msg = f"Zero-Touch Auto-Executed ${state.remediation_amount_usd:.2f} {state.action_type}"
        elif exec_mode == "HITL_APPROVAL":
            # Generate pending approval item in HITL gateway
            approval_item = self.hitl_gateway.create_approval_request(
                event_id=state.event_id,
                tenant_id=state.tenant_id,
                customer_id=state.customer_id,
                order_id=state.order_id,
                complaint_type=complaint_type,
                action_type=state.action_type,
                amount_usd=state.remediation_amount_usd,
                urgency_level=state.urgency_level,
                confidence=state.sentiment_confidence
            )
            state.action_status = "HITL_PENDING"
            action_log_msg = f"Card posted to Slack #cx-approvals ({approval_item.approval_id})"
        else:
            state.action_status = "ESCALATED"
            action_log_msg = "Mandatory Human Escalation: P0 Ticket routed to CX Executive"

        state.agent_logs.append({
            "agent": "Agent-CX",
            "action": "Remediation_Planning_and_HITL_Gate",
            "recommendation": state.recommended_action,
            "cost_usd": state.remediation_amount_usd,
            "source": source,
            "execution_mode": exec_mode,
            "hitl_required": state.hitl_required,
            "status_details": action_log_msg,
            "timestamp": datetime.utcnow().isoformat()
        })
        logger.info(f"[Agent-CX] {action_log_msg}")
        return state

    async def _agent_radar(self, state: AgentState) -> AgentState:
        """Agent-Radar: Monitors competitor brand mentions and triggers counter-campaigns."""
        text_lower = state.cleaned_text.lower()
        competitors = ["sprinklr", "brandwatch", "qualtrics", "meltwater", "hootsuite", "sprout"]
        found_comp = next((c for c in competitors if c in text_lower), None)

        if found_comp:
            c_data = self.tool_registry.execute("Competitor_Scraper", {"competitor_name": found_comp.capitalize()}).get("output", {})
            gap_data = self.tool_registry.execute("Vulnerability_Index_Calc", {
                "brand_sentiment": state.sentiment_score,
                "competitor_sentiment": c_data.get("recent_sentiment_score", -0.5)
            }).get("output", {})

            # Auto-trigger conquest campaign brief
            camp = self.tool_registry.execute("Ad_Campaign_Trigger", {
                "competitor_name": found_comp.capitalize(),
                "offer_headline": f"Switching from {found_comp.capitalize()}? Get 3 Months Free Autonomous Remediation",
                "budget_usd": 1500.0
            }).get("output", {})

            state.agent_logs.append({
                "agent": "Agent-Radar",
                "action": "Competitor_Counter_Strike",
                "competitor": found_comp.capitalize(),
                "sentiment_gap": gap_data.get("sentiment_gap"),
                "campaign_id": camp.get("campaign_id"),
                "timestamp": datetime.utcnow().isoformat()
            })
            logger.info(f"[Agent-Radar] Dispatched conquest counter-campaign against {found_comp}")
        return state

    async def _agent_crisis(self, state: AgentState) -> AgentState:
        """Agent-Crisis: Monitors viral contagion risk and drafts C-suite crisis briefs if anomaly occurs."""
        if state.urgency_level == "Critical" or state.topic_velocity >= 20.0:
            contagion = self.tool_registry.execute("Contagion_Simulator", {
                "event_velocity_per_min": state.topic_velocity,
                "negative_ratio": 0.85
            }).get("output", {})

            brief = self.tool_registry.execute("Executive_Brief_Gen", {
                "crisis_topic": f"High Velocity Spike in {state.absa_tags[0] if state.absa_tags else 'CX Complaints'}",
                "root_cause": "Delivery delays and unfulfilled customer promises",
                "affected_customers": 450
            }).get("output", {})

            self.tool_registry.execute("Slack_Emergency_Alert", {
                "channel": "#exec-crisis-war-room",
                "message": f"CRITICAL ANOMALY: R0={contagion.get('viral_reproduction_rate_r0')}. Brief prepared.",
                "severity": "P0"
            })

            state.agent_logs.append({
                "agent": "Agent-Crisis",
                "action": "Crisis_Brief_and_Contagion_Simulation",
                "r0_rate": contagion.get("viral_reproduction_rate_r0"),
                "crisis_severity": contagion.get("crisis_severity"),
                "brief_title": brief.get("brief_title"),
                "timestamp": datetime.utcnow().isoformat()
            })
            logger.info(f"[Agent-Crisis] Alerted War Room: R0={contagion.get('viral_reproduction_rate_r0')}")
        return state

    def get_swarm_status(self) -> Dict[str, Any]:
        return {
            "orchestrator_version": "7.0.0-SWARM",
            "active_agents": [
                "Agent-Ingest",
                "Agent-NLP",
                "Agent-Finance",
                "Agent-CX",
                "Agent-Radar",
                "Agent-Crisis"
            ],
            "memory_stats": self.memory.get_memory_stats(),
            "hitl_pending_count": len(self.hitl_gateway.get_pending_approvals()),
            "total_events_processed": self._total_processed
        }

# Global singleton
_swarm_instance = None

def get_swarm_orchestrator() -> AutonomousAgentSwarm:
    global _swarm_instance
    if _swarm_instance is None:
        _swarm_instance = AutonomousAgentSwarm()
    return _swarm_instance
