import httpx
from typing import Dict, Any, Optional
from pydantic import BaseModel
import json

from app.config import get_settings

settings = get_settings()
class SupabaseResponse(BaseModel):
    data: Optional[Any] = None
    error: Optional[Dict[str, Any]] = None
    count: Optional[int] = None
    status: int = 200
class SupabaseService:
    def __init__(self):
        self.base_url = settings.supabase_url.rstrip('/')
        self.anon_key = settings.supabase_anon_key
        self.service_role_key = settings.supabase_service_role_key
        self.http_client = httpx.AsyncClient(timeout=30.0)

    async def _request(
        self,
        method: str,
        path: str,
        body: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        use_service_role: bool = False
    ) -> SupabaseResponse:
        url = f"{self.base_url}/rest/v1/{path}"
        request_headers = {
            "Authorization": f"Bearer {settings.supabase_service_role_key if use_service_role else self.anon_key}",
            "apikey": self.anon_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Prefer": "return=representation"
        }

        if headers:
            request_headers.update(headers)

        try:
            response = await self.http_client.request(
                method=method,
                url=url,
                json=body if method in ['POST', 'PUT', 'PATCH'] else None,
                params=params,
                headers=request_headers
            )

            response_data = {}
            if response.text:
                try:
                    response_data = response.json()
                except json.JSONDecodeError:
                    response_data = {"message": response.text}

            if response.is_success:
                return SupabaseResponse(
                    data=response_data,
                    status=response.status_code
                )
            else:
                return SupabaseResponse(
                    error={
                        "message": response_data.get("message", "Unknown error"),
                        "details": response_data
                    },
                    status=response.status_code
                )

        except Exception as e:
            return SupabaseResponse(
                error={"message": f"HTTP request failed: {str(e)}"},
                status=500
            )

    async def health_check(self) -> SupabaseResponse:
        """Check Supabase connection and return health status."""
        return await self._request("GET", "health", use_service_role=True)

    async def get_table(self, table: str, filters: Optional[Dict[str, Any]] = None) -> SupabaseResponse:
        """Get data from a Supabase table with optional filters."""
        params = {}
        if filters:
            for key, value in filters.items():
                if isinstance(value, list):
                    params[f"{key}=in."] = json.dumps(value)
                else:
                    params[key] = value

        return await self._request("GET", table, params=params)

    async def insert(self, table: str, data: Dict[str, Any]) -> SupabaseResponse:
        """Insert data into a Supabase table."""
        return await self._request("POST", table, body=data)

    async def update(self, table: str, id: str, data: Dict[str, Any]) -> SupabaseResponse:
        """Update a record in a Supabase table."""
        headers = {
            "Content-Range": f"{id}-{id}"
        }
        return await self._request("PATCH", f"{table}?id=eq.{id}", body=data, headers=headers)

    async def delete(self, table: str, id: str) -> SupabaseResponse:
        """Delete a record from a Supabase table."""
        return await self._request("DELETE", f"{table}?id=eq.{id}")

    async def execute_function(self, function: str, params: Optional[Dict[str, Any]] = None) -> SupabaseResponse:
        """Execute a Supabase Edge Function."""
        url = f"{self.base_url}/functions/v1/{function}"
        headers = {
            "Authorization": f"Bearer {self.anon_key}",
            "Content-Type": "application/json"
        }

        try:
            response = await self.http_client.post(
                url=url,
                json=params,
                headers=headers
            )

            if response.is_success:
                return SupabaseResponse(
                    data=response.json(),
                    status=response.status_code
                )
            else:
                return SupabaseResponse(
                    error={
                        "message": response.json().get("message", "Unknown error"),
                        "details": response.json()
                    },
                    status=response.status_code
                )

        except Exception as e:
            return SupabaseResponse(
                error={"message": f"Edge Function request failed: {str(e)}"},
                status=500
            )

    async def close(self):
        """Close the HTTP client."""
        await self.http_client.aclose()