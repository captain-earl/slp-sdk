"""Composio integration client."""

from typing import Any, Optional
import httpx


class ComposioClient:
    """Client for Composio API (100+ app integrations)."""
    
    def __init__(self, api_key: str, base_url: Optional[str] = None):
        self.api_key = api_key
        self.base_url = base_url or "https://backend.composio.dev/api/v1"
        self._client: Optional[httpx.AsyncClient] = None
    
    @property
    def client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                headers={
                    "x-api-key": self.api_key,
                    "Content-Type": "application/json",
                },
            )
        return self._client
    
    async def connect(self) -> None:
        """Verify connection by fetching actions."""
        try:
            await self.client.get("/actions")
        except Exception as e:
            raise ConnectionError(f"Composio connection failed: {e}")
    
    async def disconnect(self) -> None:
        if self._client:
            await self._client.aclose()
            self._client = None
    
    async def health(self) -> bool:
        try:
            await self.client.get("/actions", timeout=5.0)
            return True
        except:
            return False
    
    async def get_actions(self, app: Optional[str] = None) -> list[dict]:
        """Get available actions, optionally filtered by app."""
        params = {"app": app} if app else {}
        response = await self.client.get("/actions", params=params)
        response.raise_for_status()
        data = response.json()
        return data.get("items", [])
    
    async def execute(self, action_name: str, params: dict[str, Any]) -> dict:
        """Execute an action."""
        response = await self.client.post(
            f"/actions/{action_name}/execute",
            json={"params": params}
        )
        response.raise_for_status()
        return response.json()
    
    async def execute_with_connection(
        self,
        action_name: str,
        connection_id: str,
        params: dict[str, Any]
    ) -> dict:
        """Execute an action with a specific connection."""
        response = await self.client.post(
            f"/actions/{action_name}/execute",
            json={"connectionId": connection_id, "params": params}
        )
        response.raise_for_status()
        return response.json()
