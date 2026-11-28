import time
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger("telemetry.exporter")

try:
    from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
    PROMETHEUS_AVAILABLE = True
except ImportError:
    PROMETHEUS_AVAILABLE = False
    CONTENT_TYPE_LATEST = "text/plain; version=0.0.4; charset=utf-8"

# In-memory metrics buffer for local introspection and fallback
_in_memory_metrics = {
    "ingest_events_total": 0,
    "nlp_latencies_seconds": [],
    "queue_lag_messages": {"stream:raw.feedback.events": 0, "stream:ingest.dlq": 0},
    "active_websocket_connections": 0,
    "dlq_events_total": 0,
    "last_updated": time.time()
}

if PROMETHEUS_AVAILABLE:
    INGEST_EVENTS_TOTAL = Counter(
        'brandsynapse_ingest_events_total',
        'Total raw events ingested at gateway',
        ['tenant_id', 'source']
    )

    NLP_PROCESSING_LATENCY = Histogram(
        'brandsynapse_nlp_latency_seconds',
        'End-to-end NLP processing execution latency in seconds',
        ['model_tier', 'sentiment_label'],
        buckets=[0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5]
    )

    QUEUE_LAG_GAUGE = Gauge(
        'brandsynapse_queue_lag_messages',
        'Unprocessed message backlog count in Redis Stream / Kafka',
        ['stream_name']
    )

    ACTIVE_WEBSOCKET_CONNECTIONS = Gauge(
        'brandsynapse_active_websocket_connections',
        'Current active live WebSocket clients connected to broadcasting hub',
        ['tenant_id']
    )

    DLQ_EVENTS_TOTAL = Counter(
        'brandsynapse_dlq_events_total',
        'Total rejected events routed to Dead Letter Queue',
        ['tenant_id', 'reason']
    )
else:
    INGEST_EVENTS_TOTAL = None
    NLP_PROCESSING_LATENCY = None
    QUEUE_LAG_GAUGE = None
    ACTIVE_WEBSOCKET_CONNECTIONS = None
    DLQ_EVENTS_TOTAL = None

def record_ingest_event(tenant_id: str, source: str):
    """Increments the ingestion counter for a given tenant and source channel."""
    _in_memory_metrics["ingest_events_total"] += 1
    _in_memory_metrics["last_updated"] = time.time()
    if PROMETHEUS_AVAILABLE and INGEST_EVENTS_TOTAL:
        try:
            INGEST_EVENTS_TOTAL.labels(tenant_id=tenant_id, source=source).inc()
        except Exception as e:
            logger.debug(f"Prometheus metric error: {e}")

def record_nlp_latency(latency_seconds: float, sentiment_label: str = "Neutral", model_tier: str = "hybrid_vader"):
    """Records NLP processing latency in seconds."""
    _in_memory_metrics["nlp_latencies_seconds"].append(latency_seconds)
    if len(_in_memory_metrics["nlp_latencies_seconds"]) > 200:
        _in_memory_metrics["nlp_latencies_seconds"].pop(0)
    _in_memory_metrics["last_updated"] = time.time()

    if PROMETHEUS_AVAILABLE and NLP_PROCESSING_LATENCY:
        try:
            NLP_PROCESSING_LATENCY.labels(model_tier=model_tier, sentiment_label=sentiment_label).observe(latency_seconds)
        except Exception as e:
            logger.debug(f"Prometheus metric error: {e}")

def set_queue_lag(stream_name: str, lag_count: int):
    """Sets current queue lag / backlog count for a stream."""
    _in_memory_metrics["queue_lag_messages"][stream_name] = max(0, lag_count)
    _in_memory_metrics["last_updated"] = time.time()

    if PROMETHEUS_AVAILABLE and QUEUE_LAG_GAUGE:
        try:
            QUEUE_LAG_GAUGE.labels(stream_name=stream_name).set(max(0, lag_count))
        except Exception as e:
            logger.debug(f"Prometheus metric error: {e}")

def increment_ws_connections(tenant_id: str = "default_tenant"):
    """Increments active WebSocket connection count."""
    _in_memory_metrics["active_websocket_connections"] += 1
    _in_memory_metrics["last_updated"] = time.time()

    if PROMETHEUS_AVAILABLE and ACTIVE_WEBSOCKET_CONNECTIONS:
        try:
            ACTIVE_WEBSOCKET_CONNECTIONS.labels(tenant_id=tenant_id).inc()
        except Exception as e:
            logger.debug(f"Prometheus metric error: {e}")

