import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

from backend.api.schemas import (
    HITLApprovalItem,
    HITLDecisionRequest,
    HITLDecisionResult
)
from backend.agents.tools import get_tool_registry

logger = logging.getLogger("agents.hitl")

class HITLSafetyGateway:
    """
    Human-In-The-Loop (HITL) Safety Policy Engine (v7.0).
    Enforces deterministic execution boundaries:
      - Amount <= $25.00 AND Confidence >= 0.90 -> Autonomous Execute (Zero-Touch)
      - $25.00 < Amount <= $250.00 -> HITL Approval Required (Slack #cx-approvals card)
      - Amount > $250.00 OR Urgency == "Critical" OR Legal keywords -> Mandatory Human Escalation
    """

    LEGAL_TRIGGER_WORDS = ["lawsuit", "lawyer", "attorney", "sue", "suing", "class-action", "court", "arbitration"]

    def __init__(self):
        self._pending_approvals: Dict[str, HITLApprovalItem] = {}
        self._decision_history: List[HITLApprovalItem] = []
        self._seed_sample_pending_approval()

    def _seed_sample_pending_approval(self):
        """Seeds a sample pending approval card for interactive exploration."""
        sample = HITLApprovalItem(
            approval_id="hitl_seed_101",
            event_id="evt_sample_99",
            tenant_id="tenant_acme",
            customer_id="cust_enterprise_88",
            order_id="ord_9912",
            complaint_type="damaged_goods",
            action_type="issue_credit",
            amount_usd=150.00,
            urgency_level="High",
            confidence=0.88,
            status="PENDING",
            slack_channel="#cx-approvals",
            slack_card_preview={
                "channel": "#cx-approvals",
                "blocks": [
                    {
                        "type": "header",
                        "text": {"type": "plain_text", "text": "🚨 CX Remediation Approval Required"}
                    },
                    {
                        "type": "section",
                        "fields": [
                            {"type": "mrkdwn", "text": "*Customer:* cust_enterprise_88"},
                            {"type": "mrkdwn", "text": "*Order ID:* ord_9912"},
                            {"type": "mrkdwn", "text": "*Action:* issue_credit ($150.00 USD)"},
                            {"type": "mrkdwn", "text": "*Complaint:* damaged_goods (Urgency: High)"}
                        ]
                    },
                    {
                        "type": "actions",
                        "elements": [
                            {"type": "button", "text": {"type": "plain_text", "text": "Approve $150 Credit"}, "style": "primary", "value": "approve"},
                            {"type": "button", "text": {"type": "plain_text", "text": "Reject"}, "style": "danger", "value": "reject"}
                        ]
                    }
                ]
            }
        )
        self._pending_approvals[sample.approval_id] = sample

    def evaluate_action_policy(
        self,
        amount_usd: float,
        confidence: float,
        urgency_level: str,
        text_context: str = ""
    ) -> Dict[str, Any]:
        """
        Evaluates boundary conditions:
        Returns execution_mode: "AUTO_EXECUTE", "HITL_APPROVAL", or "ESCALATE_TO_HUMAN"
        """
        text_lower = text_context.lower()
        has_legal = any(w in text_lower for w in self.LEGAL_TRIGGER_WORDS)

        if amount_usd > 250.00 or urgency_level == "Critical" or has_legal:
            return {
                "execution_mode": "ESCALATE_TO_HUMAN",
                "hitl_required": True,
                "reason": "Mandatory Escalation: Amount > $250.00, Critical urgency, or legal trigger flagged."
            }
        elif 25.00 < amount_usd <= 250.00 or confidence < 0.90:
            return {
                "execution_mode": "HITL_APPROVAL",
                "hitl_required": True,
                "reason": f"HITL Approval Required: Amount (${amount_usd:.2f}) within $25-$250 boundary."
            }
        else:
            return {
                "execution_mode": "AUTO_EXECUTE",
                "hitl_required": False,
                "reason": f"Autonomous Execute: Amount (${amount_usd:.2f} <= $25.00) and confidence ({confidence:.2f} >= 0.90)."
            }

    def create_approval_request(
        self,
        event_id: str,
        tenant_id: str,
        customer_id: str,
        order_id: str,
        complaint_type: str,
        action_type: str,
        amount_usd: float,
        urgency_level: str,
        confidence: float
    ) -> HITLApprovalItem:
        """Constructs a new pending approval item and formats the Slack interactive card."""
        slack_card = {
            "channel": "#cx-approvals",
            "blocks": [
                {
                    "type": "header",
                    "text": {"type": "plain_text", "text": "🚨 CX Remediation Approval Required"}
                },
                {
                    "type": "section",
                    "fields": [
                        {"type": "mrkdwn", "text": f"*Customer:* {customer_id}"},
                        {"type": "mrkdwn", "text": f"*Order ID:* {order_id}"},
                        {"type": "mrkdwn", "text": f"*Action:* {action_type} (${amount_usd:.2f} USD)"},
                        {"type": "mrkdwn", "text": f"*Complaint:* {complaint_type} (Urgency: {urgency_level})"}
                    ]
                },
                {
                    "type": "actions",
                    "elements": [
                        {"type": "button", "text": {"type": "plain_text", "text": f"Approve ${amount_usd:.2f}"}, "style": "primary", "value": "approve"},
                        {"type": "button", "text": {"type": "plain_text", "text": "Reject"}, "style": "danger", "value": "reject"}
                    ]
                }
            ]
        }

        item = HITLApprovalItem(
            event_id=event_id,
            tenant_id=tenant_id,
            customer_id=customer_id,
            order_id=order_id,
            complaint_type=complaint_type,
            action_type=action_type,
            amount_usd=amount_usd,
            urgency_level=urgency_level,
            confidence=confidence,
            status="PENDING",
            slack_card_preview=slack_card
        )

        self._pending_approvals[item.approval_id] = item
        logger.info(f"[HITL-Gateway] Created approval request {item.approval_id} for ${amount_usd:.2f}")
        return item

    def get_pending_approvals(self) -> List[HITLApprovalItem]:
        return list(self._pending_approvals.values())

    def process_decision(self, req: HITLDecisionRequest) -> HITLDecisionResult:
        """Processes human approval, rejection, or escalation."""
        item = self._pending_approvals.get(req.approval_id)
        if not item:
            raise ValueError(f"Approval ID '{req.approval_id}' not found.")

        item.decided_at = datetime.utcnow()
        item.decided_by = req.decided_by
        item.decision_notes = req.notes

        tool_registry = get_tool_registry()

        if req.decision.upper() == "APPROVE":
            item.status = "APPROVED"
            # Dispatch actual execution via tool
            exec_res = tool_registry.execute("execute_cx_remediation", {
                "tenant_id": item.tenant_id,
                "customer_id": item.customer_id,
                "order_id": item.order_id,
                "complaint_type": item.complaint_type,
                "urgency_level": item.urgency_level,
                "action_type": item.action_type,
                "amount_usd": item.amount_usd
            })
            del self._pending_approvals[req.approval_id]
            self._decision_history.append(item)
            return HITLDecisionResult(
                approval_id=item.approval_id,
                status="APPROVED_AND_EXECUTED",
                message=f"Action '{item.action_type}' for ${item.amount_usd:.2f} was approved by {req.decided_by} and executed via API.",
                executed_action=item.action_type
            )
        elif req.decision.upper() == "REJECT":
            item.status = "REJECTED"
            del self._pending_approvals[req.approval_id]
            self._decision_history.append(item)
            return HITLDecisionResult(
                approval_id=item.approval_id,
                status="REJECTED",
                message=f"Action '{item.action_type}' for ${item.amount_usd:.2f} was rejected by {req.decided_by}.",
                executed_action=None
            )
        else:
            item.status = "ESCALATED"
            del self._pending_approvals[req.approval_id]
            self._decision_history.append(item)
            return HITLDecisionResult(
                approval_id=item.approval_id,
                status="ESCALATED",
                message=f"Action '{item.action_type}' was escalated to CX VP.",
                executed_action=None
            )

# Global singleton
_hitl_gateway = None

def get_hitl_gateway() -> HITLSafetyGateway:
    global _hitl_gateway
    if _hitl_gateway is None:
        _hitl_gateway = HITLSafetyGateway()
    return _hitl_gateway
