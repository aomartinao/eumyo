#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
from dataclasses import asdict

from eumyo_api.ingestion.pipeline import (
    InMemoryOpportunitySink,
    PostgresOpportunitySink,
    build_sink_from_env,
    run_ingestion_pipeline,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run one end-to-end ingestion pipeline pass")
    parser.add_argument("source_url", help="Root source URL used for crawling links")
    parser.add_argument("--max-links", type=int, default=25, help="Maximum discovered links to process")
    parser.add_argument("--country", type=str, default=None, help="Default country code for normalized rows")
    parser.add_argument("--city", type=str, default=None, help="Default city for normalized rows")
    parser.add_argument(
        "--database-url",
        type=str,
        default=None,
        help="Postgres DSN override. If omitted, DATABASE_URL is used. If missing, memory sink is used.",
    )
    args = parser.parse_args()

    if args.database_url:
        sink = PostgresOpportunitySink(dsn=args.database_url)
    else:
        env_dsn = os.getenv("DATABASE_URL")
        sink = build_sink_from_env() if env_dsn else InMemoryOpportunitySink()

    result = run_ingestion_pipeline(
        args.source_url,
        sink=sink,
        max_links=args.max_links,
        default_country_code=args.country,
        default_city=args.city,
    )

    payload = asdict(result)
    payload["started_at"] = result.started_at.isoformat()
    payload["finished_at"] = result.finished_at.isoformat()

    if isinstance(sink, InMemoryOpportunitySink):
        payload["in_memory_rows"] = [
            {
                "id": row_id,
                **asdict(row),
            }
            for row_id, row in sink.list_rows()
        ]

    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
