from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

analyzer = SentimentIntensityAnalyzer()

def analyze_sentiment(text):
    """
    Returns standard categorical sentiment: 'Positive', 'Negative', or 'Neutral'.
    Maintains full backward compatibility with the baseline pipeline.
    """
    if not isinstance(text, str):
        return "Neutral"

    score = analyzer.polarity_scores(text)
    compound = score['compound']

    if compound >= 0.05:
        return "Positive"
    elif compound <= -0.05:
        return "Negative"
    else:
        return "Neutral"

def get_sentiment_details(text):
    """
    Returns granular sentiment intensity and breakdown metrics.
    """
    if not isinstance(text, str):
        return {
            "sentiment": "Neutral",
            "compound": 0.0,
            "pos": 0.0,
            "neu": 1.0,
            "neg": 0.0
        }

    score = analyzer.polarity_scores(text)
    compound = score['compound']
    sentiment = "Positive" if compound >= 0.05 else ("Negative" if compound <= -0.05 else "Neutral")

    return {
        "sentiment": sentiment,
        "compound": round(compound, 3),
        "pos": round(score['pos'], 3),
        "neu": round(score['neu'], 3),
        "neg": round(score['neg'], 3)
    }