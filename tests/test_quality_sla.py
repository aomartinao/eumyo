from __future__ import annotations

from eumyo_api.quality.sla import QualityInput, compute_quality_snapshot


def test_compute_quality_snapshot_ratios() -> None:
    snapshot = compute_quality_snapshot(
        QualityInput(
            total_records=100,
            refreshed_within_30d=91,
            records_with_required_fields=96,
        )
    )

    assert snapshot.freshness_ratio == 0.91
    assert snapshot.completeness_ratio == 0.96
    assert snapshot.freshness_ok is True
    assert snapshot.completeness_ok is True


def test_compute_quality_snapshot_zero_total() -> None:
    snapshot = compute_quality_snapshot(
        QualityInput(
            total_records=0,
            refreshed_within_30d=0,
            records_with_required_fields=0,
        )
    )

    assert snapshot.freshness_ratio == 0.0
    assert snapshot.completeness_ratio == 0.0
    assert snapshot.freshness_ok is False
