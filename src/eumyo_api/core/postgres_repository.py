from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import psycopg
from psycopg.rows import dict_row

from eumyo_api.core.models import Opportunity, OpportunityType
from eumyo_api.geo.resolution import resolve_opportunity_location


@dataclass(frozen=True)
class PostgresRepository:
    dsn: str

    def list_opportunities(
        self,
        opportunity_type: OpportunityType | None = None,
        country_code: str | None = None,
        min_age: int | None = None,
        max_age: int | None = None,
    ) -> list[Opportunity]:
        query = """
        SELECT
            id::text,
            title,
            COALESCE(summary, '') AS summary,
            source_url,
            opportunity_type,
            country_code,
            city,
            latitude,
            longitude,
            min_age,
            max_age,
            application_deadline_at,
            COALESCE(quality_score, 0.0) AS quality_score
        FROM opportunities
        WHERE active_status = TRUE
          AND (%(type)s::text IS NULL OR opportunity_type = %(type)s::text)
          AND (%(min_age)s::int IS NULL OR max_age IS NULL OR max_age >= %(min_age)s::int)
          AND (%(max_age)s::int IS NULL OR min_age IS NULL OR min_age <= %(max_age)s::int)
        ORDER BY created_at DESC
        LIMIT 500
        """

        params = {
            "type": opportunity_type.value if opportunity_type else None,
            "min_age": min_age,
            "max_age": max_age,
        }

        with psycopg.connect(self.dsn, row_factory=dict_row) as conn:
            with conn.cursor() as cur:
                cur.execute(query, params)
                rows = cur.fetchall()

        items = [self._row_to_opportunity(row) for row in rows]
        if country_code is not None:
            normalized = country_code.upper()
            items = [item for item in items if item.country_code.upper() == normalized]
        return items

    def get_opportunity(self, opportunity_id: str) -> Opportunity | None:
        query = """
        SELECT
            id::text,
            title,
            COALESCE(summary, '') AS summary,
            source_url,
            opportunity_type,
            country_code,
            city,
            latitude,
            longitude,
            min_age,
            max_age,
            application_deadline_at,
            COALESCE(quality_score, 0.0) AS quality_score
        FROM opportunities
        WHERE id::text = %(id)s
        LIMIT 1
        """

        with psycopg.connect(self.dsn, row_factory=dict_row) as conn:
            with conn.cursor() as cur:
                cur.execute(query, {"id": opportunity_id})
                row = cur.fetchone()

        if row is None:
            return None

        return self._row_to_opportunity(row)

    def list_available_filters(self) -> dict[str, list[str]]:
        with psycopg.connect(self.dsn, row_factory=dict_row) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT
                        id::text,
                        title,
                        COALESCE(summary, '') AS summary,
                        source_url,
                        opportunity_type,
                        country_code,
                        city,
                        latitude,
                        longitude,
                        min_age,
                        max_age,
                        application_deadline_at,
                        COALESCE(quality_score, 0.0) AS quality_score
                    FROM opportunities
                    WHERE active_status = TRUE
                    """
                )
                rows = cur.fetchall()

        items = [self._row_to_opportunity(row) for row in rows]
        types = sorted({item.opportunity_type.value for item in items})
        countries = sorted({item.country_code for item in items if item.country_code and item.country_code != "ZZ"})

        return {
            "types": types,
            "countries": countries,
        }

    @staticmethod
    def _row_to_opportunity(row: dict[str, Any]) -> Opportunity:
        raw_type = (row.get("opportunity_type") or "program").lower()
        try:
            parsed_type = OpportunityType(raw_type)
        except ValueError:
            parsed_type = OpportunityType.OTHER

        resolved = resolve_opportunity_location(
            title=row.get("title"),
            summary=row.get("summary"),
            country_code=row.get("country_code"),
            city=row.get("city"),
            latitude=row.get("latitude"),
            longitude=row.get("longitude"),
        )

        return Opportunity(
            id=row["id"],
            title=row["title"],
            summary=row["summary"],
            source_url=row["source_url"],
            opportunity_type=parsed_type,
            country_code=(resolved.country_code or "ZZ")[:2],
            city=resolved.city,
            latitude=resolved.latitude,
            longitude=resolved.longitude,
            min_age=row.get("min_age"),
            max_age=row.get("max_age"),
            deadline_at=row.get("application_deadline_at"),
            quality_score=float(row.get("quality_score") or 0.0),
        )
