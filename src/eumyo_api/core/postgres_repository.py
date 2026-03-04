from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import psycopg
from psycopg.rows import dict_row

from eumyo_api.core.models import Opportunity, OpportunityType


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
            min_age,
            max_age,
            application_deadline_at,
            COALESCE(quality_score, 0.0) AS quality_score
        FROM opportunities
        WHERE active_status = TRUE
          AND (%(type)s::text IS NULL OR opportunity_type = %(type)s::text)
          AND (%(country)s::text IS NULL OR country_code = %(country)s::text)
          AND (%(min_age)s::int IS NULL OR max_age IS NULL OR max_age >= %(min_age)s::int)
          AND (%(max_age)s::int IS NULL OR min_age IS NULL OR min_age <= %(max_age)s::int)
        ORDER BY created_at DESC
        LIMIT 500
        """

        params = {
            "type": opportunity_type.value if opportunity_type else None,
            "country": country_code.upper() if country_code else None,
            "min_age": min_age,
            "max_age": max_age,
        }

        with psycopg.connect(self.dsn, row_factory=dict_row) as conn:
            with conn.cursor() as cur:
                cur.execute(query, params)
                rows = cur.fetchall()

        return [self._row_to_opportunity(row) for row in rows]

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
                cur.execute("SELECT DISTINCT opportunity_type FROM opportunities WHERE active_status = TRUE")
                types = sorted(
                    [
                        row["opportunity_type"]
                        for row in cur.fetchall()
                        if row.get("opportunity_type")
                    ]
                )

                cur.execute("SELECT DISTINCT country_code FROM opportunities WHERE active_status = TRUE")
                countries = sorted(
                    [
                        row["country_code"]
                        for row in cur.fetchall()
                        if row.get("country_code")
                    ]
                )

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

        return Opportunity(
            id=row["id"],
            title=row["title"],
            summary=row["summary"],
            source_url=row["source_url"],
            opportunity_type=parsed_type,
            country_code=(row.get("country_code") or "ZZ")[:2],
            city=row.get("city"),
            min_age=row.get("min_age"),
            max_age=row.get("max_age"),
            deadline_at=row.get("application_deadline_at"),
            quality_score=float(row.get("quality_score") or 0.0),
        )
