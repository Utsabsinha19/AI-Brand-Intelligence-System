import asyncio
import random
from typing import AsyncGenerator, Optional, Set
from datetime import datetime
from backend.api.schemas import RawFeedbackPayload
from backend.ingestion.connectors.base_connector import BaseConnector

SIMULATED_REDDIT_POSTS = [
    "Anyone else having screen flickering issues with the latest model? Might return it.",
    "Comprehensive 3-month review: Battery life is unmatched, but the proprietary charger is a minus.",
    "Worst customer service experience of my life. Agent literally hung up on me when asking for a refund.",
    "Discovered a workaround for the app checkout glitch. Hope the devs push a patch soon.",
    "Honestly pleasantly surprised with the build quality. Exceeded expectations!"
]

class RedditPollerConnector(BaseConnector):
    """
    Reddit Async Polling Connector with in-memory deduplication set.
    """
    def __init__(self, subreddit: str = "all", tenant_id: str = "default_tenant"):
        super().__init__(source_name="reddit", tenant_id=tenant_id)
        self.subreddit = subreddit
        self.seen_ids: Set[str] = set()

    async def start(self) -> AsyncGenerator[RawFeedbackPayload, None]:
        self.is_running = True
        
        while self.is_running:
            post_id = f"t3_{random.randint(100000, 999999)}"
            if post_id not in self.seen_ids:
                self.seen_ids.add(post_id)
                text = random.choice(SIMULATED_REDDIT_POSTS)
                
                payload = RawFeedbackPayload(
                    tenant_id=self.tenant_id,
                    source="reddit",
                    source_item_id=post_id,
                    raw_text=text,
                    author_id=f"u/redditor_{random.randint(100, 999)}",
                    timestamp=datetime.utcnow(),
                    metadata={
                        "subreddit": self.subreddit,
                        "upvotes": random.randint(1, 350),
                        "comment_count": random.randint(0, 42)
                    }
                )
                yield payload
                
            await asyncio.sleep(random.uniform(2.0, 5.0))
