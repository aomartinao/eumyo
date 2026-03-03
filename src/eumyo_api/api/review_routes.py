from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, HttpUrl

from eumyo_api.review.queue import ReviewStatus, review_queue
from eumyo_api.security.auth import AuthContext, Role, require_roles

router = APIRouter(prefix="/api/v1/admin/review-items", tags=["review"])


class ReviewItemResponse(BaseModel):
    id: str
    source_url: HttpUrl
    reason: str
    payload_summary: str
    status: ReviewStatus
    reviewer_note: str | None
    reviewed_at: datetime | None
    created_at: datetime


class ReviewActionRequest(BaseModel):
    note: str | None = None


@router.get("", response_model=list[ReviewItemResponse])
def list_review_items(
    status: ReviewStatus | None = Query(default=None),
    _: AuthContext = Depends(require_roles(Role.ADMIN, Role.REVIEWER)),
) -> list[ReviewItemResponse]:
    items = review_queue.list(status=status)
    return [ReviewItemResponse.model_validate(item.__dict__) for item in items]


@router.post("/{item_id}/approve", response_model=ReviewItemResponse)
def approve_review_item(
    item_id: str,
    request: ReviewActionRequest,
    _: AuthContext = Depends(require_roles(Role.ADMIN)),
) -> ReviewItemResponse:
    item = review_queue.approve(item_id, note=request.note)
    if item is None:
        raise HTTPException(status_code=404, detail="Review item not found")
    return ReviewItemResponse.model_validate(item.__dict__)


@router.post("/{item_id}/reject", response_model=ReviewItemResponse)
def reject_review_item(
    item_id: str,
    request: ReviewActionRequest,
    _: AuthContext = Depends(require_roles(Role.ADMIN)),
) -> ReviewItemResponse:
    item = review_queue.reject(item_id, note=request.note)
    if item is None:
        raise HTTPException(status_code=404, detail="Review item not found")
    return ReviewItemResponse.model_validate(item.__dict__)
