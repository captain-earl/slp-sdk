"""Main SLP SDK Client."""

import os
from typing import Optional
import httpx

from .composio import ComposioClient
from .ghl import GHLClient
from .supermemory import SuperMemoryClient


class SLPClient:
    """Main client for ServiceLine Pro integrations."""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        endpoint: Optional[str] = None,
        composio_api_key: Optional[str] = None,
        ghl_api_key: Optional[str] = None,
        ghl_location_id: Optional[str] = None,
        supermemory_api_key: Optional[str] = None,
    ):
        self.api_key = api_key or os.getenv("SLP_API_KEY", "")
        self.endpoint = endpoint or os.getenv("SLP_ENDPOINT", "https://api.servicelinepro.com")
        self._connected = False
        
        self.http = httpx.AsyncClient(
            base_url=self.endpoint,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
        )
        
        # Initialize sub-clients
        self.composio = ComposioClient(
            api_key=composio_api_key or os.getenv("COMPOSIO_API_KEY", "")
        )
        self.ghl = GHLClient(
            api_key=ghl_api_key or os.getenv("GHL_API_KEY", ""),
            location_id=ghl_location_id or os.getenv("GHL_LOCATION_ID", ""),
        )
        self.memory = SuperMemoryClient(
            api_key=supermemory_api_key or os.getenv("SUPERMEMORY_API_KEY", "")
        )
    
    async def connect(self) -> None:
        """Initialize all integrations."""
        await self.composio.connect()
        await self.ghl.connect()
        await self.memory.connect()
        self._connected = True
    
    async def disconnect(self) -> None:
        """Close all connections."""
        await self.http.aclose()
        await self.composio.disconnect()
        await self.ghl.disconnect()
        await self.memory.disconnect()
        self._connected = False
    
    @property
    def connected(self) -> bool:
        return self._connected
    
    async def is_connected(self) -> bool:
        return self._connected
    
    async def health(self) -> dict[str, bool]:
        """Check health of all integrations."""
        return {
            "composio": await self.composio.health(),
            "ghl": await self.ghl.health(),
            "memory": await self.memory.health(),
        }
