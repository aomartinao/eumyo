from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from eumyo_api.core.models import Opportunity, OpportunityType
from eumyo_api.core.repository import get_opportunity, list_opportunities

router = APIRouter(prefix="/api/v1", tags=["opportunities"])


@router.get("/opportunities", response_model=list[Opportunity])
def read_opportunities(
    opportunity_type: OpportunityType | None = Query(default=None, alias="type"),
    country_code: str | None = Query(default=None, alias="country"),
    min_age: int | None = Query(default=None, ge=0),
    max_age: int | None = Query(default=None, le=120),
    limit: int = Query(default=50, ge=1, le=200),
) -> list[Opportunity]:
    opportunities = list_opportunities(
        opportunity_type=opportunity_type,
        country_code=country_code,
        min_age=min_age,
        max_age=max_age,
    )
    return opportunities[:limit]


@router.get("/opportunities/{opportunity_id}", response_model=Opportunity)
def read_opportunity(opportunity_id: str) -> Opportunity:
    opportunity = get_opportunity(opportunity_id)
    if opportunity is None:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    return opportunity
