import os
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

import requests
from dotenv import load_dotenv

load_dotenv()

DEFAULT_BASE_URL = "https://intervals.icu/api/v1"
DEFAULT_API_KEY = os.getenv("INTERVALS_ICU_API_KEY")


class IntervalsApiError(Exception):
    pass


class IntervalsApi:
    def __init__(self, api_key: Optional[str] = None, base_url: str = DEFAULT_BASE_URL):
        self.api_key = api_key or DEFAULT_API_KEY
        if not self.api_key:
            raise ValueError("INTERVALS_ICU_API_KEY is required")

        self.base_url = base_url.rstrip("/")
        self.auth = ("API_KEY", self.api_key)
        self.json_headers = {"Accept": "application/json"}
        self.csv_headers = {"Accept": "text/csv"}

    def _request(self, method: str, path: str, params: Optional[Dict[str, Any]] = None, headers: Optional[Dict[str, str]] = None):
        url = f"{self.base_url}/{path.lstrip('/') }"
        response = requests.request(method, url, headers=headers or self.json_headers, auth=self.auth, params=params)
        if not response.ok:
            raise IntervalsApiError(f"{method} {url} failed: {response.status_code} {response.text}")
        return response

    def get_athlete_profile(self, athlete_id: str) -> Dict[str, Any]:
        response = self._request("GET", f"athlete/{athlete_id}/profile")
        return response.json()

    def list_activities(
        self,
        athlete_id: str,
        oldest: Optional[str] = None,
        newest: Optional[str] = None,
        fields: Optional[List[str]] = None,
        limit: int = 200,
    ) -> List[Dict[str, Any]]:
        if not oldest:
            newest_date = datetime.now().date()
            oldest_date = newest_date - timedelta(days=14)
            oldest = oldest_date.isoformat()
            newest = newest_date.isoformat()

        params: Dict[str, Any] = {"oldest": oldest}
        if newest:
            params["newest"] = newest
        if fields:
            params["fields"] = ",".join(fields)
        params["limit"] = limit

        response = self._request("GET", f"athlete/{athlete_id}/activities", params=params)
        return response.json()

    def get_wellness_record(self, athlete_id: str, date: str) -> Dict[str, Any]:
        response = self._request("GET", f"athlete/{athlete_id}/wellness/{date}")
        return response.json()

    def download_activities_csv(self, athlete_id: str, output_file: str = "activities.csv") -> None:
        response = self._request("GET", f"athlete/{athlete_id}/activities.csv", headers=self.csv_headers)
        with open(output_file, "wb") as f:
            f.write(response.content)

    def get_athlete_summary(self, athlete_id: str, ext: str = "json", start: Optional[str] = None, end: Optional[str] = None) -> Any:
        path = f"athlete/{athlete_id}/athlete-summary.{ext}"
        params: Dict[str, Any] = {}
        if start:
            params["start"] = start
        if end:
            params["newest"] = end
        response = self._request("GET", path, params=params)
        if ext == "json":
            return response.json()
        return response.text

    def get_account_info(self) -> Dict[str, Any]:
        """Fetch account information."""
        response = self._request("GET", "athlete")
        return response.json()

    def get_fitness_metrics(self, athlete_id: str, date: Optional[str] = None) -> Dict[str, Any]:
        """
        Fetch fitness metrics (CTL, ATL, TSB) for a given date.
        
        Returns:
            dict with 'date', 'ctl', 'atl', 'tsb' keys
        """
        from datetime import date as date_module
        
        if date is None:
            date = date_module.today().isoformat()
        
        wellness = self.get_wellness_record(athlete_id, date)
        
        ctl = wellness.get("ctl")
        atl = wellness.get("atl")
        tsb = (ctl - atl) if (ctl is not None and atl is not None) else None
        
        return {
            "date": date,
            "ctl": ctl,
            "atl": atl,
            "tsb": tsb
        }

    def get_recent_tss(self, athlete_id: str, limit: int = 5, oldest: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Fetch recent activities and extract TSS (Training Stress Score) for each.
        
        Args:
            athlete_id: Athlete ID
            limit: Max number of activities to return
            oldest: Optional oldest date (default: 2026-01-01)
        
        Returns:
            List of dicts with 'date', 'name', 'tss' keys
        """
        if not oldest:
            oldest = "2026-01-01"
        
        activities = self.list_activities(athlete_id, oldest=oldest, limit=limit)
        
        results = []
        for act in activities[:limit]:
            results.append({
                "date": act.get("start_date"),
                "name": act.get("name"),
                "tss": act.get("training_load", 0)
            })
        
        return results


if __name__ == "__main__":
    api = IntervalsApi()
    print(api.get_athlete_profile("i273685"))
