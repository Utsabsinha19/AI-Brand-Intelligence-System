from abc import ABC, abstractmethod
from typing import AsyncGenerator
from backend.api.schemas import RawFeedbackPayload

class BaseConnector(ABC):
    """
    Abstract Base Class for continuous data connectors (Webhooks, Streams, Pollers).
    """
    def __init__(self, source_name: str, tenant_id: str = "default_tenant"):
        self.source_name = source_name
        self.tenant_id = tenant_id
        self.is_running = False

    @abstractmethod
    async def start(self) -> AsyncGenerator[RawFeedbackPayload, None]:
        """
        Starts the connector and yields standardized RawFeedbackPayload instances.
        """
        pass

    async def stop(self):
        """
        Gracefully halts the connector.
        """
        self.is_running = False
