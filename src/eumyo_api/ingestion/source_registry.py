from __future__ import annotations

import re
from enum import StrEnum
from urllib.parse import urlparse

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
    allow_url_patterns: list[str] = Field(default_factory=list)
    deny_url_patterns: list[str] = Field(default_factory=list)
    deny_title_patterns: list[str] = Field(default_factory=list)
    required_any_keywords: list[str] = Field(default_factory=list)
    notes: str | None = None

    def matches_source_url(self, url: str) -> bool:
        hostname = (urlparse(url).hostname or "").lower()
        if not hostname:
            return False

        allowed_hosts = {domain.lower() for domain in self.allow_domains}
        homepage_host = (urlparse(str(self.homepage_url)).hostname or "").lower()
        if homepage_host:
            allowed_hosts.add(homepage_host)

        return any(hostname == domain or hostname.endswith(f".{domain}") for domain in allowed_hosts)

    def allows_url(self, url: str) -> bool:
        if not self.matches_source_url(url):
            return False

        if self.deny_url_patterns and _matches_any_pattern(url, self.deny_url_patterns):
            return False

        if self.allow_url_patterns and not _matches_any_pattern(url, self.allow_url_patterns):
            return False

        return True

    def blocks_title(self, title: str | None) -> bool:
        if title is None or not title.strip() or not self.deny_title_patterns:
            return False
        return _matches_any_pattern(title, self.deny_title_patterns)

    def matches_keyword_signal(self, *texts: str | None) -> bool:
        if not self.required_any_keywords:
            return True

        haystack = " ".join(text for text in texts if text).lower()
        return any(keyword.lower() in haystack for keyword in self.required_any_keywords)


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

    def match_for_url(self, url: str) -> SourceConfig | None:
        for source in self.sources:
            if source.matches_source_url(url):
                return source
        return None


def _matches_any_pattern(value: str, patterns: list[str]) -> bool:
    return any(re.search(pattern, value, re.IGNORECASE) for pattern in patterns)
