import asyncio
import os
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config.settings import settings
from config.logging_config import logger
from backend.api.routes.ingestion import router as ingestion_router
from backend.api.routes.metrics import router as metrics_router
from backend.api.routes.ws_live import router as ws_router
from backend.api.routes.privacy import router as privacy_router
from backend.api.routes.v6_innovation import router as v6_router
from backend.api.routes.v7_agents import router as v7_router
from backend.api.routes.v9_frontier import router as v9_router
from backend.api.routes.v10_frontier import router as v10_router
from backend.api.routes.saas import router as saas_router
from backend.stream.consumer_worker import StreamConsumerWorker

worker_instance: StreamConsumerWorker = None
worker_task: asyncio.Task = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global worker_instance, worker_task
    is_serverless = bool(os.getenv("VERCEL"))
    if not is_serverless:
        logger.info("Initializing BrandSynapse Real-Time API & Background Consumer...")
        # Start consumer worker in background
        worker_instance = StreamConsumerWorker(worker_id="api_internal_worker")
        worker_task = asyncio.create_task(worker_instance.start())

    yield

    if not is_serverless:
        # Graceful shutdown
        logger.info("Shutting down BrandSynapse Background Consumer...")
        if worker_instance:
            worker_instance.stop()
        if worker_task:
            worker_task.cancel()
            try:
                await worker_task
            except asyncio.CancelledError:
                pass

from fastapi.responses import Response
from backend.metrics.exporter import get_prometheus_metrics, CONTENT_TYPE_LATEST

app = FastAPI(
    title="BrandSynapse Autonomous Ecosystem Matrix, Neuromorphic Intelligence & Planetary Dynamics API",
    description="v10.0 Flagship Architecture: Neuromorphic SNN Inference (<1ms), Autonomous Self-Evolving Core, Zero-Knowledge Data Mesh (zk-SNARKs), Planetary Macroeconomic Correlation & 100k Synthetic Consumer Swarms",
    version="10.0.0-FLAGSHIP",
    lifespan=lifespan
)

# Enable CORS for local dashboards and external integrations
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register Sub-Routers
app.include_router(ingestion_router)
app.include_router(metrics_router)
app.include_router(ws_router)
app.include_router(privacy_router)
app.include_router(v6_router, prefix="/api/v1")
app.include_router(v7_router, prefix="/api/v1")
app.include_router(v9_router, prefix="/api/v1")
app.include_router(v10_router, prefix="/api/v1")
app.include_router(saas_router, prefix="/api/v1")

@app.get("/")
async def root():
    return {
        "service": "BrandSynapse Flagship Frontier Platform",
        "status": "online",
        "version": "10.0.0-FLAGSHIP",
        "docs_url": "/docs",
        "metrics_url": "/metrics"
    }

@app.get("/healthz", summary="Kubernetes Liveness & Readiness Probe")
async def healthz():
    return {"status": "healthy", "timestamp": time.time(), "version": "10.0.0-FLAGSHIP"}


@app.get("/metrics", summary="Prometheus SRE Telemetry Exporter")
async def prometheus_metrics():
    """
    Exposes ingestion rate, NLP processing latency histograms, queue lag gauges,
    and active WebSocket connections in standard Prometheus exposition format.
    """
    return Response(content=get_prometheus_metrics(), media_type=CONTENT_TYPE_LATEST)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.api.main:app", host=settings.API_HOST, port=settings.API_PORT, reload=settings.DEBUG)
