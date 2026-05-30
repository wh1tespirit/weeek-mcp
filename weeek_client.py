import os
import httpx


class WeekError(Exception):
    pass


class WeekClient:
    BASE = "https://api.weeek.net/public/v1"

    def __init__(self, token=None, http_client=None):
        self.token = token if token is not None else os.environ.get("WEEEK_API_TOKEN")
        if not self.token:
            raise WeekError("WEEEK_API_TOKEN is not set — put it in .env")
        self._client = http_client or httpx.Client(
            base_url=self.BASE,
            headers={"Authorization": f"Bearer {self.token}"},
            timeout=30,
        )
        self._me_id = None

    def _request(self, method, path, *, params=None, json=None):
        resp = self._client.request(
            method, path, params=params, json=json,
            headers={"Authorization": f"Bearer {self.token}"},
        )
        if resp.status_code == 401:
            raise WeekError("401 Unauthorized — check WEEEK_API_TOKEN")
        try:
            data = resp.json()
        except Exception:
            raise WeekError(f"Non-JSON response ({resp.status_code}) for {method} {path}")
        if not data.get("success"):
            raise WeekError(f"Weeek API error {method} {path}: {data.get('errors') or data}")
        return data
