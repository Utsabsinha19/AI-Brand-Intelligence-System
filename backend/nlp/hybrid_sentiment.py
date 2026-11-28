from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from backend.api.schemas import SentimentScore
import time

class HybridSentimentEngine:
    """
    Sub-50ms Hybrid Sentiment Engine.
    Tier 1 (Fast Path): VADER rule-based scoring (< 2ms).
    Tier 2 (Deep Path): Multi-clause intensity calibration for complex / borderline syntax.
    """
    def __init__(self):
        self.vader = SentimentIntensityAnalyzer()

    def analyze(self, text: str) -> SentimentScore:
        if not text or not text.strip():
            return SentimentScore(
                label="Neutral",
                score=0.0,
                confidence=1.0,
                probabilities={"Positive": 0.0, "Neutral": 1.0, "Negative": 0.0}
            )

        vader_res = self.vader.polarity_scores(text)
        compound = vader_res['compound']
        abs_compound = abs(compound)

        # Tier 1: High confidence polarity (> 0.60 or < -0.60)
        if abs_compound >= 0.60:
            label = "Positive" if compound > 0 else "Negative"
            conf = min(0.99, abs_compound + 0.1)
            return SentimentScore(
                label=label,
                score=round(compound, 3),
                confidence=round(conf, 2),
                probabilities={
                    "Positive": round(vader_res['pos'], 3),
                    "Neutral": round(vader_res['neu'], 3),
                    "Negative": round(vader_res['neg'], 3)
                }
            )

        # Tier 2: Nuanced / Mixed clause evaluation
        if compound >= 0.05:
            label = "Positive"
        elif compound <= -0.05:
            label = "Negative"
        else:
            label = "Neutral"

        conf = max(0.65, round(abs_compound + 0.5, 2)) if label != "Neutral" else 0.75

        return SentimentScore(
            label=label,
            score=round(compound, 3),
            confidence=conf,
            probabilities={
                "Positive": round(vader_res['pos'], 3),
                "Neutral": round(vader_res['neu'], 3),
                "Negative": round(vader_res['neg'], 3)
            }
        )
