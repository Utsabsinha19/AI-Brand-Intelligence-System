import math
import re
import time
from typing import Dict
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from backend.api.schemas import SentimentScore
from backend.ml.diagnostics import get_ml_diagnostics


_ADVERSATIVE_SPLIT = re.compile(r'\b(but|however|although|yet|though|except)\b', re.IGNORECASE)

_DOMAIN_LEXICON: Dict[str, float] = {
    "double charged": -0.75,
    "chargeback": -0.85,
    "lawsuit": -0.95,
    "attorney": -0.70,
    "shattered": -0.80,
    "outage": -0.75,
    "unacceptable": -0.70,
    "canceled": -0.65,
    "canceling": -0.65,
    "scam": -0.90,
    "broken": -0.65,
    "delayed": -0.45,
    "seamless": 0.65,
    "phenomenal": 0.75,
    "resolved": 0.45,
    "lightning fast": 0.70,
}


def _softmax_probs(score: float) -> Dict[str, float]:
    """Calibrated 3-class softmax over Positive / Neutral / Negative logits."""
    logits = {
        "Positive": score * 3.2,
        "Neutral": 0.8 - abs(score) * 2.4,
        "Negative": -score * 3.2,
    }
    max_l = max(logits.values())
    exps = {k: math.exp(v - max_l) for k, v in logits.items()}
    total = sum(exps.values())
    return {k: round(v / total, 3) for k, v in exps.items()}


class HybridSentimentEngine:
    """
    Sub-50ms Calibrated Hybrid Sentiment Engine.
    - Tier 1: VADER rule-based polarity (< 2ms).
    - Tier 2: Adversative clause weighting (post-'but/however' emphasis) +
      Enterprise domain lexicon calibration + Softmax probability calibration.
    """

    def __init__(self):
        self.vader = SentimentIntensityAnalyzer()
        self.diagnostics = get_ml_diagnostics()

    def analyze(self, text: str) -> SentimentScore:
        t0 = time.perf_counter()
        if not text or not text.strip():
            return SentimentScore(
                label="Neutral",
                score=0.0,
                confidence=1.0,
                probabilities={"Positive": 0.0, "Neutral": 1.0, "Negative": 0.0},
            )

        # Clause-aware weighting: post-adversative clauses carry 1.8x weight
        parts = _ADVERSATIVE_SPLIT.split(text)
        if len(parts) >= 3:
            pre_clause = parts[0]
            post_clause = " ".join(parts[2:])
            s_pre = self.vader.polarity_scores(pre_clause)["compound"]
            s_post = self.vader.polarity_scores(post_clause)["compound"]
            compound = (s_pre * 0.35) + (s_post * 0.65)
        else:
            compound = self.vader.polarity_scores(text)["compound"]

        # Enterprise domain lexicon calibration
        lower_text = text.lower()
        domain_delta = 0.0
        for phrase, weight in _DOMAIN_LEXICON.items():
            if phrase in lower_text:
                domain_delta += weight * 0.35

        calibrated = max(-1.0, min(1.0, compound + domain_delta))

        if calibrated >= 0.05:
            label = "Positive"
        elif calibrated <= -0.05:
            label = "Negative"
        else:
            label = "Neutral"

        probs = _softmax_probs(calibrated)
        conf = round(max(probs.values()), 3)

        latency_ms = (time.perf_counter() - t0) * 1000.0
        self.diagnostics.record_inference(
            model_name="hybrid_sentiment_v2",
            label=label,
            confidence=conf,
            latency_ms=latency_ms,
        )

        return SentimentScore(
            label=label,
            score=round(calibrated, 3),
            confidence=conf,
            probabilities=probs,
        )
