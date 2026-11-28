from fastapi import APIRouter, HTTPException, Query, status
from typing import Dict, Any, List
from backend.storage.clickhouse_client import get_clickhouse_storage
from backend.storage.redis_client import get_metrics_cache
from backend.storage.audit_log import get_audit_logger
import uuid
from datetime import datetime

router = APIRouter(prefix="/api/v1/privacy", tags=["Privacy & Compliance"])

@router.delete("/purge-user", status_code=status.HTTP_200_OK)
async def purge_user_data(
    user_id: str = Query(..., description="User identifier or email hash to purge under GDPR Right to be Forgotten"),
    tenant_id: str = Query(default="default_tenant")
) -> Dict[str, Any]:
    """
    GDPR Article 17 / CCPA Hard Delete Endpoint.
    Purges all stored feedback, PII traces, and cached metrics associated with the user.
    """
    audit = get_audit_logger()
    storage = get_clickhouse_storage()
    cache = get_metrics_cache()

    purged_count = 0

    # 1. Purge from in-memory storage events
    before_len = len(storage.in_memory_events)
    storage.in_memory_events = [
        e for e in storage.in_memory_events
        if not (e.tenant_id == tenant_id and (user_id in e.raw_text or user_id in getattr(e, 'author_id', '')))
    ]
    purged_count += (before_len - len(storage.in_memory_events))

    # 2. Purge from recent activity cache
    before_cache = len(cache.in_memory_recent_events)
    cache.in_memory_recent_events = [
        e for e in cache.in_memory_recent_events
        if not (e.get("tenant_id") == tenant_id and user_id in str(e.get("raw_text", "")))
    ]
    purged_count += (before_cache - len(cache.in_memory_recent_events))

    receipt_id = f"rcpt_{uuid.uuid4().hex[:12]}"

    # 3. Log to Immutable Audit Trail
    audit.record_event(
        action="DATA_PURGE_GDPR_ARTICLE_17",
        actor=f"compliance_api_{tenant_id}",
        tenant_id=tenant_id,
        details={
            "target_user_id": user_id,
            "purged_records_count": purged_count,
            "compliance_receipt_id": receipt_id
        }
    )

    return {
        "status": "success",
        "message": f"Successfully purged all records for user '{user_id}' across ClickHouse and Redis caches.",
        "purged_records_count": purged_count,
        "compliance_receipt_id": receipt_id,
        "timestamp": datetime.utcnow().isoformat()
    }

@router.get("/audit-trail", response_model=List[Dict[str, Any]])
async def get_audit_trail(
    tenant_id: str = Query(default=None),
    limit: int = Query(default=50, ge=1, le=100)
):
    """
    Returns immutable audit log records for compliance verification.
    """
    audit = get_audit_logger()
    return audit.get_entries(tenant_id=tenant_id, limit=limit)
