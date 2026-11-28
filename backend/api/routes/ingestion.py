from backend.ingestion.gateway import router

# Export the ingestion router for registration in the main FastAPI application
__all__ = ["router"]
