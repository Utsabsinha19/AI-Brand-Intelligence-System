import re
from typing import Dict, Any, List
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

analyzer = SentimentIntensityAnalyzer()

# Predefined Industry-Specific Taxonomies (v4.0 GA)
INDUSTRY_TAXONOMIES = {
    "ecommerce": {
        "Product Quality & Performance": [
            "quality", "camera", "battery", "performance", "durability",
            "hardware", "screen", "build", "material", "sound", "drain",
            "sturdy", "flimsy", "reliable", "broke", "defective", "audio"
        ],
        "Shipping & Delivery": [
            "delivery", "shipping", "courier", "package", "arrive",
            "arrived", "delay", "delayed", "late", "tracking", "carrier",
            "dispatch", "delivered", "transit", "lost", "box"
        ],
        "Customer Support & Responsiveness": [
            "support", "agent", "service", "representative", "response",
            "rep", "help", "call", "ticket", "staff", "rude", "polite",
            "helpful", "unresponsive", "chat", "email", "assisted"
        ],
        "Pricing, Billing & Value": [
            "price", "cost", "refund", "charged", "billing", "expensive",
            "cheap", "money", "value", "subscription", "fee", "overpriced",
            "worth", "discount", "invoice", "payment", "dollars"
        ],
        "Usability & Digital Experience": [
            "app", "software", "website", "login", "interface", "bug",
            "crash", "update", "ui", "ux", "feature", "smooth", "glitch",
            "navigation", "easy", "difficult", "setup", "install"
        ]
    },
    "saas": {
        "App Stability & Uptime": [
            "crash", "crashes", "uptime", "downtime", "stability", "stable", "down", "outage", "glitch", "freeze",
            "lag", "slow", "bug", "server", "error", "connection", "latency", "reliable", "reliability"
        ],
        "UI & UX Navigation Ease": [
            "ui", "ux", "navigation", "interface", "design", "intuitive",
            "confusing", "cluttered", "clean", "workflow", "dashboard", "easy to use"
        ],
        "Billing & Subscription Transparency": [
            "subscription", "pricing", "tier", "plan", "renewal", "cancel",
            "invoice", "hidden fee", "billing", "charge", "charges", "refund", "credit", "fee", "fees"
        ],
        "Feature Completeness & Requests": [
            "feature", "request", "wish", "export", "integration", "tool",
            "automation", "customize", "settings", "missing", "capabilities"
        ],
        "API & Ecosystem Integrations": [
            "api", "webhook", "zapier", "slack", "salesforce", "connector",
            "endpoint", "auth", "token", "sync", "data pipeline"
        ]
    },
    "fintech": {
        "Account Access & Login Security": [
            "login", "2fa", "mfa", "password", "biometric", "face id", "locked out",
            "account access", "security", "unauthorized", "verification", "pin"
        ],
        "Transaction Speed & Settlement": [
            "transfer", "wire", "instant", "deposit", "withdrawal", "cleared",
            "pending", "delayed", "settlement", "ach", "transaction", "fast"
        ],
        "Fee Transparency & Rates": [
            "fee", "rate", "interest", "apr", "hidden charge", "commission",
            "expensive", "free", "transparent", "spread", "cost"
        ],
        "Card & Terminal Reliability": [
            "card", "debit", "credit", "terminal", "swipe", "chip", "declined",
            "contactless", "apple pay", "fraud alert", "atm"
        ],
        "Compliance & Dispute Resolution": [
            "dispute", "chargeback", "compliance", "fraud", "investigation",
            "freeze", "support", "resolved", "claims", "refund"
        ]
    }
}

# Default baseline mapping
ASPECT_LEXICONS = INDUSTRY_TAXONOMIES["ecommerce"]

def get_taxonomy(industry: str = "ecommerce") -> Dict[str, List[str]]:
    ind = industry.lower().strip()
    if "saas" in ind or "software" in ind:
        return INDUSTRY_TAXONOMIES["saas"]
    elif "fin" in ind or "bank" in ind or "money" in ind:
        return INDUSTRY_TAXONOMIES["fintech"]
    return INDUSTRY_TAXONOMIES["ecommerce"]

