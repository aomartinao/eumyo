from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Optional

from pydantic import BaseModel, Field, HttpUrl


class OpportunityType(StrEnum):
    HACKATHON = "hackathon"
    MENTORING = "mentoring"
    GRANT = "grant"
    COMPETITION = "competition"
    COURSE = "course"
    CONFERENCE = "conference"
    PROGRAM = "program"
    FELLOWSHIP = "fellowship"
    OTHER = "other"


class Opportunity(BaseModel):
    id: str
    title: str
    summary: str
    source_url: HttpUrl
    opportunity_type: OpportunityType
    country_code: str = Field(min_length=2, max_length=2)
    city: Optional[str] = None
    latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    longitude: Optional[float] = Field(default=None, ge=-180, le=180)
    min_age: Optional[int] = Field(default=None, ge=0)
    max_age: Optional[int] = Field(default=None, le=120)
    deadline_at: Optional[datetime] = None
    quality_score: float = Field(ge=0, le=1)
