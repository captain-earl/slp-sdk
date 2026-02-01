"""GoHighLevel integration client."""

from typing import Any, Optional
import httpx


class GHLClient:
    """Client for GoHighLevel API."""
    
    def __init__(self, api_key: str, location_id: str, base_url: Optional[str] = None):
        self.api_key = api_key
        self.location_id = location_id
        self.base_url = base_url or "https://rest.gohighlevel.com/v1"
        self._client: Optional[httpx.AsyncClient] = None
        
        # Sub-APIs
        self.contacts = ContactsAPI(self)
        self.opportunities = OpportunitiesAPI(self)
        self.campaigns = CampaignsAPI(self)
    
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
        """Verify connection by fetching location."""
        await self.client.get(f"/locations/{self.location_id}")
    
    async def disconnect(self) -> None:
        if self._client:
            await self._client.aclose()
            self._client = None
    
    async def health(self) -> bool:
        try:
            await self.client.get(f"/locations/{self.location_id}", timeout=5.0)
            return True
        except:
            return False


class ContactsAPI:
    """Contacts API wrapper."""
    
    def __init__(self, ghl: GHLClient):
        self.ghl = ghl
    
    async def list(self, limit: int = 100, page: int = 1) -> list[dict]:
        """List contacts."""
        response = await self.ghl.client.get(
            "/contacts",
            params={"locationId": self.ghl.location_id, "limit": limit, "page": page}
        )
        response.raise_for_status()
        data = response.json()
        return data.get("contacts", [])
    
    async def get(self, contact_id: str) -> dict:
        """Get a contact by ID."""
        response = await self.ghl.client.get(f"/contacts/{contact_id}")
        response.raise_for_status()
        return response.json()
    
    async def create(self, data: dict[str, Any]) -> dict:
        """Create a new contact."""
        response = await self.ghl.client.post(
            "/contacts",
            json={"locationId": self.ghl.location_id, **data}
        )
        response.raise_for_status()
        return response.json()
    
    async def update(self, contact_id: str, data: dict[str, Any]) -> dict:
        """Update a contact."""
        response = await self.ghl.client.put(f"/contacts/{contact_id}", json=data)
        response.raise_for_status()
        return response.json()
    
    async def search(self, query: str) -> list[dict]:
        """Search contacts."""
        response = await self.ghl.client.get(
            "/contacts/search",
            params={"locationId": self.ghl.location_id, "query": query}
        )
        response.raise_for_status()
        data = response.json()
        return data.get("contacts", [])


class OpportunitiesAPI:
    """Opportunities API wrapper."""
    
    def __init__(self, ghl: GHLClient):
        self.ghl = ghl
    
    async def list(self, pipeline_id: Optional[str] = None) -> list[dict]:
        """List opportunities."""
        params: dict[str, Any] = {"locationId": self.ghl.location_id}
        if pipeline_id:
            params["pipelineId"] = pipeline_id
        
        response = await self.ghl.client.get("/opportunities", params=params)
        response.raise_for_status()
        data = response.json()
        return data.get("opportunities", [])
    
    async def create(self, data: dict[str, Any]) -> dict:
        """Create an opportunity."""
        response = await self.ghl.client.post(
            "/opportunities",
            json={"locationId": self.ghl.location_id, **data}
        )
        response.raise_for_status()
        return response.json()


class CampaignsAPI:
    """Campaigns API wrapper."""
    
    def __init__(self, ghl: GHLClient):
        self.ghl = ghl
    
    async def list(self) -> list[dict]:
        """List campaigns."""
        response = await self.ghl.client.get(
            "/campaigns",
            params={"locationId": self.ghl.location_id}
        )
        response.raise_for_status()
        data = response.json()
        return data.get("campaigns", [])
