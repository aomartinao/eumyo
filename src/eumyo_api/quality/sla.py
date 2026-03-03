from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta


@dataclass(frozen=True)
class QualityInput:
    total_records: int
    refreshed_within_30d: int
    records_with_required_fields: int


@dataclass(frozen=True)
class QualitySnapshot:
    freshness_ratio: float
    completeness_ratio: float
    generated_at: datetime

    @property
    def freshness_ok(self) -> bool:
        return self.freshness_ratio >= 0.90

    @property
    def completeness_ok(self) -> bool:
        return self.completeness_ratio >= 0.95


def compute_quality_snapshot(data: QualityInput) -> QualitySnapshot:
    if data.total_records <= 0:
        return QualitySnapshot(freshness_ratio=0.0, completeness_ratio=0.0, generated_at=datetime.now(UTC))

    freshness = max(0.0, min(1.0, data.refreshed_within_30d / data.total_records))
    completeness = max(0.0, min(1.0, data.records_with_required_fields / data.total_records))

    return QualitySnapshot(
        freshness_ratio=round(freshness, 4),
        completeness_ratio=round(completeness, 4),
        generated_at=datetime.now(UTC),
    )


def stale_cutoff(now: datetime | None = None, days: int = 30) -> datetime:
    current = now or datetime.now(UTC)
    return current - timedelta(days=days)
