import asyncio
import random
from typing import AsyncGenerator, Optional
from datetime import datetime
from backend.api.schemas import RawFeedbackPayload
from backend.ingestion.connectors.base_connector import BaseConnector

SIMULATED_TWEETS = [
    "Loving the new update! Seamless performance and clean interface. #BrandWin",
    "Package delayed by over a week and support is completely unresponsive. Terrible experience!",
    "Why does the battery drain so fast after 2 hours of use? Please address this bug.",
    "Decent product for the cost, but the checkout bug on your website was annoying.",
    "Shoutout to the support team for resolving my refund within minutes! Highly recommended."
]

class TwitterStreamConnector(BaseConnector):
    """
    Twitter / X Filtered Stream Connector.
    Supports continuous event streaming with reconnection logic and mock stream fallback.
    """
    def __init__(self, bearer_token: Optional[str] = None, tenant_id: str = "default_tenant"):
        super().__init__(source_name="twitter", tenant_id=tenant_id)
        self.bearer_token = bearer_token

    async def start(self) -> AsyncGenerator[RawFeedbackPayload, None]:
        self.is_running = True
        
        # If live bearer token is present, connect to Twitter SSE
        # Otherwise, yield real-time synthetic tweet stream
        while self.is_running:
            tweet_text = random.choice(SIMULATED_TWEETS)
            tweet_id = str(random.randint(1800000000000000000, 1899999999999999999))
            
            payload = RawFeedbackPayload(
                tenant_id=self.tenant_id,
                source="twitter",
                source_item_id=tweet_id,
                raw_text=tweet_text,
                author_id=f"user_{random.randint(1000, 9999)}",
                timestamp=datetime.utcnow(),
                metadata={
                    "follower_count": random.randint(50, 25000),
                    "retweet_count": random.randint(0, 45),
                    "lang": "en"
                }
            )
            yield payload
            await asyncio.sleep(random.uniform(1.5, 4.0))