def analyze_aspect_sentiment(text: str, industry: str = "ecommerce") -> Dict[str, Any]:
    """
    Performs Aspect-Based Sentiment Analysis (ABSA) mapped to industry taxonomies.
    Evaluates text across domain dimensions with clause-level sentiment attribution.
    """
    taxonomy = get_taxonomy(industry)

    if not isinstance(text, str) or not text.strip():
        return {
            aspect: {"sentiment": "Not Mentioned", "score": 0.0, "mentioned": False}
            for aspect in taxonomy
        }

    DOMAIN_NEGATIVES = {
        "late", "delayed", "delay", "lost", "broken", "broke", "defective", "drain",
        "crashes", "crash", "down", "outage", "slow", "lag", "freeze", "error",
        "hidden fee", "overpriced", "declined", "unauthorized", "locked out"
    }
    DOMAIN_POSITIVES = {
        "fast", "superb", "quick", "sturdy", "smooth", "intuitive", "instant", "reliable", "solid"
    }

    # Split text into sentences / clauses
    sentences = re.split(r'[\.\n\?!;]+|(?:[\s,]+but\s+)|(?:\s+and\s+)', text)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 2]
    if not sentences:
        sentences = [text]

    aspect_scores = {aspect: [] for aspect in taxonomy}

    for sentence in sentences:
        s_lower = sentence.lower()
        score = analyzer.polarity_scores(sentence)['compound']
        
        # Domain lexicon reinforcement when VADER returns near-neutral
        if -0.10 <= score <= 0.10:
            if any(re.search(r'\b' + re.escape(dn) + r'\b', s_lower) for dn in DOMAIN_NEGATIVES):
                score = -0.40
            elif any(re.search(r'\b' + re.escape(dp) + r'\b', s_lower) for dp in DOMAIN_POSITIVES):
                score = 0.40

        for aspect, keywords in taxonomy.items():
            for kw in keywords:
                if re.search(r'\b' + re.escape(kw) + r'\b', s_lower):
                    aspect_scores[aspect].append(score)
                    break

    results = {}
    for aspect in taxonomy:
        scores = aspect_scores[aspect]
        if scores:
            avg_score = sum(scores) / len(scores)
            if avg_score >= 0.05:
                sentiment = "Positive"
            elif avg_score <= -0.05:
                sentiment = "Negative"
            else:
                sentiment = "Neutral"
            results[aspect] = {
                "sentiment": sentiment,
                "score": round(avg_score, 3),
                "mentioned": True
            }
        else:
            results[aspect] = {
                "sentiment": "Not Mentioned",
                "score": 0.0,
                "mentioned": False
            }

    return results

def summarize_aspects(df, absa_column="absa_results", industry: str = "ecommerce") -> List[Dict[str, Any]]:
    """
    Computes aggregated metrics across all records for the chosen industry taxonomy.
    """
    taxonomy = get_taxonomy(industry)
    summary = []
    total_records = len(df) if len(df) > 0 else 1

    for aspect in taxonomy:
        mentions = 0
        pos = 0
        neg = 0
        neu = 0
        scores = []

        if absa_column in df.columns:
            for row in df[absa_column]:
                if isinstance(row, dict) and aspect in row and row[aspect]["mentioned"]:
                    mentions += 1
                    sent = row[aspect]["sentiment"]
                    scores.append(row[aspect]["score"])
                    if sent == "Positive":
                        pos += 1
                    elif sent == "Negative":
                        neg += 1
                    else:
                        neu += 1

        pct_mentioned = round((mentions / total_records) * 100, 1)
        pct_pos = round((pos / mentions * 100), 1) if mentions > 0 else 0.0
        pct_neg = round((neg / mentions * 100), 1) if mentions > 0 else 0.0
        pct_neu = round((neu / mentions * 100), 1) if mentions > 0 else 0.0
        avg_score = round(sum(scores) / len(scores), 2) if scores else 0.0

        summary.append({
            "Aspect": aspect,
            "Mentions": mentions,
            "% of Reviews": pct_mentioned,
            "Positive %": pct_pos,
            "Negative %": pct_neg,
            "Neutral %": pct_neu,
            "Net Polarity": avg_score
        })

    return summary

class AspectSentimentAnalyzer:
    """
    Object-oriented wrapper for Aspect-Based Sentiment Analysis across domain taxonomies.
    """
    def __init__(self, default_industry: str = "ecommerce"):
        self.default_industry = default_industry

    def analyze(self, text: str, industry: str = None) -> Dict[str, Any]:
        return analyze_aspect_sentiment(text, industry=industry or self.default_industry)

    def summarize(self, df, absa_column: str = "absa_results", industry: str = None) -> List[Dict[str, Any]]:
        return summarize_aspects(df, absa_column=absa_column, industry=industry or self.default_industry)
