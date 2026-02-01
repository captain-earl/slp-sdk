"""SuperMemory integration client."""

from typing import Any, Optional
import httpx


class SuperMemoryClient:
    """Client for SuperMemory API (long-term memory)."""
    
    def __init__(self, api_key: str, base_url: Optional[str] = None):
        self.api_key = api_key
        self.base_url = base_url or "https://api.supermemory.ai/v1"
        self._client: Optional[httpx.AsyncClient] = None
    
    @property
    def client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
            )
        return self._client
    
    async def connect(self) -> None:
        """Verify connection."""
        await self.client.get("/health")
    
    async def disconnect(self) -> None:
        if self._client:
            await self._client.aclose()
            self._client = None
    
    async def health(self) -> bool:
        try:
            await self.client.get("/health", timeout=5.0)
            return True
        except:
            return False
    
    async def add(
        self,
        content: str,
        tags: Optional[list[str]] = None,
        metadata: Optional[dict[str, Any]] = None
    ) -> dict[str, str]:
        """Add a memory entry."""
        response = await self.client.post(
            "/memories",
            json={"content": content, "tags": tags or [], "metadata": metadata or {}}
        )
        response.raise_for_status()
        return response.json()
    
    async def add_bulk(self, entries: list[dict[str, Any]]) -> dict[str, list[str]]:
        """Add multiple memory entries."""
        response = await self.client.post("/memories/bulk", json={"entries": entries})
        response.raise_for_status()
        return response.json()
    
    async def search(
        self,
        query: str,
        limit: int = 10,
        tags: Optional[list[str]] = None
    ) -> list[dict]:
        """Search memories."""
        params: dict[str, Any] = {"q": query, "limit": limit}
        if tags:
            params["tags"] = ",".join(tags)
        
        response = await self.client.get("/search", params=params)
        response.raise_for_status()
        data = response.json()
        return data.get("results", [])
    
    async def get(self, memory_id: str) -> Optional[dict]:
        """Get a memory by ID."""
        try:
            response = await self.client.get(f"/memories/{memory_id}")
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError:
            return None
    
    async def delete(self, memory_id: str) -> None:
        """Delete a memory."""
        await self.client.delete(f"/memories/{memory_id}")
    
    async def update(self, memory_id: str, data: dict[str, Any]) -> None:
        """Update a memory."""
        await self.client.patch(f"/memories/{memory_id}", json=data)
    
    async def list(self, limit: int = 100, tags: Optional[list[str]] = None) -> list[dict]:
        """List memories."""
        params: dict[str, Any] = {"limit": limit}
        if tags:
            params["tags"] = ",".join(tags)
        
        response = await self.client.get("/memories", params=params)
        response.raise_for_status()
        data = response.json()
        return data.get("memories", [])
