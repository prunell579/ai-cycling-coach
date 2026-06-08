from datetime import date, timedelta
from typing import Any

import httpx

from app.config import settings

BASE_URL = "https://intervals.icu/api/v1"


class IntervalsApiError(Exception):
    pass


class IntervalsClient:
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or settings.intervals_icu_api_key
        if not self.api_key:
            raise ValueError("INTERVALS_API_KEY is required")
        self.auth = ("API_KEY", self.api_key)

    async def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        async with httpx.AsyncClient() as client:
            url = f"{BASE_URL}/{path.lstrip('/')}"
            resp = await client.get(url, auth=self.auth, params=params, timeout=30)
            if not resp.is_success:
                raise IntervalsApiError(
                    f"GET {url} failed: {resp.status_code} {resp.text}"
                )
            return resp.json()

    async def get_account_info(self) -> dict[str, Any]:
        return await self._get("athlete")

    async def get_profile(self, athlete_id: str) -> dict[str, Any]:
        return await self._get(f"athlete/{athlete_id}/profile")

    async def list_activities(
        self,
        athlete_id: str,
        oldest: str | None = None,
        newest: str | None = None,
        limit: int = 200,
    ) -> list[dict[str, Any]]:
        if not oldest:
            newest_date = date.today()
            oldest_date = newest_date - timedelta(days=14)
            oldest = oldest_date.isoformat()
            newest = newest_date.isoformat()

        params: dict[str, Any] = {
            "oldest": oldest,
            "limit": limit,
        }
        if newest:
            params["newest"] = newest

        return await self._get(f"athlete/{athlete_id}/activities", params=params)

    async def get_wellness(self, athlete_id: str, day: str) -> dict[str, Any]:
        return await self._get(f"athlete/{athlete_id}/wellness/{day}")
