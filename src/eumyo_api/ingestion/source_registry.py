from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field, HttpUrl


class CrawlMode(StrEnum):
    STATIC = "static"
    JAVASCRIPT = "javascript"


class SourceConfig(BaseModel):
    key: str = Field(min_length=3, max_length=64)
    name: str = Field(min_length=3, max_length=140)
    homepage_url: HttpUrl
    language_code: str | None = Field(default=None, min_length=2, max_length=10)
    country_code: str | None = Field(default=None, min_length=2, max_length=2)
    crawl_mode: CrawlMode = CrawlMode.STATIC
    crawl_cadence_hours: int = Field(default=24, ge=1, le=168)
    start_urls: list[HttpUrl] = Field(default_factory=list)
    allow_domains: list[str] = Field(default_factory=list)
    deny_url_patterns: list[str] = Field(default_factory=list)
    notes: str | None = None


class SourceRegistry(BaseModel):
    version: int = Field(default=1, ge=1)
    sources: list[SourceConfig]

    def keys(self) -> set[str]:
        return {source.key for source in self.sources}

    def validate_unique_keys(self) -> None:
        keys = [source.key for source in self.sources]
        duplicates = {key for key in keys if keys.count(key) > 1}
        if duplicates:
            joined = ", ".join(sorted(duplicates))
            raise ValueError(f"Duplicate source keys: {joined}")

    def get(self, key: str) -> SourceConfig | None:
        for source in self.sources:
            if source.key == key:
                return source
        return None
