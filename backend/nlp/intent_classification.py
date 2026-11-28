import re

INTENT_RULES = [
    {
        "intent": "Churn Risk Signal",
        "severity": "Critical",
        "keywords": [
            "cancel", "canceling", "cancelled", "cancellation", "switch to",
            "switching to", "leaving", "quit", "unsubscribe", "never buy again",
            "lost a customer", "switching competitor", "closing account"
        ]
    },
    {
        "intent": "Billing / Refund Escalation",
        "severity": "High",
        "keywords": [
            "refund", "charged", "billing", "unauthorized", "scam",
            "money back", "overcharged", "dispute", "fraud", "double charged",
            "stolen", "receipt", "invoice"
        ]
    },
    {
        "intent": "Product Bug / Defect",
        "severity": "High",
        "keywords": [
            "broken", "defect", "defective", "damaged", "drain", "draining",
            "not working", "crash", "crashes", "freeze", "error", "glitch",
            "flaw", "hardware failure", "stopped working"
        ]
    },
    {
        "intent": "Service Failure",
        "severity": "Medium",
        "keywords": [
            "support", "service", "rude", "unresponsive", "waited hours",
            "terrible support", "horrible", "delay", "delayed", "late delivery",
            "poor service", "ignored", "no reply", "hold"
        ]
    },
    {
        "intent": "Feature Request",
        "severity": "Low",
        "keywords": [
            "would be great", "please add", "feature request", "wish it had",
            "hope you add", "suggestion", "add option", "can you provide"
        ]
    }
]

def classify_intent_and_risk(text, sentiment="Neutral"):
    """
    Classifies the customer intent and evaluates organizational threat/risk level.
    Returns:
      {
        "intent": str,
        "severity": "Critical" | "High" | "Medium" | "Low",
        "is_threat": bool,
        "trigger_words": list[str]
      }
    """
    if not isinstance(text, str):
        return {
            "intent": "General Feedback",
            "severity": "Low",
            "is_threat": False,
            "trigger_words": []
        }

    t_lower = text.lower()

    for rule in INTENT_RULES:
        matches = []
        for kw in rule["keywords"]:
            if re.search(r'\b' + re.escape(kw) + r'\b', t_lower):
                matches.append(kw)

        if matches:
            # Sarcasm or positive context dampener:
            # If sentiment is explicitly positive and intent wasn't Churn Risk, treat as general
            if sentiment == "Positive" and rule["intent"] not in ["Feature Request"]:
                continue

            is_threat = rule["severity"] in ["Critical", "High"]
            return {
                "intent": rule["intent"],
                "severity": rule["severity"],
                "is_threat": is_threat,
                "trigger_words": matches
            }

    # Default fallback
    if sentiment == "Negative":
        return {
            "intent": "Service Failure",
            "severity": "Medium",
            "is_threat": False,
            "trigger_words": []
        }

    return {
        "intent": "General Feedback",
        "severity": "Low",
        "is_threat": False,
        "trigger_words": []
    }
