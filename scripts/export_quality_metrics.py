#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from eumyo_api.quality.sla import QualityInput, compute_quality_snapshot


def main() -> None:
    parser = argparse.ArgumentParser(description="Export EUMYO quality SLA metrics in Prometheus text format")
    parser.add_argument("--total", type=int, required=True)
    parser.add_argument("--fresh", type=int, required=True)
    parser.add_argument("--complete", type=int, required=True)
    parser.add_argument("--out", type=Path, default=Path("ops/observability/prometheus/quality_metrics.prom"))
    args = parser.parse_args()

    snapshot = compute_quality_snapshot(
        QualityInput(
            total_records=args.total,
            refreshed_within_30d=args.fresh,
            records_with_required_fields=args.complete,
        )
    )

    output = "\n".join(
        [
            "# HELP eumyo_quality_freshness_ratio Ratio of records refreshed within 30 days.",
            "# TYPE eumyo_quality_freshness_ratio gauge",
            f"eumyo_quality_freshness_ratio {snapshot.freshness_ratio}",
            "# HELP eumyo_quality_completeness_ratio Ratio of records with required fields.",
            "# TYPE eumyo_quality_completeness_ratio gauge",
            f"eumyo_quality_completeness_ratio {snapshot.completeness_ratio}",
        ]
    )

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(output + "\n")
    print(f"Wrote quality metrics: {args.out}")


if __name__ == "__main__":
    main()
