from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class ExtractedOpportunity(BaseModel):
    title: str | None = None
    summary: str | None = None
    opportunity_type: str | None = None
    country: str | None = None
    city: str | None = None
    deadline_at: datetime | None = None
    min_age: int | None = None
    max_age: int | None = None
