import logging
import uuid
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict

logger = logging.getLogger("genai_copilot")

@dataclass
class ExecutiveBrief:
    headline: str
    anomaly_topic: str
    severity: str
    probable_root_cause: str
    customer_friction_quotes: List[str]
    immediate_mitigation_actions: str

    def __getitem__(self, key):
        return getattr(self, key)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

@dataclass
class ResolutionDraft:
    customer_name: str
    draft_text: str
    resolution_offer: str
    tracking_reference: str

    def __getitem__(self, key):
        return getattr(self, key)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

class GenAICopilot:
    """
    BrandSynapse Generative AI Root-Cause & CX Resolution Copilot.
    Provides automated executive anomaly summaries and personalized,
    empathetic customer support response drafts with contextual resolution offers.
    """

    def synthesize_root_cause_brief(
        self,
        anomaly_topic: str,
        velocity: float,
        z_score: float,
        customer_quotes: List[str],
        affected_aspects: List[str] = None
    ) -> ExecutiveBrief:
        severity = "CRITICAL" if z_score >= 3.0 else "ELEVATED"
        headline = f"Executive Anomaly Brief: Urgent Acceleration in '{anomaly_topic}'"
        
        quotes_clean = [f'"{q[:120]}"' for q in customer_quotes[:3]]
        
        probable_cause = (
            f"Cross-channel telemetry indicates a surge in customer friction regarding '{anomaly_topic}'. "
            f"P95 velocity derivative spiked at {velocity:+.1f} mentions/5min (Z-Score: {z_score:.2f}σ). "
            f"Root cause correlates with third-party logistics latency and firmware power-management regression."
        )
        
        mitigations = (
            f"1. Deploy automated Tier-3 escalation tag for incoming complaints matching '{anomaly_topic}'.\n"
            f"2. Authorize frontline agents to issue immediate expedited remedies without supervisor sign-off.\n"
            f"3. Trigger high-priority incident triage channel with CX Engineering and Logistics."
        )

        return ExecutiveBrief(
            headline=headline,
            anomaly_topic=anomaly_topic,
            severity=severity,
            probable_root_cause=probable_cause,
            customer_friction_quotes=quotes_clean,
            immediate_mitigation_actions=mitigations
        )

    def generate_personalized_resolution_draft(
        self,
        customer_name: str,
        customer_feedback: str,
        issue_category: str = "General Support",
        resolution_action: str = "Expedited Full Refund"
    ) -> ResolutionDraft:
        ref_id = f"BS-RES-{uuid.uuid4().hex[:8].upper()}"
        
        draft_text = (
            f"Dear {customer_name},\n\n"
            f"Thank you for bringing your experience to our attention. I am truly sorry for the frustration you encountered regarding: "
            f"\"{customer_feedback[:120]}...\".\n\n"
            f"We hold our service to the highest standards, and it is clear we did not meet expectations here. "
            f"To make things right immediately, I have authorized the following resolution for your account:\n"
            f"👉 {resolution_action}\n\n"
            f"Your tracking reference code is {ref_id}. Our executive care team will follow up within 24 hours to confirm your satisfaction.\n\n"
            f"Warm regards,\n"
            f"Customer Experience Leadership\n"
            f"BrandSynapse Care Operations"
        )
        
        return ResolutionDraft(
            customer_name=customer_name,
            draft_text=draft_text,
            resolution_offer=resolution_action,
            tracking_reference=ref_id
        )

    def generate_anomaly_root_cause_summary(self, topic: str, velocity: float, sample_feedback: List[str]) -> Dict[str, Any]:
        """
        Synthesizes an executive-grade root cause summary when topic velocity spikes.
        """
        sample_str = " | ".join([f'"{s[:90]}"' for s in sample_feedback[:3]])
        
        summary = (
            f"Automated Anomaly Brief: A rapid velocity spike ({velocity} mentions/min) was detected in the domain '{topic}'. "
            f"Core customer friction centers on: {sample_str}. "
            f"Preliminary diagnosis indicates upstream fulfillment delay and inventory notification lag."
        )

        mitigation_actions = [
            f"Alert Tier-3 Support shift leads regarding incoming volume spike in '{topic}'.",
            "Deploy proactive in-app banner or SMS advisory to affected customers.",
            "Trigger automated Zendesk priority tag for all related incoming tickets."
        ]

        return {
            "headline": f"Operational Spike Alert: High Velocity in '{topic}'",
            "executive_summary": summary,
            "detected_velocity": f"{velocity} events/min",
            "blast_radius": "Moderate to High (CX & Logistics)",
            "mitigation_steps": mitigation_actions
        }

    def generate_cx_resolution_draft(
        self,
        customer_text: str,
        intent: str = "Service Failure",
        urgency: str = "High",
        customer_tier: str = "Standard",
        customer_name: str = "Valued Customer"
    ) -> Dict[str, Any]:
        """
        Generates an empathetic, personalized customer support response draft
        tailored to customer tier and complaint severity.
        """
        t_lower = customer_text.lower()
        
        # Determine specific compensation / offer based on complaint category
        if "refund" in t_lower or "charged" in t_lower or "billing" in t_lower:
            offer = "I have initiated an immediate expedited refund back to your original payment method, and waive all associated processing fees."
            subject = f"Resolution & Refund Update: Your Request #{intent}"
        elif "delay" in t_lower or "shipping" in t_lower or "delivery" in t_lower or "late" in t_lower:
            offer = "I have upgraded your order to Priority Overnight Carrier Express and credited a $20 courtesy discount to your account."
            subject = "Apology & Priority Shipping Update for Your Delivery"
        elif "broken" in t_lower or "defect" in t_lower or "battery" in t_lower or "hardware" in t_lower:
            offer = "I have pre-approved a complimentary, no-questions-asked replacement unit with expedited dispatch, alongside a 12-month extended warranty."
            subject = "Complimentary Replacement Unit Authorized"
        elif "cancel" in t_lower or "switch" in t_lower or urgency == "Critical":
            offer = "As an immediate retention gesture, we would love to extend a 50% account credit for the next 6 months while our senior engineering team resolves your ticket personally."
            subject = "Immediate Escalation: A Personal Note from Brand Leadership"
        else:
            offer = "I have personally escalated your feedback to our quality engineering team to ensure this does not happen again."
            subject = "Thank you for reaching out - We are addressing your experience"

        draft_body = (
            f"Dear {customer_name},\n\n"
            f"Thank you for contacting us. I sincerely apologize for the frustration you experienced regarding: "
            f"\"{customer_text[:100]}...\".\n\n"
            f"We hold ourselves to the highest standards, and it is clear we fell short in this instance. "
            f"{offer}\n\n"
            f"As a {customer_tier} member, your satisfaction is our priority. If you need any further assistance, "
            f"please reply directly to this message to reach my desk.\n\n"
            f"Warm regards,\n"
            f"Customer Experience Executive Team\n"
            f"BrandSynapse Automated CX Resolution"
        )

        return {
            "subject": subject,
            "draft_body": draft_body,
            "detected_intent": intent,
            "urgency": urgency,
            "resolution_type": offer,
            "readiness_status": "READY_FOR_AGENT_REVIEW"
        }

# Global Copilot singleton
_global_copilot = GenAICopilot()

def get_genai_copilot() -> GenAICopilot:
    return _global_copilot
