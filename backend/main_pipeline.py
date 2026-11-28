from backend.ingestion.load_data import load_dataset
from backend.nlp.preprocessing import clean_text
from backend.nlp.sentiment import analyze_sentiment, get_sentiment_details
from backend.nlp.topic_model import generate_topics
from backend.nlp.keywords import extract_keywords
from backend.nlp.complaint_detection import detect_complaint
from backend.nlp.absa import analyze_aspect_sentiment, summarize_aspects
from backend.nlp.intent_classification import classify_intent_and_risk
from backend.nlp.insights import generate_insight, generate_enterprise_insights
from backend.nlp.closed_loop import generate_incident_tickets, build_slack_alert_payload

def run_pipeline(file_path, industry: str = "ecommerce"):
    """
    Orchestrates the end-to-end Enterprise AI Consumer Intelligence Pipeline:
    1. Ingestion & PII Masking
    2. Text Cleaning & Normalization
    3. Sentiment Intensity Analysis
    4. Aspect-Based Sentiment Analysis (ABSA: Multi-Industry Taxonomies)
    5. Intent & Risk Classification (Severity Scoring)
    6. Lexical Complaint Detection
    7. LDA Topic Modeling & TF-IDF Keywords
    8. Multi-Dimensional Root-Cause Diagnostic Synthesis
    9. Closed-Loop Ticket Generation & Alert Webhook Dispatch
    """
    # 1. Ingestion with Automated PII Masking
    df = load_dataset(file_path, apply_pii_masking=True)
    pii_audit = df.attrs.get("pii_audit", {"emails": 0, "phones": 0, "cards": 0, "ips": 0, "total": 0})

    # 2. Text Normalization
    df['cleaned_text'] = df['text'].apply(clean_text)

    # 3. Sentiment Intensity Scoring
    sentiment_details = df['text'].apply(get_sentiment_details)
    df['sentiment'] = [d['sentiment'] for d in sentiment_details]
    df['polarity_score'] = [d['compound'] for d in sentiment_details]

    # 4. Lexical Complaint Detection
    df['complaint'] = df['cleaned_text'].apply(detect_complaint)

    # 5. Aspect-Based Sentiment Analysis (ABSA)
    df['absa_results'] = df['text'].apply(lambda t: analyze_aspect_sentiment(t, industry=industry))
    aspect_summary = summarize_aspects(df, 'absa_results', industry=industry)

    # 6. Intent & Threat Classification
    intent_data = [
        classify_intent_and_risk(text, sent)
        for text, sent in zip(df['text'], df['sentiment'])
    ]
    df['intent'] = [item['intent'] for item in intent_data]
    df['severity'] = [item['severity'] for item in intent_data]
    df['is_threat'] = [item['is_threat'] for item in intent_data]

    # 7. Topic Modeling & Keywords Extraction
    # Safety check: if dataset is very small, guard against empty vocabulary
    valid_texts = [t for t in df['cleaned_text'] if len(t.strip()) > 0]
    if len(valid_texts) >= 3:
        try:
            topics = generate_topics(valid_texts, num_topics=min(3, len(valid_texts)))
        except Exception:
            topics = ["(Topic model requires larger text sample)"]
        try:
            keywords = list(extract_keywords(valid_texts))
        except Exception:
            keywords = ["feedback", "customer", "product"]
    else:
        topics = ["(Topic model requires at least 3 text samples)"]
        keywords = ["feedback", "review", "experience"]

    # 8. Macro-Metric Aggregations
    total_records = len(df) if len(df) > 0 else 1
    negative_count = len(df[df['sentiment'] == "Negative"])
    positive_count = len(df[df['sentiment'] == "Positive"])
    neutral_count = len(df[df['sentiment'] == "Neutral"])
    complaint_count = len(df[df['complaint'] == "Complaint"])
    critical_count = len(df[df['severity'] == "Critical"])

    negative_percent = (negative_count / total_records) * 100
    positive_percent = (positive_count / total_records) * 100
    neutral_percent = (neutral_count / total_records) * 100
    complaint_percent = (complaint_count / total_records) * 100

    intent_counts = df['intent'].value_counts().to_dict()
    severity_counts = df['severity'].value_counts().to_dict()

    # 9. Enterprise Root-Cause Diagnostic Synthesis
    enterprise_insights = generate_enterprise_insights(
        negative_percent=negative_percent,
        complaint_percent=complaint_percent,
        aspect_summary=aspect_summary,
        intent_counts=intent_counts,
        critical_count=critical_count
    )

    # Maintain backward compatibility with legacy single-string insight field
    legacy_insight = enterprise_insights["recommendation"]

    # 10. Closed-Loop Incident Automation
    generated_tickets = generate_incident_tickets(df)
    slack_alert = build_slack_alert_payload(
        negative_percent=negative_percent,
        complaint_percent=complaint_percent,
        critical_ticket_count=critical_count
    )

    return {
        # Baseline Contract
        "dataframe": df,
        "topics": topics,
        "keywords": keywords,
        "insight": legacy_insight,
        "negative_percent": negative_percent,
        "complaint_percent": complaint_percent,
        
        # Enterprise Extensions
        "positive_percent": positive_percent,
        "neutral_percent": neutral_percent,
        "aspect_summary": aspect_summary,
        "intent_counts": intent_counts,
        "severity_counts": severity_counts,
        "enterprise_insights": enterprise_insights,
        "tickets": generated_tickets,
        "slack_alert": slack_alert,
        "pii_audit": pii_audit
    }