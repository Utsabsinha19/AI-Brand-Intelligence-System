import uuid
from datetime import datetime

ACTION_MAPPINGS = {
    "Churn Risk Signal": {
        "team": "Customer Retention & VIP Care",
        "action": "Dispatch proactive outreach offering immediate account review and resolution incentive.",
        "category": "CHURN_PREVENTION"
    },
    "Billing / Refund Escalation": {
        "team": "Finance & Billing Support Tier-2",
        "action": "Expedite transaction audit, initiate refund hold clearance, and verify invoice.",
        "category": "BILLING_AUDIT"
    },
    "Product Bug / Defect": {
        "team": "Product Quality & Hardware QA",
        "action": "Log defective batch serial, flag engineering Jira ticket, and dispatch replacement unit.",
        "category": "HARDWARE_DEFECT"
    },
    "Service Failure": {
        "team": "Customer Service Operations",
        "action": "Escalate ticket to shift supervisor and conduct frontline agent service coaching.",
        "category": "SERVICE_RECOVERY"
    },
    "Feature Request": {
        "team": "Product Management",
        "action": "Aggregate into quarter backlog and tag related product module epic.",
        "category": "PRODUCT_BACKLOG"
    }
}

def generate_incident_tickets(df, max_tickets=10):
    """
    Scans processed records and auto-generates simulated enterprise
    Jira / Zendesk incident tickets for high-severity or critical threat signals.
    """
    tickets = []
    
    # Filter for threats (Critical and High severity)
    critical_rows = df[df['severity'].isin(["Critical", "High"])]
    
    for idx, row in critical_rows.head(max_tickets).iterrows():
        intent = row.get("intent", "Service Failure")
        meta = ACTION_MAPPINGS.get(intent, {
            "team": "General CX Support",
            "action": "Review feedback and respond to customer within 24 hours.",
            "category": "GENERAL_INCIDENT"
        })
        
        ticket_id = f"CX-{str(uuid.uuid4())[:8].upper()}"
        evidence = row.get("text", "")
        if len(evidence) > 120:
            evidence = evidence[:117] + "..."
            
        ticket = {
            "ticket_id": ticket_id,
            "priority": row.get("severity", "High").upper(),
            "category": meta["category"],
            "intent": intent,
            "assigned_team": meta["team"],
            "summary": f"{row.get('severity', 'High')} Incident: {intent} Detected",
            "evidence_snippet": evidence,
            "recommended_action": meta["action"],
            "sentiment_score": row.get("polarity_score", 0.0),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        tickets.append(ticket)
        
    return tickets

def build_slack_alert_payload(negative_percent, complaint_percent, critical_ticket_count):
    """
    Constructs a JSON webhook payload for Slack / Microsoft Teams alerting
    when customer dissatisfaction thresholds exceed operational tolerances.
    """
    is_alert_triggered = (
        negative_percent >= 25.0 or
        complaint_percent >= 30.0 or
        critical_ticket_count >= 1
    )
    
    severity_label = "HIGH ALERT" if (negative_percent >= 40.0 or critical_ticket_count >= 2) else "WARNING"
    
    payload = {
        "alert_active": is_alert_triggered,
        "channel": "#cx-operational-alerts",
        "severity": severity_label if is_alert_triggered else "NORMAL",
        "title": f"🚨 {severity_label}: Brand Dissatisfaction Threshold Reached" if is_alert_triggered else "✅ All CX Metrics Operating Normally",
        "metrics": {
            "negative_sentiment_rate": f"{negative_percent:.1f}%",
            "complaint_rate": f"{complaint_percent:.1f}%",
            "active_critical_incidents": critical_ticket_count
        },
        "dispatch_status": "DISPATCHED" if is_alert_triggered else "SUPPRESSED",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    return payload
