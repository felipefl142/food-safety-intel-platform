from __future__ import annotations

from typing import Any

import requests

BASE_DOMAIN = "https://data.cityofchicago.org"


class ChicagoFoodInspectionsClient:
    def __init__(self, dataset_id: str, app_token: str | None = None, timeout: int = 30) -> None:
        self.dataset_id = dataset_id
        self.app_token = app_token
        self.timeout = timeout

    @property
    def endpoint(self) -> str:
        return f"{BASE_DOMAIN}/resource/{self.dataset_id}.json"

    def default_headers(self) -> dict[str, str]:
        headers = {"Accept": "application/json"}
        if self.app_token:
            headers["X-App-Token"] = self.app_token
        return headers

    def fetch_rows(
        self,
        limit: int = 1000,
        offset: int = 0,
        where: str | None = None,
        order: str | None = None,
    ) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"$limit": limit, "$offset": offset}
        if where:
            params["$where"] = where
        if order:
            params["$order"] = order

        response = requests.get(
            self.endpoint,
            headers=self.default_headers(),
            params=params,
            timeout=self.timeout,
        )
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, list):
            raise ValueError("Expected a list response from the Chicago open data endpoint.")
        return data
