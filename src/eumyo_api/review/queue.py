from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum


class ReviewStatus(StrEnum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


@dataclass
class ReviewItem:
    id: str
    source_url: str
    reason: str
    payload_summary: str
    status: ReviewStatus = ReviewStatus.PENDING
    reviewer_note: str | None = None
    reviewed_at: datetime | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))


class ReviewQueue:
    def __init__(self) -> None:
        self._items: dict[str, ReviewItem] = {
            "rq-001": ReviewItem(
                id="rq-001",
                source_url="https://example.org/opportunity/alpha",
                reason="missing_type",
                payload_summary="Title present; summary present; type missing.",
            ),
            "rq-002": ReviewItem(
                id="rq-002",
                source_url="https://example.org/opportunity/beta",
                reason="deadline_in_past",
                payload_summary="Deadline parsed as 2025-01-20.",
            ),
        }

    def list(self, status: ReviewStatus | None = None) -> list[ReviewItem]:
        items = list(self._items.values())
        if status is not None:
            items = [item for item in items if item.status == status]
        return sorted(items, key=lambda item: item.created_at, reverse=True)

    def get(self, item_id: str) -> ReviewItem | None:
        return self._items.get(item_id)

    def approve(self, item_id: str, note: str | None = None) -> ReviewItem | None:
        item = self._items.get(item_id)
        if item is None:
            return None
        item.status = ReviewStatus.APPROVED
        item.reviewer_note = note
        item.reviewed_at = datetime.now(UTC)
        return item

    def reject(self, item_id: str, note: str | None = None) -> ReviewItem | None:
        item = self._items.get(item_id)
        if item is None:
            return None
        item.status = ReviewStatus.REJECTED
        item.reviewer_note = note
        item.reviewed_at = datetime.now(UTC)
        return item

    def enqueue(self, source_url: str, reason: str, payload_summary: str) -> ReviewItem:
        item_id = self._next_item_id()
        item = ReviewItem(
            id=item_id,
            source_url=source_url,
            reason=reason,
            payload_summary=payload_summary,
        )
        self._items[item_id] = item
        return item

    def _next_item_id(self) -> str:
        max_seen = 0
        for key in self._items:
            if key.startswith("rq-"):
                try:
                    max_seen = max(max_seen, int(key.split("-")[1]))
                except ValueError:
                    continue
        return f"rq-{max_seen + 1:03d}"


review_queue = ReviewQueue()
