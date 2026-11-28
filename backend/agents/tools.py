import time
import hashlib
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

from backend.nlp.pii_masking import mask_pii
from backend.nlp.hybrid_sentiment import HybridSentimentEngine
from backend.api.schemas import CXRemediationToolParameters

logger = logging.getLogger("agents.tools")

class ToolRegistry:
    """
    Formal Tool Registry for BrandSynapse Multi-Agent Swarm (v7.0).
    Exposes tool contracts, parameter validation, and execution handlers across the 6 specialized agents.
    """

    def __init__(self):
        self.sentiment_engine = HybridSentimentEngine()
        self._dedup_hashes = set()
        self._tools = {
            # Agent-Ingest Tools
            "PII_Masker": self.pii_masker,
            "Schema_Validator": self.schema_validator,
            "Deduplication_Filter": self.deduplication_filter,
            # Agent-NLP Tools
            "Hybrid_Sentiment_Run": self.hybrid_sentiment_run,
            "ABSA_Extractor": self.absa_extractor,
            "Topic_Velocity_Calc": self.topic_velocity_calc,
            # Agent-Finance Tools
            "LTV_Lookup": self.ltv_lookup,
            "Churn_Risk_Evaluator": self.churn_risk_evaluator,
            "Financial_Impact_Model": self.financial_impact_model,
            # Agent-CX Tools
            "Order_Status_Check": self.order_status_check,
            "Credit_Issuer_API": self.credit_issuer_api,
            "Zendesk_Ticket_Automator": self.zendesk_ticket_automator,
            "execute_cx_remediation": self.execute_cx_remediation,
            # Agent-Radar Tools
            "Competitor_Scraper": self.competitor_scraper,
            "Vulnerability_Index_Calc": self.vulnerability_index_calc,
            "Ad_Campaign_Trigger": self.ad_campaign_trigger,
            # Agent-Crisis Tools
            "Contagion_Simulator": self.contagion_simulator,
            "Executive_Brief_Gen": self.executive_brief_gen,
            "Slack_Emergency_Alert": self.slack_emergency_alert,
        }

    def list_tools(self) -> List[Dict[str, Any]]:
        """Returns metadata and JSON contracts for all registered tools."""
        return [
            {
                "tool_name": "execute_cx_remediation",
                "agent": "Agent-CX",
                "description": "Validates customer order status and issues autonomous refund or store credit based on predefined financial risk policies.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "tenant_id": {"type": "string"},
                        "customer_id": {"type": "string"},
                        "order_id": {"type": "string"},
                        "complaint_type": {"type": "string", "enum": ["logistics_delay", "damaged_goods", "billing_error", "product_defect"]},
                        "urgency_level": {"type": "string", "enum": ["Low", "Medium", "High", "Critical"]},
                        "action_type": {"type": "string", "enum": ["issue_credit", "replacement_order", "apology_email", "escalate_to_human"]},
                        "amount_usd": {"type": "number"}
                    },
                    "required": ["tenant_id", "customer_id", "order_id", "complaint_type", "action_type", "amount_usd"]
                }
            },
            {
                "tool_name": "PII_Masker",
                "agent": "Agent-Ingest",
                "description": "Sanitizes personally identifiable information (PII) with sub-1.5ms execution.",
                "parameters": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}
            },
            {
                "tool_name": "Hybrid_Sentiment_Run",
                "agent": "Agent-NLP",
                "description": "Executes sub-50ms hybrid sentiment analysis and returns polarity, score, and confidence.",
                "parameters": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}
            },
            {
                "tool_name": "Financial_Impact_Model",
                "agent": "Agent-Finance",
                "description": "Calculates direct revenue-at-risk from ARR and churn probability.",
                "parameters": {"type": "object", "properties": {"arr_usd": {"type": "number"}, "churn_probability": {"type": "number"}}, "required": ["arr_usd", "churn_probability"]}
            }
        ]

    def execute(self, tool_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Dispatches tool execution with latency tracking."""
        if tool_name not in self._tools:
            raise ValueError(f"Tool '{tool_name}' not found in Swarm Tool Registry.")

        start_time = time.time()
        func = self._tools[tool_name]
        try:
            output = func(**parameters)
            elapsed_ms = round((time.time() - start_time) * 1000, 2)
            return {
                "status": "SUCCESS",
                "output": output,
                "execution_time_ms": elapsed_ms
            }
        except Exception as e:
            elapsed_ms = round((time.time() - start_time) * 1000, 2)
            logger.error(f"Error executing tool {tool_name}: {e}")
            return {
                "status": "ERROR",
                "error": str(e),
                "execution_time_ms": elapsed_ms
            }

    # ==================== Agent-Ingest Tools ====================

    def pii_masker(self, text: str) -> Dict[str, Any]:
        cleaned, audit = mask_pii(text)
        return {"masked_text": cleaned, "pii_detected": audit["total"] > 0, "audit": audit}

    def schema_validator(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        required = ["event_id", "tenant_id", "raw_text"]
        missing = [f for f in required if f not in payload]
        return {"valid": len(missing) == 0, "missing_fields": missing}

    def deduplication_filter(self, event_id: str, text: str) -> Dict[str, Any]:
        h = hashlib.sha256(f"{event_id}:{text}".encode()).hexdigest()
        is_duplicate = h in self._dedup_hashes
        if not is_duplicate:
            self._dedup_hashes.add(h)
        return {"is_duplicate": is_duplicate, "hash": h}

    # ==================== Agent-NLP Tools ====================

    def hybrid_sentiment_run(self, text: str) -> Dict[str, Any]:
        score = self.sentiment_engine.analyze(text)
        return {
            "label": score.label,
            "score": score.score,
            "confidence": score.confidence,
            "probabilities": score.probabilities
        }

    def absa_extractor(self, text: str) -> Dict[str, Any]:
        """Extracts aspect categories and aspect-based sentiment tags."""
        text_lower = text.lower()
        aspects = []
        if any(w in text_lower for w in ["ship", "delivery", "late", "delay", "carrier", "transit"]):
            aspects.append("logistics")
        if any(w in text_lower for w in ["broken", "damage", "scratch", "packaging", "crushed", "box"]):
            aspects.append("packaging")
        if any(w in text_lower for w in ["charge", "bill", "refund", "cost", "price", "expensive"]):
            aspects.append("billing")
        if any(w in text_lower for w in ["support", "agent", "call", "rude", "ticket", "service"]):
            aspects.append("customer_support")
        if any(w in text_lower for w in ["bug", "crash", "defect", "freeze", "error"]):
            aspects.append("product_defect")
        return {"aspects": aspects or ["general_feedback"]}

    def topic_velocity_calc(self, topic: str, delta_events: int = 15, time_delta_sec: float = 60.0) -> Dict[str, Any]:
        """Calculates topic velocity derivative dTopic/dt (events/minute)."""
        rate_per_min = round((delta_events / max(time_delta_sec, 1.0)) * 60.0, 2)
        acceleration = "HIGH" if rate_per_min > 20.0 else "NORMAL"
        return {"topic": topic, "velocity_events_per_min": rate_per_min, "acceleration": acceleration}

    # ==================== Agent-Finance Tools ====================

    def ltv_lookup(self, customer_id: str, tenant_id: str = "default") -> Dict[str, Any]:
        """Simulates CRM lookup for customer historical LTV and tier."""
        # Realistic tiered LTV simulation
        if "ent" in customer_id.lower() or "acme" in tenant_id.lower():
            ltv = 36000.0
            tier = "Enterprise"
        elif "mid" in customer_id.lower():
            ltv = 8500.0
            tier = "Mid-Market"
        else:
            ltv = 1200.0
            tier = "Growth"
        return {"customer_id": customer_id, "ltv_usd": ltv, "tier": tier}

    def churn_risk_evaluator(self, sentiment_score: float, urgency_level: str, customer_ltv: float = 1200.0) -> Dict[str, Any]:
        """Evaluates churn risk probability vector based on negative severity."""
        base_p = max(0.05, min(0.95, -sentiment_score if sentiment_score < 0 else 0.05))
        if urgency_level == "Critical":
            base_p = min(0.98, base_p + 0.35)
        elif urgency_level == "High":
            base_p = min(0.92, base_p + 0.20)
        return {
            "churn_probability": round(base_p, 3),
            "risk_band": "CRITICAL" if base_p > 0.70 else ("HIGH" if base_p > 0.40 else "MODERATE")
        }

    def financial_impact_model(self, arr_usd: float, churn_probability: float) -> Dict[str, Any]:
        """Calculates direct Revenue at Risk (RaR)."""
        rar = round(arr_usd * churn_probability, 2)
        return {"revenue_at_risk_usd": rar, "exposure_ratio": round(churn_probability, 4)}

    # ==================== Agent-CX Tools ====================

    def order_status_check(self, order_id: str) -> Dict[str, Any]:
        """Validates order status in ERP / Shopify."""
        return {
            "order_id": order_id,
            "status": "DELIVERED_DELAYED",
            "carrier": "FedEx",
            "delay_days": 3,
            "item": "Premium Wireless Noise-Canceling Headset",
            "fulfillment_warehouse": "NJ-04"
        }

    def credit_issuer_api(self, customer_id: str, amount_usd: float, reason: str = "CX Remediation") -> Dict[str, Any]:
        """Simulates autonomous store credit / refund issuance via Shopify/Stripe API."""
        return {
            "transaction_id": f"txn_{hashlib.md5(f'{customer_id}{time.time()}'.encode()).hexdigest()[:10]}",
            "customer_id": customer_id,
            "amount_issued_usd": amount_usd,
            "status": "EXECUTED",
            "method": "store_credit_code",
            "code": f"SAVE-{int(amount_usd)}-{customer_id[-4:] if len(customer_id) >= 4 else '1001'}",
            "reason": reason,
            "timestamp": datetime.utcnow().isoformat()
        }

    def zendesk_ticket_automator(self, customer_id: str, subject: str, priority: str = "High") -> Dict[str, Any]:
        return {
            "ticket_id": f"zd_{int(time.time()) % 100000}",
            "customer_id": customer_id,
            "subject": subject,
            "priority": priority,
            "status": "OPEN",
            "assigned_group": "CX Escalations"
        }

    def execute_cx_remediation(self, **kwargs) -> Dict[str, Any]:
        """
        Implementation of the formal tool contract from Section 3.1:
        Parameters: tenant_id, customer_id, order_id, complaint_type, urgency_level, action_type, amount_usd.
        """
        amount = float(kwargs.get("amount_usd", 15.0))
        action = kwargs.get("action_type", "issue_credit")
        cust_id = kwargs.get("customer_id", "cust_unknown")
        
        if action == "issue_credit":
            exec_res = self.credit_issuer_api(cust_id, amount, reason=f"Autonomous CX fix for {kwargs.get('complaint_type')}")
        elif action == "replacement_order":
            exec_res = {"status": "ORDER_DISPATCHED", "replacement_order_id": f"rep_{kwargs.get('order_id')}", "amount_usd": amount}
        elif action == "apology_email":
            exec_res = {"status": "EMAIL_SENT", "template": "apology_with_discount_10pct", "amount_usd": 0.0}
        else:
            exec_res = self.zendesk_ticket_automator(cust_id, subject=f"Escalation: {kwargs.get('complaint_type')}", priority="Urgent")

        return {
            "contract_executed": True,
            "action_type": action,
            "details": exec_res,
            "timestamp": datetime.utcnow().isoformat()
        }

    # ==================== Agent-Radar Tools ====================

    def competitor_scraper(self, competitor_name: str) -> Dict[str, Any]:
        return {
            "competitor_name": competitor_name,
            "recent_sentiment_score": -0.62,
            "1h_sentiment_drop_pct": 34.5,
            "primary_vulnerability": "Subscription Price Increase + Cloud Outage",
            "sample_chatter": f"Everyone is moving away from {competitor_name} after today's pricing disaster."
        }

    def vulnerability_index_calc(self, brand_sentiment: float, competitor_sentiment: float) -> Dict[str, Any]:
        gap = round(brand_sentiment - competitor_sentiment, 3)
        return {
            "sentiment_gap": gap,
            "opportunity_window": "HIGH_VULNERABILITY" if gap >= 0.50 else "STABLE"
        }

    def ad_campaign_trigger(self, competitor_name: str, offer_headline: str, budget_usd: float = 2500.0) -> Dict[str, Any]:
        return {
            "campaign_id": f"cmp_{int(time.time()) % 10000}",
            "competitor_target": competitor_name,
            "channel": "Google_Search_Conquest_Ads",
            "headline": offer_headline,
            "budget_allocated_usd": budget_usd,
            "status": "DEPLOYED_LIVE"
        }

    # ==================== Agent-Crisis Tools ====================

    def contagion_simulator(self, event_velocity_per_min: float, negative_ratio: float) -> Dict[str, Any]:
        r0 = round(1.0 + (event_velocity_per_min / 50.0) * negative_ratio, 2)
        projected_reach_4h = int(event_velocity_per_min * 240 * (r0 ** 1.5))
        return {
            "viral_reproduction_rate_r0": r0,
            "projected_reach_4h": projected_reach_4h,
            "crisis_severity": "P0_CRITICAL" if r0 > 2.5 else "P1_ELEVATED"
        }

    def executive_brief_gen(self, crisis_topic: str, root_cause: str, affected_customers: int) -> Dict[str, Any]:
        return {
            "brief_title": f"Executive Incident Brief: {crisis_topic}",
            "root_cause": root_cause,
            "impacted_accounts": affected_customers,
            "holding_statement": f"Brand leadership is actively deploying a patch for {root_cause}. Impacted users will receive compensation.",
            "recommended_press_stance": "Transparent, immediate accountability and 1-month service credit."
        }

    def slack_emergency_alert(self, channel: str, message: str, severity: str = "P0") -> Dict[str, Any]:
        return {
            "slack_dispatched": True,
            "target_channel": channel,
            "severity": severity,
            "preview": message[:120] + "..."
        }

# Global singleton
_tool_registry = None

def get_tool_registry() -> ToolRegistry:
    global _tool_registry
    if _tool_registry is None:
        _tool_registry = ToolRegistry()
    return _tool_registry
