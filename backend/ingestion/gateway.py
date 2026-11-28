from fastapi import APIRouter, HTTPException, Header, Request, Response, status
from typing import Optional, Dict, Any, List
from backend.api.schemas import RawFeedbackPayload
from backend.ingestion.connectors.webhook_handler import verify_hmac_signature, normalize_webhook_payload
from backend.ingestion.rate_limiter import get_rate_limiter
from backend.stream.broker import get_stream_broker
from backend.stream.dlq import get_dlq
from backend.metrics.exporter import record_ingest_event, record_dlq_event
from config.settings import settings
import logging

router = APIRouter(prefix="/api/v1/ingest", tags=["Real-Time Ingestion"])
logger = logging.getLogger("ingestion_gateway")

@router.post("/webhook/{source_id}", status_code=status.HTTP_202_ACCEPTED)
async def handle_incoming_webhook(
    source_id: str,
    request: Request,
    response: Response,
    x_tenant_id: Optional[str] = Header("default_tenant", alias="X-BrandSynapse-Tenant-ID"),
    x_signature: Optional[str] = Header(None, alias="X-BrandSynapse-Signature")
):
    """
    High-throughput non-blocking Webhook Ingestion Receiver with multi-tenancy,
    HMAC validation, rate limiting, and Dead Letter Queue (DLQ) circuit breaking.
    """
    dlq = get_dlq()
    rate_limiter = get_rate_limiter()
    tenant_id = x_tenant_id or "default_tenant"

    # 1. Rate Limiter Check
    allowed, remaining, retry_after = rate_limiter.check_rate_limit(tenant_id, tier="enterprise")
    if not allowed:
        record_dlq_event(tenant_id, "RATE_LIMIT_EXCEEDED")
        await dlq.route_to_dlq(
            raw_data={"source": source_id, "endpoint": request.url.path},
            error_reason=f"Rate limit exceeded. Retry after {retry_after}s",
            tenant_id=tenant_id,
            source=source_id
        )
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit quota exceeded for tenant '{tenant_id}'.",
            headers={"Retry-After": str(retry_after)}
        )

    try:
        body_bytes = await request.body()

        # 2. HMAC Verification
        if not verify_hmac_signature(body_bytes, x_signature, settings.SECRET_KEY):
            record_dlq_event(tenant_id, "INVALID_HMAC")
            await dlq.route_to_dlq(body_bytes, "Invalid HMAC signature", tenant_id, source_id)
            raise HTTPException(status_code=401, detail="Invalid HMAC webhook signature")

        raw_json = await request.json() if body_bytes else {}

        # 3. Payload Normalization
        payload = normalize_webhook_payload(source_id, raw_json, tenant_id=tenant_id)

        # 4. Enqueue to Stream Broker
        broker = get_stream_broker()
        await broker.publish_raw_event(payload)
        record_ingest_event(tenant_id, source_id)

        return {
            "status": "queued",
            "event_id": payload.event_id,
            "tenant_id": payload.tenant_id,
            "source": payload.source,
            "timestamp": payload.timestamp.isoformat()
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ingestion failure from {source_id}: {str(e)}")
        record_dlq_event(tenant_id, "INGESTION_EXCEPTION")
        await dlq.route_to_dlq(str(e), f"Ingestion exception: {str(e)}", tenant_id, source_id)
        raise HTTPException(status_code=400, detail=f"Ingestion rejected and routed to DLQ: {str(e)}")

@router.post("/event", status_code=status.HTTP_202_ACCEPTED)
async def ingest_direct_event(
    payload: RawFeedbackPayload,
    x_tenant_id: Optional[str] = Header(None, alias="X-BrandSynapse-Tenant-ID")
):
    """
    Direct REST endpoint for ingesting structured RawFeedbackPayload instances.
    """
    if x_tenant_id:
        payload.tenant_id = x_tenant_id
    try:
        broker = get_stream_broker()
        await broker.publish_raw_event(payload)
        record_ingest_event(payload.tenant_id, payload.source)
        return {
            "status": "queued",
            "event_id": payload.event_id,
            "tenant_id": payload.tenant_id,
            "timestamp": payload.timestamp.isoformat()
        }
    except Exception as e:
        record_dlq_event(payload.tenant_id, "DIRECT_INGEST_FAILURE")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/dlq", response_model=List[Dict[str, Any]])
async def get_dead_letter_events(limit: int = 50):
    """
    Retrieves events currently captured in the Dead Letter Queue.
    """
    dlq = get_dlq()
    return dlq.get_dlq_events(limit=limit)
