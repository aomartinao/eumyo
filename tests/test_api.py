from fastapi.testclient import TestClient

from eumyo_api.main import app


client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_list_opportunities_filter_by_type() -> None:
    response = client.get("/api/v1/opportunities", params={"type": "hackathon"})
    assert response.status_code == 200

    payload = response.json()
    assert payload["total"] == 1
    assert payload["limit"] == 50
    assert payload["offset"] == 0
    assert len(payload["items"]) == 1
    assert payload["items"][0]["id"] == "opp-001"
    assert payload["items"][0]["latitude"] == 52.52
    assert payload["items"][0]["longitude"] == 13.405


def test_list_opportunities_supports_pagination() -> None:
    response = client.get("/api/v1/opportunities", params={"limit": 1, "offset": 1})
    assert response.status_code == 200

    payload = response.json()
    assert payload["total"] == 2
    assert payload["limit"] == 1
    assert payload["offset"] == 1
    assert len(payload["items"]) == 1
    assert payload["items"][0]["id"] == "opp-002"


def test_opportunity_filters_endpoint() -> None:
    response = client.get("/api/v1/opportunities/filters")
    assert response.status_code == 200

    payload = response.json()
    assert "hackathon" in payload["types"]
    assert "mentoring" in payload["types"]
    assert "DE" in payload["countries"]
    assert "CZ" in payload["countries"]


def test_opportunity_not_found() -> None:
    response = client.get("/api/v1/opportunities/missing")
    assert response.status_code == 404