def decrement_ws_connections(tenant_id: str = "default_tenant"):
    """Decrements active WebSocket connection count."""
    _in_memory_metrics["active_websocket_connections"] = max(0, _in_memory_metrics["active_websocket_connections"] - 1)
    _in_memory_metrics["last_updated"] = time.time()

    if PROMETHEUS_AVAILABLE and ACTIVE_WEBSOCKET_CONNECTIONS:
        try:
            ACTIVE_WEBSOCKET_CONNECTIONS.labels(tenant_id=tenant_id).dec()
        except Exception as e:
            logger.debug(f"Prometheus metric error: {e}")

def record_dlq_event(reason_or_tenant: Optional[str] = None, reason: Optional[str] = None, tenant_id: str = "default_tenant"):
    """Increments Dead Letter Queue event counter with support for flexible positional and keyword arguments."""
    _in_memory_metrics["dlq_events_total"] += 1
    _in_memory_metrics["last_updated"] = time.time()

    if reason is not None and reason_or_tenant is not None:
        actual_tenant = reason_or_tenant
        actual_reason = reason
    elif reason is not None:
        actual_tenant = tenant_id
        actual_reason = reason
    else:
        actual_tenant = tenant_id
        actual_reason = reason_or_tenant or "unknown"

    if PROMETHEUS_AVAILABLE and DLQ_EVENTS_TOTAL:
        try:
            DLQ_EVENTS_TOTAL.labels(tenant_id=actual_tenant, reason=actual_reason).inc()
        except Exception as e:
            logger.debug(f"Prometheus metric error: {e}")

def get_prometheus_metrics() -> bytes:
    """
    Serializes all Prometheus metrics into the official Prometheus text format.
    Falls back to a standard formatted text representation if client is unavailable.
    """
    if PROMETHEUS_AVAILABLE:
        return generate_latest()
    
    # Fallback text exposition
    lines = [
        "# HELP brandsynapse_ingest_events_total Total raw events ingested at gateway",
        "# TYPE brandsynapse_ingest_events_total counter",
        f'brandsynapse_ingest_events_total{{tenant_id="default",source="all"}} {_in_memory_metrics["ingest_events_total"]}',
        "# HELP brandsynapse_active_websocket_connections Current active live WebSocket clients",
        "# TYPE brandsynapse_active_websocket_connections gauge",
        f'brandsynapse_active_websocket_connections{{tenant_id="default"}} {_in_memory_metrics["active_websocket_connections"]}',
        "# HELP brandsynapse_dlq_events_total Total rejected events routed to Dead Letter Queue",
        "# TYPE brandsynapse_dlq_events_total counter",
        f'brandsynapse_dlq_events_total{{tenant_id="default",reason="all"}} {_in_memory_metrics["dlq_events_total"]}',
        "# HELP brandsynapse_queue_lag_messages Unprocessed message backlog count in Redis Stream / Kafka",
        "# TYPE brandsynapse_queue_lag_messages gauge",
    ]
    for stream, lag in _in_memory_metrics["queue_lag_messages"].items():
        lines.append(f'brandsynapse_queue_lag_messages{{stream_name="{stream}"}} {lag}')
    
    return "\n".join(lines).encode("utf-8")

def get_metrics_text() -> str:
    """Returns Prometheus exposition formatted metrics as a UTF-8 string."""
    raw = get_prometheus_metrics()
    return raw.decode("utf-8") if isinstance(raw, bytes) else str(raw)

def get_metrics_summary() -> Dict[str, Any]:
    """
    Returns a structured dictionary of live telemetry metrics for UI dashboards.
    """
    latencies = _in_memory_metrics["nlp_latencies_seconds"]
    p95_latency = (
        round(sorted(latencies)[int(len(latencies) * 0.95)] * 1000.0, 2)
        if latencies else 3.5
    )
    avg_latency = (
        round(sum(latencies) / len(latencies) * 1000.0, 2)
        if latencies else 2.8
    )

    return {
        "ingest_events_total": _in_memory_metrics["ingest_events_total"],
        "p95_latency_ms": p95_latency,
        "avg_latency_ms": avg_latency,
        "active_ws_connections": _in_memory_metrics["active_websocket_connections"],
        "queue_lag_messages": _in_memory_metrics["queue_lag_messages"],
        "dlq_events_total": _in_memory_metrics["dlq_events_total"],
        "last_updated": _in_memory_metrics["last_updated"]
    }
