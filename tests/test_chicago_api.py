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
