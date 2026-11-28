import uuid
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

from backend.api.schemas import (
    AutonomousRemediationAction,
    RemediationExecutionResult
)
from backend.storage.audit_log import get_audit_trail

logger = logging.getLogger("resolution.autonomous_agent")

class AutonomousCXResolutionAgent:
    """
    Feature 2: Autonomous "Self-Healing CX" Resolution Agents.
    Enforces a tiered autonomy matrix:
      - Low Risk (< $25): Zero-touch automated API execution (Shopify, Stripe, Zendesk).
      - Medium Risk ($25 - $150): Generates 1-click human approval card.
      - High Risk (> $150 or legal keywords): Escalates directly to senior CX managers.
    """

    LEGAL_ESCALATION_KEYWORDS = [
        "lawsuit", "attorney", "lawyer", "sue", "suing",
        "arbitration", "bbb", "ftc", "legal action", "court", "subpoena"
    ]

    def __init__(self):
        self.audit_store = get_audit_trail()

    def evaluate_complaint(
        self,
        complaint_text: str,
        author_id: str = "customer_101",
        tenant_id: str = "default_tenant",
        category: str = "shipping_delay",
        estimated_cost_usd: float = 18.50,
        event_id: Optional[str] = None
    ) -> AutonomousRemediationAction:
        """
        Evaluates an inbound customer complaint and determines the autonomous remediation tier.
        """
        if not event_id:
            event_id = f"evt_{uuid.uuid4().hex[:10]}"

        text_lower = complaint_text.lower()
        has_legal_flag = any(kw in text_lower for kw in self.LEGAL_ESCALATION_KEYWORDS)

        # 1. Tier Assignment
        if has_legal_flag or estimated_cost_usd > 150.0:
            tier = "ESCALATE_TO_HUMAN_EXECUTIVE"
            status = "ESCALATED"
            connector = "zendesk"
            action_type = "priority_executive_escalation"
            desc = f"Legal or high-dollar risk ($ {estimated_cost_usd:.2f}) flagged. Priority ticket created for CX Executive."
        elif estimated_cost_usd <= 25.0:
            tier = "ZERO_TOUCH_AUTONOMOUS"
            status = "AWAITING_APPROVAL" # Can be auto-executed or queued
            if "ship" in category.lower() or "deliver" in category.lower():
                connector = "shopify"
                action_type = "shipping_fee_refund"
                desc = f"Auto-refund of ${estimated_cost_usd:.2f} expedited shipping fee issued via Shopify API."
            else:
                connector = "stripe"
                action_type = "subscription_credit"
                desc = f"Auto-credit of ${estimated_cost_usd:.2f} applied to customer balance via Stripe API."
        else: # $25 - $150
            tier = "ONE_CLICK_APPROVAL_REQUIRED"
            status = "AWAITING_APPROVAL"
            connector = "shopify" if "product" in category.lower() else "stripe"
            action_type = "replacement_or_concession"
            desc = f"Pre-authorized concession of ${estimated_cost_usd:.2f} prepared. Requires one-click agent approval."

        action = AutonomousRemediationAction(
            event_id=event_id,
            tenant_id=tenant_id,
            author_id=author_id,
            complaint_category=category,
            credit_value_usd=estimated_cost_usd,
            tier=tier,
            connector=connector,
            action_type=action_type,
            description=desc,
            status=status
        )

        logger.info(f"Evaluated complaint: Tier={tier}, Action={action_type}, Cost=${estimated_cost_usd:.2f}")
        return action

    async def execute_remediation(
        self,
        action: AutonomousRemediationAction,
        approver_actor: str = "autonomous_system"
    ) -> RemediationExecutionResult:
        """
        Executes the resolution against simulated CRM/E-Commerce connectors and logs to audit trail.
        """
        if action.tier == "ESCALATE_TO_HUMAN_EXECUTIVE" and approver_actor == "autonomous_system":
            return RemediationExecutionResult(
                success=False,
                action_id=action.action_id,
                status="ESCALATED",
                message="High-risk action requires human executive sign-off and cannot be auto-executed.",
                tracking_reference=action.tracking_reference
            )

        # Execute simulated connector API call
        if action.connector == "shopify":
            execution_msg = f"Shopify Order API executed: {action.action_type} for account {action.author_id}. Amount: ${action.credit_value_usd:.2f}."
        elif action.connector == "stripe":
            execution_msg = f"Stripe Billing API executed: {action.action_type} credited ${action.credit_value_usd:.2f} to {action.author_id}."
        else:
            execution_msg = f"Zendesk API updated: Incident dispatched to tier-3 escalation queue for {action.author_id}."

        action.status = "EXECUTED"

        # Record to immutable audit log
        await self.audit_store.log_event(
            event_type="AUTONOMOUS_CX_REMEDIATION",
            tenant_id=action.tenant_id,
            actor=approver_actor,
            target_resource=f"customer:{action.author_id}",
            details={
                "action_id": action.action_id,
                "tier": action.tier,
                "connector": action.connector,
                "action_type": action.action_type,
                "amount_usd": action.credit_value_usd,
                "tracking_reference": action.tracking_reference
            },
            status="SUCCESS"
        )

        return RemediationExecutionResult(
            success=True,
            action_id=action.action_id,
            status="EXECUTED",
            message=execution_msg,
            tracking_reference=action.tracking_reference
        )

_agent = AutonomousCXResolutionAgent()

def get_autonomous_cx_agent() -> AutonomousCXResolutionAgent:
    return _agent
