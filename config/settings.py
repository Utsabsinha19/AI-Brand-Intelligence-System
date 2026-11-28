from pydantic_settings import BaseSettings
from pydantic import Field, field_validator
from typing import Optional, Any

class Settings(BaseSettings):
    """
    BrandSynapse Real-Time Streaming Configuration.
    Supports environment variables with sensible defaults for local development.
    """
    APP_NAME: str = "BrandSynapse Real-Time Intelligence"
    APP_VERSION: str = "2.0.0"
    DEBUG: bool = False

    @field_validator("DEBUG", mode="before")
    @classmethod
    def parse_debug_env(cls, v: Any) -> bool:
        if isinstance(v, bool):
            return v
        if isinstance(v, str):
            val = v.strip().lower()
            if val in {"1", "true", "yes", "on", "debug", "dev", "development"}:
                return True
            if val in {"0", "false", "no", "off", "release", "prod", "production", ""}:
                return False
        return bool(v)
    
    # Server & Networking
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    SECRET_KEY: str = "brandsynapse-enterprise-secret-key-2026"
    
    # Redis Streaming & In-Memory Cache
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_ENABLED: bool = False  # Auto-fallback to embedded in-memory broker if False or unreachable
    
    # ClickHouse Time-Series Database
    CLICKHOUSE_HOST: str = "localhost"
    CLICKHOUSE_PORT: int = 8123
    CLICKHOUSE_USER: str = "default"
    CLICKHOUSE_PASSWORD: str = ""
    CLICKHOUSE_DB: str = "default"
    CLICKHOUSE_ENABLED: bool = False  # Auto-fallback to in-memory event store if False or unreachable
    
    # Stream Processing Parameters
    STREAM_RAW_TOPIC: str = "stream:raw.feedback.events"
    STREAM_PROCESSED_TOPIC: str = "stream:processed.sentiment.events"
    STREAM_ALERTS_TOPIC: str = "stream:alerts.threshold.spikes"
    CONSUMER_BATCH_SIZE: int = 50
    CONSUMER_BLOCK_MS: int = 100
    
    # Alerting Thresholds
    ALERT_NEGATIVE_PERCENT_THRESHOLD: float = 30.0
    ALERT_COMPLAINT_PERCENT_THRESHOLD: float = 25.0
    ALERT_CRITICAL_TICKETS_THRESHOLD: int = 1
    
    class Config:
        env_file = ".env"
        extra = "allow"

settings = Settings()
