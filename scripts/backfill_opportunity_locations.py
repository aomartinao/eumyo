#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os

import psycopg
from psycopg.rows import dict_row

from eumyo_api.geo.resolution import resolve_opportunity_location


def main() -> None:
    parser = argparse.ArgumentParser(description="Backfill resolved opportunity locations in Postgres")
    parser.add_argument(
        "--database-url",
        default=os.getenv("DATABASE_URL"),
        help="Postgres DSN. Defaults to DATABASE_URL.",
    )
    parser.add_argument("--limit", type=int, default=None, help="Optional limit for one-off verification runs")
    parser.add_argument("--dry-run", action="store_true", help="Compute changes without writing them")
    args = parser.parse_args()

    if not args.database_url:
        raise SystemExit("DATABASE_URL is required. Pass --database-url or export DATABASE_URL.")

    select_sql = """
        SELECT
            id::text,
            title,
            COALESCE(summary, '') AS summary,
            country_code,
            city,
            latitude,
            longitude
        FROM opportunities
        WHERE active_status = TRUE
        ORDER BY created_at DESC
    """
    if args.limit is not None:
        select_sql += " LIMIT %(limit)s"

    updated = 0
    unchanged = 0

    with psycopg.connect(args.database_url, row_factory=dict_row) as conn:
        with conn.cursor() as cur:
            cur.execute(select_sql, {"limit": args.limit} if args.limit is not None else None)
            rows = cur.fetchall()

        for row in rows:
            resolved = resolve_opportunity_location(
                title=row.get("title"),
                summary=row.get("summary"),
                country_code=row.get("country_code"),
                city=row.get("city"),
                latitude=row.get("latitude"),
                longitude=row.get("longitude"),
            )

            current_country = (row.get("country_code") or None)
            current_city = row.get("city")
            current_latitude = row.get("latitude")
            current_longitude = row.get("longitude")

            changed = any(
                (
                    current_country != resolved.country_code,
                    current_city != resolved.city,
                    current_latitude != resolved.latitude,
                    current_longitude != resolved.longitude,
                )
            )
            if not changed:
                unchanged += 1
                continue

            updated += 1
            print(
                f"update {row['id']}: {current_city or '-'}, {current_country or '-'} -> "
                f"{resolved.city or '-'}, {resolved.country_code or '-'} [{resolved.source}]"
            )

            if args.dry_run:
                continue

            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE opportunities
                    SET
                        country_code = %(country_code)s,
                        city = %(city)s,
                        latitude = %(latitude)s,
                        longitude = %(longitude)s,
                        updated_at = now()
                    WHERE id::text = %(id)s
                    """,
                    {
                        "id": row["id"],
                        "country_code": resolved.country_code,
                        "city": resolved.city,
                        "latitude": resolved.latitude,
                        "longitude": resolved.longitude,
                    },
                )

    print(f"checked={len(rows)} updated={updated} unchanged={unchanged} dry_run={args.dry_run}")


if __name__ == "__main__":
    main()
