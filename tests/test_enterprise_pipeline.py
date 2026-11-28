import os
import sys

# Set standard output encoding for windows console
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Ensure project root is in python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.nlp.pii_masking import mask_pii
from backend.nlp.absa import analyze_aspect_sentiment, summarize_aspects
from backend.nlp.intent_classification import classify_intent_and_risk
from backend.nlp.closed_loop import generate_incident_tickets, build_slack_alert_payload
from backend.main_pipeline import run_pipeline

def test_pii_masking():
    sample_text = (
        "Hello, my name is John and my email is john.doe@example.com. "
        "Call me at +1-555-123-4567 or 4111-2222-3333-4444. Server IP is 192.168.1.50."
    )
    sanitized, audit = mask_pii(sample_text)
    print("\n--- PII MASKING TEST ---")
    print("Original:", sample_text)
    print("Sanitized:", sanitized)
    print("Audit:", audit)
    
    assert "[REDACTED_EMAIL]" in sanitized or "[EMAIL_REDACTED]" in sanitized
    assert "[REDACTED_PHONE]" in sanitized or "[PHONE_REDACTED]" in sanitized
    assert "[REDACTED_FINANCIAL]" in sanitized or "[CARD_REDACTED]" in sanitized
    assert "[REDACTED_IP]" in sanitized or "[IP_REDACTED]" in sanitized
    assert audit["total"] >= 4
    print("[PASS] PII Masking Test Passed!")

def test_absa():
    text = "The camera and screen quality are amazing, but delivery was delayed and customer support was rude and unhelpful."
    res = analyze_aspect_sentiment(text)
    print("\n--- ABSA TEST ---")
    print("Text:", text)
    print("Results:")
    for aspect, data in res.items():
        if data["mentioned"]:
            print(f"  {aspect}: {data['sentiment']} (score: {data['score']})")
            
    assert res["Product Quality & Performance"]["sentiment"] == "Positive"
    assert res["Shipping & Delivery"]["sentiment"] == "Negative"
    assert res["Customer Support & Responsiveness"]["sentiment"] == "Negative"
    print("[PASS] ABSA Test Passed!")

def test_intent_classification():
    text1 = "I am canceling my subscription and switching to your competitor because of continuous issues."
    intent1 = classify_intent_and_risk(text1, "Negative")
    print("\n--- INTENT TEST 1 ---")
    print(text1, "-->", intent1)
    assert intent1["intent"] == "Churn Risk Signal"
    assert intent1["severity"] == "Critical"

    text2 = "I was double charged and need a refund immediately!"
    intent2 = classify_intent_and_risk(text2, "Negative")
    print("--- INTENT TEST 2 ---")
    print(text2, "-->", intent2)
    assert intent2["intent"] == "Billing / Refund Escalation"
    assert intent2["severity"] == "High"
    print("[PASS] Intent Classification Test Passed!")

def test_full_pipeline():
    data_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'sample_reviews.csv')
    results = run_pipeline(data_path)
    print("\n--- FULL PIPELINE TEST ---")
    print("Processed Records:", len(results["dataframe"]))
    print("Negative %:", results["negative_percent"])
    print("Complaint %:", results["complaint_percent"])
    print("Aspect Summary Rows:", len(results["aspect_summary"]))
    print("Generated Tickets:", len(results["tickets"]))
    print("Slack Alert Active:", results["slack_alert"]["alert_active"])
    print("PII Redactions Audit:", results["pii_audit"])
    print("Enterprise Headline:", results["enterprise_insights"]["headline"])
    
    # Assertions for enterprise contract
    assert "dataframe" in results
    assert "aspect_summary" in results
    assert "tickets" in results
    assert "slack_alert" in results
    assert "enterprise_insights" in results
    assert "pii_audit" in results
    print("[PASS] Full Pipeline Execution Test Passed!")

if __name__ == "__main__":
    test_pii_masking()
    test_absa()
    test_intent_classification()
    test_full_pipeline()
    print("\n[SUCCESS] ALL ENTERPRISE TEST SUITES PASSED SUCCESSFULLY!")
