def generate_insight(negative_percent, complaint_percent):
    """
    Generates high-level business recommendation string based on
    macro sentiment and complaint thresholds. Backward compatible.
    """
    if negative_percent > 50:
        return (
            "Consumers are expressing strong dissatisfaction "
            "towards the brand. Immediate executive remediation is recommended."
        )
    elif complaint_percent > 40:
        return (
            "Customer complaints are rising rapidly across key touchpoints. "
            "Customer support workflows and fulfillment logistics should be audited immediately."
        )
    elif negative_percent > 25:
        return (
            "Elevated friction detected in customer feedback. "
            "Proactive monitoring and targeted outreach to dissatisfied segments is advised."
        )
    else:
        return (
            "Overall consumer sentiment appears stable with manageable complaint levels. "
            "Continue tracking emerging aspect feedback."
        )

def generate_enterprise_insights(negative_percent, complaint_percent, aspect_summary=None, intent_counts=None, critical_count=0):
    """
    Generates a multi-dimensional enterprise root-cause diagnostic synthesis.
    Returns:
      {
        "headline": str,
        "root_cause": str,
        "risk_level": "CRITICAL" | "ELEVATED" | "MODERATE" | "STABLE",
        "department_actions": list[dict],
        "top_failing_aspect": str,
        "recommendation": str
      }
    """
    # 1. Evaluate top failing aspect
    top_failing_aspect = "None Identified"
    highest_neg_aspect_pct = 0.0
    if aspect_summary:
        for item in aspect_summary:
            if item.get("Negative %", 0.0) > highest_neg_aspect_pct and item.get("Mentions", 0) > 0:
                highest_neg_aspect_pct = item["Negative %"]
                top_failing_aspect = item["Aspect"]

    # 2. Determine Risk Level
    if negative_percent > 45 or critical_count >= 3:
        risk_level = "CRITICAL"
        headline = "Critical Operational Distress: Urgent Intervention Required"
        root_cause = (
            f"Widespread brand dissatisfaction driven primarily by friction in '{top_failing_aspect}'. "
            f"With {critical_count} critical incident signals detected, immediate escalation to leadership is mandated."
        )
    elif negative_percent > 25 or complaint_percent > 30 or critical_count >= 1:
        risk_level = "ELEVATED"
        headline = "Elevated Customer Churn & Friction Detected"
        root_cause = (
            f"Noticeable spike in negative sentiment, with '{top_failing_aspect}' emerging as the primary consumer grievance. "
            f"Unresolved friction points risk spilling over into public reviews."
        )
    else:
        risk_level = "STABLE"
        headline = "Healthy Brand Sentiment & Manageable Operational Load"
        root_cause = (
            f"Consumer sentiment is predominantly positive or neutral. "
            f"Minor friction observed in '{top_failing_aspect}' remains within normal operating thresholds."
        )

    # 3. Formulate Departmental Actions
    actions = [
        {
            "department": "Customer Experience (CX)",
            "priority": "HIGH" if complaint_percent > 20 else "MEDIUM",
            "directive": "Deploy proactive outreach to customers flagged with high severity or refund escalations."
        },
        {
            "department": "Fulfillment & Logistics",
            "priority": "HIGH" if "Shipping" in top_failing_aspect else "LOW",
            "directive": "Review regional carrier transit SLAs and tracking update notification latency."
        },
        {
            "department": "Product & Engineering",
            "priority": "HIGH" if "Quality" in top_failing_aspect or "Usability" in top_failing_aspect else "LOW",
            "directive": "Audit recent build releases or firmware updates for reported hardware or UX regression."
        }
    ]

    base_recommendation = generate_insight(negative_percent, complaint_percent)

    return {
        "headline": headline,
        "root_cause": root_cause,
        "risk_level": risk_level,
        "top_failing_aspect": top_failing_aspect,
        "department_actions": actions,
        "recommendation": base_recommendation
    }