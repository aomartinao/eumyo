from fastapi.testclient import TestClient

from eumyo_api.main import app


client = TestClient(app)


def test_search_endpoint_returns_filtered_items_and_facets() -> None:
    response = client.get("/api/v1/opportunities/search", params={"q": "hack"})
    assert response.status_code == 200

    payload = response.json()
    assert payload["total"] == 1
    assert payload["items"][0]["id"] == "opp-001"
    assert payload["facets"]["type"]["hackathon"] == 1
    assert payload["facets"]["country"]["DE"] == 1


def test_search_endpoint_supports_country_filter() -> None:
    response = client.get("/api/v1/opportunities/search", params={"country": "CZ"})
    assert response.status_code == 200

    payload = response.json()
    assert payload["total"] == 1
    assert payload["items"][0]["country_code"] == "CZ"
