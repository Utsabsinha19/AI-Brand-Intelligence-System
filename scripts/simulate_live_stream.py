import httpx
import asyncio
import random
import time
from typing import Optional

SAMPLE_FEEDBACK = [
    {"text": "Extremely fast shipping! Product arrived in pristine condition.", "source": "shopify"},
    {"text": "The app keeps crashing whenever I try to checkout. Fix this immediately!", "source": "app_store"},
    {"text": "Customer service was rude and refused to issue a refund for my late order.", "source": "zendesk"},
    {"text": "Decent quality for the price, but packaging could be improved.", "source": "amazon"},
    {"text": "Samsung battery drains in 2 hours flat. Absolutely unusable hardware.", "source": "google_play"},
    {"text": "Apple camera quality is unmatched. Super crisp photos and low light performance!", "source": "twitter"},
    {"text": "Canceling my subscription immediately and switching to competitor. Terrible bugs!", "source": "zendesk"},
    {"text": "Contact me at user-support@vipcorp.com or call +1-555-019-2834 about my missing order.", "source": "zendesk"},
    {"text": "Would be amazing if you added dark mode in the upcoming release!", "source": "reddit"},
    {"text": "Double charged on my credit card 4111-2222-3333-4444. Dispute opened.", "source": "shopify"}
]

async def simulate_stream(base_url: str = "http://localhost:8000", total_events: Optional[int] = None, events_per_second: float = 2.0):
    """
    Simulates high-velocity continuous feedback stream against the BrandSynapse Ingestion Gateway.
    """
    print(f"[SIMULATOR] Connecting to Ingestion Gateway at {base_url} ({events_per_second} events/sec)...")
    count = 0
    
    async with httpx.AsyncClient() as client:
        while total_events is None or count < total_events:
            item = random.choice(SAMPLE_FEEDBACK)
            source = item["source"]
            payload = {
                "tenant_id": "tenant_demo",
                "source": source,
                "raw_text": item["text"],
                "author_id": f"sim_user_{random.randint(100, 999)}",
                "metadata": {"simulation": True, "channel": source}
            }
            
            try:
                endpoint = f"{base_url}/api/v1/ingest/webhook/{source}"
                res = await client.post(endpoint, json=payload, timeout=3.0)
                if res.status_code == 202:
                    data = res.json()
                    print(f"[{count+1}] [OK 202] Source: {source:10} | Event ID: {data.get('event_id')} | {item['text'][:55]}...")
                else:
                    print(f"[{count+1}] [HTTP {res.status_code}] {res.text}")
            except Exception as e:
                print(f"[SIMULATOR ERROR] Could not reach gateway at {base_url}: {e}")
                
            count += 1
            await asyncio.sleep(1.0 / events_per_second)

if __name__ == "__main__":
    import sys
    events = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    asyncio.run(simulate_stream(total_events=events, events_per_second=3.0))
