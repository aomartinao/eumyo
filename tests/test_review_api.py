from fastapi.testclient import TestClient
import pytest

from eumyo_api.main import app


client = TestClient(app)


@pytest.fixture(autouse=True)
def _auth_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("EUMYO_AUTH_DISABLED", "0")
    monkeypatch.setenv("EUMYO_API_TOKENS", "admin-token:admin,reviewer-token:reviewer")


def _auth_header(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_list_pending_review_items() -> None:
    response = client.get(
        "/api/v1/admin/review-items",
        params={"status": "pending"},
        headers=_auth_header("reviewer-token"),
    )
    assert response.status_code == 200

    items = response.json()
    assert len(items) >= 2
    assert all(item["status"] == "pending" for item in items)


def test_approve_review_item() -> None:
    response = client.post(
        "/api/v1/admin/review-items/rq-001/approve",
        json={"note": "Looks valid"},
        headers=_auth_header("admin-token"),
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "approved"
    assert payload["reviewer_note"] == "Looks valid"


def test_reject_missing_item_returns_404() -> None:
    response = client.post(
        "/api/v1/admin/review-items/rq-missing/reject",
        json={"note": "No record"},
        headers=_auth_header("admin-token"),
    )
    assert response.status_code == 404


def test_admin_review_items_requires_bearer_token() -> None:
    response = client.get("/api/v1/admin/review-items")
    assert response.status_code == 401


def test_reviewer_cannot_approve_review_item() -> None:
    response = client.post(
        "/api/v1/admin/review-items/rq-001/approve",
        json={"note": "reviewer tries to approve"},
        headers=_auth_header("reviewer-token"),
    )
    assert response.status_code == 403
