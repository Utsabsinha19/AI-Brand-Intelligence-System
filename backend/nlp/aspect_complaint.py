import re
from typing import List, Tuple
from backend.api.schemas import ComplaintAnalysis, AspectSentiment
from backend.nlp.absa import analyze_aspect_sentiment

COMPLAINT_TAXONOMY = {
    "logistics_delay": [
        "late", "delay", "delayed", "shipping", "delivery", "courier",
        "never arrived", "lost package", "package damaged", "box crushed"
    ],
    "product_defect": [
        "broken", "defect", "defective", "damaged", "drain", "draining",
        "hardware", "stopped working", "flimsey", "overheating", "shattered"
    ],
    "customer_service": [
        "rude", "unresponsive", "hung up", "worst support", "terrible service",
        "no reply", "ignored", "agent", "ticket unresolved", "wait time"
    ],
    "billing_pricing": [
        "refund", "double charged", "overcharged", "unauthorized", "scam",
        "hidden fee", "billing", "dispute", "cancel subscription"
    ],
    "website_app_bug": [
        "crash", "crashes", "glitch", "freeze", "error", "checkout bug",
        "login failed", "app broken", "website down"
    ]
}

CRITICAL_TRIGGERS = [
    "cancel", "canceling", "cancelling", "cancelled", "cancellation",
    "switching to", "switching competitor", "lawyer", "legal", "fraud",
    "scam", "unauthorized", "stolen", "dispute", "never buy again"
]

class StreamingAspectComplaintEngine:
    """
    Real-Time Aspect & Multi-Label Complaint Classifier.
    Assigns operational taxonomy categories and assesses risk urgency.
    """
    def evaluate(self, text: str, sentiment_label: str) -> Tuple[ComplaintAnalysis, List[AspectSentiment]]:
        t_lower = text.lower()
        matched_categories = []

        for category, triggers in COMPLAINT_TAXONOMY.items():
            for trig in triggers:
                if re.search(r'\b' + re.escape(trig) + r'\b', t_lower):
                    matched_categories.append(category)
                    break

        is_complaint = len(matched_categories) > 0 or sentiment_label == "Negative"

        # Determine Urgency Level
        urgency = "Low"
        if is_complaint:
            urgency = "Medium"
            # High Urgency
            if any(c in matched_categories for c in ["billing_pricing", "product_defect"]):
                urgency = "High"
            # Critical Urgency
            if any(re.search(r'\b' + re.escape(w) + r'\b', t_lower) for w in CRITICAL_TRIGGERS):
                urgency = "Critical"

        complaint_analysis = ComplaintAnalysis(
            is_complaint=is_complaint,
            confidence=0.92 if is_complaint else 0.85,
            categories=matched_categories,
            urgency_level=urgency
        )

        # Aspect Attribution
        raw_absa = analyze_aspect_sentiment(text)
        aspect_list = []
        for aspect_name, data in raw_absa.items():
            if data["mentioned"]:
                aspect_list.append(AspectSentiment(
                    aspect=aspect_name,
                    sentiment=data["sentiment"],
                    score=data["score"],
                    mentioned=True
                ))

        return complaint_analysis, aspect_list
