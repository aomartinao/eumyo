from fastapi.testclient import TestClient

from eumyo_api.main import app


client = TestClient(app)


def test_list_pending_review_items() -> None:
    response = client.get("/api/v1/admin/review-items", params={"status": "pending"})
    assert response.status_code == 200

    items = response.json()
    assert len(items) >= 2
    assert all(item["status"] == "pending" for item in items)


def test_approve_review_item() -> None:
    response = client.post("/api/v1/admin/review-items/rq-001/approve", json={"note": "Looks valid"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "approved"
    assert payload["reviewer_note"] == "Looks valid"


def test_reject_missing_item_returns_404() -> None:
    response = client.post("/api/v1/admin/review-items/rq-missing/reject", json={"note": "No record"})
    assert response.status_code == 404
