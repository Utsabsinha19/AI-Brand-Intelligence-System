import time
from datetime import datetime
from backend.api.schemas import RawFeedbackPayload, EnrichedFeedbackPayload
from backend.nlp.pii_masking import mask_pii
from backend.nlp.preprocessing import clean_text
from backend.nlp.hybrid_sentiment import HybridSentimentEngine
from backend.nlp.aspect_complaint import StreamingAspectComplaintEngine
from backend.nlp.streaming_topics import StreamingTopicEngine

class StreamingNLPPipeline:
    """
    Master Real-Time Streaming NLP Pipeline.
    Processes raw feedback events into enriched intelligence with P95 latency < 100ms.
    """
    def __init__(self):
        self.sentiment_engine = HybridSentimentEngine()
        self.complaint_engine = StreamingAspectComplaintEngine()
        self.topic_engine = StreamingTopicEngine()

    async def process(self, raw_event: RawFeedbackPayload, start_ts: float = None) -> EnrichedFeedbackPayload:
        if start_ts is None:
            start_ts = time.time()

        # 1. Automated PII Sanitization
        sanitized_text, pii_audit = mask_pii(raw_event.raw_text)

        # 2. Fast Text Cleaning & Normalization
        cleaned_text = clean_text(sanitized_text)

        # 3. Hybrid Sentiment Analysis (Fast Path + Deep Path)
        sentiment_score = self.sentiment_engine.analyze(sanitized_text)

        # 4. Multi-Label Complaint & Aspect Extraction
        complaint_analysis, aspects = self.complaint_engine.evaluate(sanitized_text, sentiment_score.label)

        # 5. Online Topic Assignment
        topic_id, topic_label = self.topic_engine.assign_topic(cleaned_text)

        # 6. Extract Salient Keywords
        words = [w for w in cleaned_text.split() if len(w) > 3]
        keywords = list(dict.fromkeys(words))[:6]

        latency_ms = round((time.time() - start_ts) * 1000.0, 2)

        return EnrichedFeedbackPayload(
            event_id=raw_event.event_id,
            tenant_id=raw_event.tenant_id,
            source=raw_event.source,
            raw_text=sanitized_text,
            cleaned_text=cleaned_text,
            language="en",
            timestamp=raw_event.timestamp,
            processed_at=datetime.utcnow(),
            processing_latency_ms=latency_ms,
            sentiment=sentiment_score,
            complaint=complaint_analysis,
            aspects=aspects,
            keywords=keywords,
            topic_id=topic_id,
            topic_label=topic_label,
            pii_redacted_count=pii_audit.get("total", 0)
        )
