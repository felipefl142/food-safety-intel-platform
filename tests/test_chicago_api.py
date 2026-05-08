from food_safety_intel.io import chicago_api
from food_safety_intel.io.chicago_api import ChicagoFoodInspectionsClient


def test_endpoint_builds_correctly():
    client = ChicagoFoodInspectionsClient(dataset_id="4ijn-s7e5")
    assert client.endpoint.endswith("/resource/4ijn-s7e5.json")


def test_default_headers_without_token():
    client = ChicagoFoodInspectionsClient(dataset_id="4ijn-s7e5")
    headers = client.default_headers()
    assert headers == {"Accept": "application/json"}


def test_default_headers_with_token():
    client = ChicagoFoodInspectionsClient(dataset_id="4ijn-s7e5", app_token="abc")
    headers = client.default_headers()
    assert headers["X-App-Token"] == "abc"


def test_fetch_rows_sends_where_and_order_params(monkeypatch):
    captured: dict[str, object] = {}

    class DummyResponse:
        def raise_for_status(self) -> None:
            return None

        def json(self) -> list[dict[str, str]]:
            return []

    def fake_get(url: str, headers: dict[str, str], params: dict[str, object], timeout: int):
        captured["url"] = url
        captured["headers"] = headers
        captured["params"] = params
        captured["timeout"] = timeout
        return DummyResponse()

    monkeypatch.setattr(chicago_api.requests, "get", fake_get)

    client = ChicagoFoodInspectionsClient(dataset_id="4ijn-s7e5", app_token="abc", timeout=15)
    client.fetch_rows(
        limit=25,
        offset=50,
        where="results = 'Fail'",
        order="inspection_date DESC, inspection_id DESC",
    )

    assert captured["url"] == client.endpoint
    assert captured["headers"] == {"Accept": "application/json", "X-App-Token": "abc"}
    assert captured["timeout"] == 15
    assert captured["params"] == {
        "$limit": 25,
        "$offset": 50,
        "$where": "results = 'Fail'",
        "$order": "inspection_date DESC, inspection_id DESC",
    }
