import sys
import os
import argparse
import asyncio
import logging
import json
from typing import Dict, Any, List

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.stream.dlq import get_dead_letter_queue
from backend.stream.broker import get_stream_broker
from backend.api.schemas import RawFeedbackPayload
from backend.storage.clickhouse_client import get_clickhouse_storage

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("dlq_replay")

async def replay_dead_letter_queue(
    stream: str = "stream:ingest.dlq",
    limit: int = 100,
    dry_run: bool = False,
    purge_after: bool = True
) -> Dict[str, Any]:
    """
    Automated Incident Remediation Utility: Replays quarantined DLQ events
    back into the primary event stream or storage once upstream services recover.
    """
    dlq = get_dead_letter_queue()
    broker = get_stream_broker()
    
    raw_items = await dlq.peek_dlq(limit=limit)
    logger.info(f"Inspecting DLQ stream '{stream}': Found {len(raw_items)} quarantined messages.")
    
    if dry_run:
        logger.info(f"[DRY-RUN] Previewing first {min(len(raw_items), 5)} DLQ records:")
        for idx, item in enumerate(raw_items[:5]):
            logger.info(f"  {idx+1}. DLQ ID: {item.get('dlq_id')} | Reason: {item.get('error_reason')} | Tenant: {item.get('tenant_id')}")
        return {
            "stream": stream,
            "status": "dry_run",
            "total_found": len(raw_items),
            "replayed": 0,
            "dry_run": True
        }

    replayed = 0
    failed = 0

    for item in raw_items:
        try:
            raw_payload = item.get("raw_payload", "")
            tenant_id = item.get("tenant_id", "default_tenant")
            source = item.get("source", "dlq_replayed")

            # Construct normalized RawFeedbackPayload
            if isinstance(raw_payload, dict):
                text = raw_payload.get("raw_text", str(raw_payload))
            else:
                text = str(raw_payload)

            payload = RawFeedbackPayload(
                tenant_id=tenant_id,
                source=source,
                raw_text=text,
                metadata={"dlq_replayed": True, "original_reason": item.get("error_reason")}
            )

            await broker.publish_raw_event(payload)
            replayed += 1
        except Exception as e:
            logger.error(f"Failed to replay DLQ item {item.get('dlq_id')}: {e}")
            failed += 1

    if purge_after and replayed > 0:
        dlq.clear_dlq()
        logger.info(f"DLQ buffer purged after successful replay of {replayed} events.")

    logger.info(f"DLQ Replay Complete: {replayed} replayed successfully, {failed} failures.")
    return {
        "stream": stream,
        "status": "completed",
        "total_found": len(raw_items),
        "replayed": replayed,
        "failed": failed,
        "dry_run": False
    }

def main():
    parser = argparse.ArgumentParser(description="BrandSynapse SRE Dead Letter Queue (DLQ) Replay Runbook Utility")
    parser.add_argument("--stream", type=str, default="stream:ingest.dlq", help="DLQ Stream key")
    parser.add_argument("--limit", type=int, default=100, help="Maximum events to replay")
    parser.add_argument("--dry-run", action="store_true", help="Preview items without re-ingesting")
    parser.add_argument("--no-purge", action="store_true", help="Keep events in DLQ after replay")

    args = parser.parse_args()

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    res = loop.run_until_complete(replay_dead_letter_queue(
        stream=args.stream,
        limit=args.limit,
        dry_run=args.dry_run,
        purge_after=not args.no_purge
    ))
    print(json.dumps(res, indent=2))

if __name__ == "__main__":
    main()
