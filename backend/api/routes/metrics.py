from fastapi import APIRouter, Query
from typing import Dict, Any, List
from backend.storage.redis_client import get_metrics_cache
from backend.storage.clickhouse_client import get_clickhouse_storage
from backend.ml.diagnostics import get_ml_diagnostics

router = APIRouter(prefix="/api/v1/metrics", tags=["Real-Time Metrics"])

@router.get("/live")
async def get_live_metrics(tenant_id: str = Query(default="default_tenant")) -> Dict[str, Any]:
    """
    Returns rolling real-time metric snapshot (volume, negative %, complaint %, critical alerts).
    """
    cache = get_metrics_cache()
    return await cache.get_current_metrics(tenant_id=tenant_id)

@router.get("/recent-feed")
async def get_recent_feed(limit: int = Query(default=30, ge=1, le=100)) -> List[Dict[str, Any]]:
    """
    Returns recent activity ring buffer feed items.
    """
    cache = get_metrics_cache()
    return await cache.get_recent_events(limit=limit)

@router.get("/health")
async def get_health_status() -> Dict[str, Any]:
    """
    Service liveness and streaming worker probe.
    """
    return {
        "status": "healthy",
        "service": "BrandSynapse Real-Time Streaming Gateway",
        "version": "2.0.0"
    }

@router.get("/ml-diagnostics")
async def get_ml_model_diagnostics() -> Dict[str, Any]:
    """
    Returns live ML inference latency percentiles (P50/P95/P99),
    confidence calibration, and class-distribution drift status.
    """
    return get_ml_diagnostics().get_summary()
