from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from eumyo_api.core.models import Opportunity, OpportunityType
from eumyo_api.core.repository import get_opportunity, list_available_filters, list_opportunities
from eumyo_api.core.search import build_facets, search_opportunities

router = APIRouter(prefix="/api/v1", tags=["opportunities"])


class OpportunityListResponse(BaseModel):
    items: list[Opportunity]
    total: int
    limit: int
    offset: int


class OpportunityFiltersResponse(BaseModel):
    types: list[str]
    countries: list[str]


class OpportunitySearchResponse(BaseModel):
    items: list[Opportunity]
    total: int
    facets: dict[str, dict[str, int]]


@router.get("/opportunities", response_model=OpportunityListResponse)
def read_opportunities(
    opportunity_type: OpportunityType | None = Query(default=None, alias="type"),
    country_code: str | None = Query(default=None, alias="country"),
    min_age: int | None = Query(default=None, ge=0),
    max_age: int | None = Query(default=None, le=120),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> OpportunityListResponse:
    opportunities = list_opportunities(
        opportunity_type=opportunity_type,
        country_code=country_code,
        min_age=min_age,
        max_age=max_age,
    )
    sliced = opportunities[offset : offset + limit]
    return OpportunityListResponse(
        items=sliced,
        total=len(opportunities),
        limit=limit,
        offset=offset,
    )


@router.get("/opportunities/filters", response_model=OpportunityFiltersResponse)
def read_opportunity_filters() -> OpportunityFiltersResponse:
    filters = list_available_filters()
    return OpportunityFiltersResponse(**filters)


@router.get("/opportunities/search", response_model=OpportunitySearchResponse)
def search_opportunities_route(
    q: str | None = Query(default=None),
    country_code: str | None = Query(default=None, alias="country"),
    opportunity_type: str | None = Query(default=None, alias="type"),
) -> OpportunitySearchResponse:
    results = search_opportunities(
        query=q,
        country_code=country_code,
        opportunity_type=opportunity_type,
    )

    return OpportunitySearchResponse(
        items=results,
        total=len(results),
        facets=build_facets(results),
    )


@router.get("/opportunities/{opportunity_id}", response_model=Opportunity)
def read_opportunity(opportunity_id: str) -> Opportunity:
    opportunity = get_opportunity(opportunity_id)
    if opportunity is None:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    return opportunity
