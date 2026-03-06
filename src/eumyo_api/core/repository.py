from __future__ import annotations

import os
from typing import Iterable, Protocol

from eumyo_api.core.models import Opportunity, OpportunityType
from eumyo_api.core.postgres_repository import PostgresRepository

SEED_OPPORTUNITIES: list[Opportunity] = [
    Opportunity(
        id="opp-001",
        title="European Youth Tech Hack 2026",
        summary="Pan-European student hackathon focused on climate tech prototypes.",
        source_url="https://example.org/hackathon",
        opportunity_type=OpportunityType.HACKATHON,
        country_code="DE",
        city="Berlin",
        latitude=52.52,
        longitude=13.405,
        min_age=16,
        max_age=26,
        quality_score=0.91,
    ),
    Opportunity(
        id="opp-002",
        title="STEM Innovators Mentoring Cohort",
        summary="Mentoring program connecting young founders with research mentors.",
        source_url="https://example.org/mentoring",
        opportunity_type=OpportunityType.MENTORING,
        country_code="CZ",
        city="Prague",
        latitude=50.0755,
        longitude=14.4378,
        min_age=15,
        max_age=30,
        quality_score=0.88,
    ),
]


class OpportunityRepository(Protocol):
    def list_opportunities(
        self,
        opportunity_type: OpportunityType | None = None,
        country_code: str | None = None,
        min_age: int | None = None,
        max_age: int | None = None,
    ) -> list[Opportunity]: ...

    def get_opportunity(self, opportunity_id: str) -> Opportunity | None: ...

    def list_available_filters(self) -> dict[str, list[str]]: ...


class InMemoryRepository:
    def list_opportunities(
        self,
        opportunity_type: OpportunityType | None = None,
        country_code: str | None = None,
        min_age: int | None = None,
        max_age: int | None = None,
    ) -> list[Opportunity]:
        items: Iterable[Opportunity] = SEED_OPPORTUNITIES

        if opportunity_type is not None:
            items = (item for item in items if item.opportunity_type == opportunity_type)

        if country_code is not None:
            normalized = country_code.upper()
            items = (item for item in items if item.country_code.upper() == normalized)

        if min_age is not None:
            items = (item for item in items if item.max_age is None or item.max_age >= min_age)

        if max_age is not None:
            items = (item for item in items if item.min_age is None or item.min_age <= max_age)

        return list(items)

    def get_opportunity(self, opportunity_id: str) -> Opportunity | None:
        for item in SEED_OPPORTUNITIES:
            if item.id == opportunity_id:
                return item
        return None

    def list_available_filters(self) -> dict[str, list[str]]:
        types = sorted({item.opportunity_type.value for item in SEED_OPPORTUNITIES})
        countries = sorted({item.country_code for item in SEED_OPPORTUNITIES})
        return {
            "types": types,
            "countries": countries,
        }


def _is_postgres_enabled() -> bool:
    value = os.getenv("EUMYO_USE_POSTGRES", "0").strip().lower()
    return value in {"1", "true", "yes", "on"}


def _get_repository() -> OpportunityRepository:
    if _is_postgres_enabled():
        dsn = os.getenv("DATABASE_URL")
        if dsn:
            return PostgresRepository(dsn=dsn)

    return InMemoryRepository()


def list_opportunities(
    opportunity_type: OpportunityType | None = None,
    country_code: str | None = None,
    min_age: int | None = None,
    max_age: int | None = None,
) -> list[Opportunity]:
    repository = _get_repository()
    return repository.list_opportunities(
        opportunity_type=opportunity_type,
        country_code=country_code,
        min_age=min_age,
        max_age=max_age,
    )


def get_opportunity(opportunity_id: str) -> Opportunity | None:
    repository = _get_repository()
    return repository.get_opportunity(opportunity_id)


def list_available_filters() -> dict[str, list[str]]:
    repository = _get_repository()
    return repository.list_available_filters()
