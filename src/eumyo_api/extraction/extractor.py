from __future__ import annotations

import re
from datetime import datetime
from html.parser import HTMLParser

from eumyo_api.extraction.schema import ExtractedOpportunity
from eumyo_api.geo.resolution import infer_location_from_text


TYPE_KEYWORDS: dict[str, tuple[str, ...]] = {
    "hackathon": ("hackathon", "buildathon"),
    "mentoring": ("mentor", "mentoring"),
    "grant": ("grant", "funding"),
    "competition": ("competition", "contest"),
    "course": ("course", "training", "bootcamp"),
    "conference": ("conference", "summit"),
    "fellowship": ("fellowship",),
}

DEADLINE_PATTERNS = (
    re.compile(r"deadline\s*[:\-]\s*(\d{4}-\d{2}-\d{2})", re.IGNORECASE),
    re.compile(r"apply by\s*(\d{4}-\d{2}-\d{2})", re.IGNORECASE),
)

AGE_RANGE_PATTERNS = (
    re.compile(r"(?:age|ages|aged)\s*(\d{1,2})\s*[-–]\s*(\d{1,2})", re.IGNORECASE),
    re.compile(r"(\d{1,2})\s*[-–]\s*(\d{1,2})\s*(?:years|yrs|yo)", re.IGNORECASE),
)


class _TextParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.in_title = False
        self._ignore_depth = 0
        self.title_chunks: list[str] = []
        self.text_chunks: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "title":
            self.in_title = True
        if tag in {"script", "style"}:
            self._ignore_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False
        if tag in {"script", "style"} and self._ignore_depth > 0:
            self._ignore_depth -= 1

    def handle_data(self, data: str) -> None:
        if self._ignore_depth > 0:
            return
        text = " ".join(data.split())
        if not text:
            return

        if self.in_title:
            self.title_chunks.append(text)
        self.text_chunks.append(text)


def _classify_opportunity_type(full_text: str) -> str | None:
    lowered = full_text.lower()
    for opportunity_type, keywords in TYPE_KEYWORDS.items():
        if any(keyword in lowered for keyword in keywords):
            return opportunity_type
    return None


def _extract_deadline(full_text: str) -> datetime | None:
    for pattern in DEADLINE_PATTERNS:
        match = pattern.search(full_text)
        if match:
            return datetime.fromisoformat(match.group(1))
    return None


def _extract_age_range(full_text: str) -> tuple[int | None, int | None]:
    for pattern in AGE_RANGE_PATTERNS:
        match = pattern.search(full_text)
        if not match:
            continue

        min_age = int(match.group(1))
        max_age = int(match.group(2))
        if min_age > max_age:
            return max_age, min_age
        return min_age, max_age
    return None, None


def _extract_location(title: str | None, summary: str | None) -> tuple[str | None, str | None]:
    resolved = infer_location_from_text(title=title, summary=summary)
    return resolved.city, resolved.country_code


def extract_opportunity_from_html(html: str) -> ExtractedOpportunity:
    parser = _TextParser()
    parser.feed(html)

    full_text = " ".join(parser.text_chunks)
    title = " ".join(parser.title_chunks).strip() or None

    summary = None
    if parser.text_chunks:
        summary = " ".join(parser.text_chunks[:3]).strip()

    min_age, max_age = _extract_age_range(full_text)
    city, country = _extract_location(title=title, summary=summary)

    return ExtractedOpportunity(
        title=title,
        summary=summary,
        opportunity_type=_classify_opportunity_type(full_text),
        country=country,
        city=city,
        deadline_at=_extract_deadline(full_text),
        min_age=min_age,
        max_age=max_age,
    )
