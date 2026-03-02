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

    items = response.json()
    assert len(items) == 1
    assert items[0]["id"] == "opp-001"


def test_opportunity_not_found() -> None:
    response = client.get("/api/v1/opportunities/missing")
    assert response.status_code == 404
