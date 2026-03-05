from __future__ import annotations

import re
from datetime import datetime
from html.parser import HTMLParser

from eumyo_api.extraction.schema import ExtractedOpportunity
from eumyo_api.geo.normalization import normalize_country_code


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

CITY_HINTS: tuple[tuple[re.Pattern[str], str, str], ...] = (
    (re.compile(r"\blondon\b", re.IGNORECASE), "London", "GB"),
    (re.compile(r"\bparis\b", re.IGNORECASE), "Paris", "FR"),
    (re.compile(r"\bmadrid\b", re.IGNORECASE), "Madrid", "ES"),
    (re.compile(r"\bbarcelona\b", re.IGNORECASE), "Barcelona", "ES"),
    (re.compile(r"\bberlin\b", re.IGNORECASE), "Berlin", "DE"),
    (re.compile(r"\bprague|praha\b", re.IGNORECASE), "Prague", "CZ"),
    (re.compile(r"\bvienna\b", re.IGNORECASE), "Vienna", "AT"),
    (re.compile(r"\brome\b", re.IGNORECASE), "Rome", "IT"),
    (re.compile(r"\bamsterdam\b", re.IGNORECASE), "Amsterdam", "NL"),
    (re.compile(r"\bbrussels\b", re.IGNORECASE), "Brussels", "BE"),
    (re.compile(r"\breykjavik\b", re.IGNORECASE), "Reykjavik", "IS"),
    (re.compile(r"\bsingapore\b", re.IGNORECASE), "Singapore", "SG"),
    (re.compile(r"\bbangkok\b", re.IGNORECASE), "Bangkok", "TH"),
    (re.compile(r"\bkuala lumpur\b", re.IGNORECASE), "Kuala Lumpur", "MY"),
    (re.compile(r"\bseoul\b", re.IGNORECASE), "Seoul", "KR"),
    (re.compile(r"\btokyo\b", re.IGNORECASE), "Tokyo", "JP"),
    (re.compile(r"\bnew york\b", re.IGNORECASE), "New York", "US"),
    (re.compile(r"\bwashington\b", re.IGNORECASE), "Washington", "US"),
    (re.compile(r"\bdubai\b", re.IGNORECASE), "Dubai", "AE"),
)

COUNTRY_HINTS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\biceland\b", re.IGNORECASE), "IS"),
    (re.compile(r"\bireland\b", re.IGNORECASE), "IE"),
    (re.compile(r"\bunited kingdom|\buk\b|\bengland\b", re.IGNORECASE), "GB"),
    (re.compile(r"\bnetherlands|holland|dutch\b", re.IGNORECASE), "NL"),
    (re.compile(r"\bgermany|deutschland\b", re.IGNORECASE), "DE"),
    (re.compile(r"\bczechia|czech republic\b", re.IGNORECASE), "CZ"),
    (re.compile(r"\bfrance|french\b", re.IGNORECASE), "FR"),
    (re.compile(r"\bspain|spanish\b", re.IGNORECASE), "ES"),
    (re.compile(r"\bitaly|italian\b", re.IGNORECASE), "IT"),
    (re.compile(r"\baustria\b", re.IGNORECASE), "AT"),
    (re.compile(r"\bpoland|polish\b", re.IGNORECASE), "PL"),
    (re.compile(r"\bhungary|hungarian\b", re.IGNORECASE), "HU"),
    (re.compile(r"\bslovakia|slovak\b", re.IGNORECASE), "SK"),
    (re.compile(r"\bromania|romanian\b", re.IGNORECASE), "RO"),
    (re.compile(r"\bbulgaria|bulgarian\b", re.IGNORECASE), "BG"),
    (re.compile(r"\bserbia|serbian\b", re.IGNORECASE), "RS"),
    (re.compile(r"\bukraine|ukrainian\b", re.IGNORECASE), "UA"),
    (re.compile(r"\bswitzerland|swiss\b", re.IGNORECASE), "CH"),
    (re.compile(r"\bfinland|finnish\b", re.IGNORECASE), "FI"),
    (re.compile(r"\bsweden|swedish\b", re.IGNORECASE), "SE"),
    (re.compile(r"\bnorway|norwegian\b", re.IGNORECASE), "NO"),
    (re.compile(r"\bdenmark|danish\b", re.IGNORECASE), "DK"),
    (re.compile(r"\bestonia\b", re.IGNORECASE), "EE"),
    (re.compile(r"\blatvia\b", re.IGNORECASE), "LV"),
    (re.compile(r"\blithuania\b", re.IGNORECASE), "LT"),
    (re.compile(r"\bslovenia\b", re.IGNORECASE), "SI"),
    (re.compile(r"\bcroatia\b", re.IGNORECASE), "HR"),
    (re.compile(r"\bsingapore\b", re.IGNORECASE), "SG"),
    (re.compile(r"\bthailand\b", re.IGNORECASE), "TH"),
    (re.compile(r"\bmalaysia\b", re.IGNORECASE), "MY"),
    (re.compile(r"\bjapan|japanese\b", re.IGNORECASE), "JP"),
    (re.compile(r"\bsouth korea|korea\b", re.IGNORECASE), "KR"),
    (re.compile(r"\bunited states|\busa\b|\bu\.s\.\b|\bamerica\b", re.IGNORECASE), "US"),
    (re.compile(r"\bcanada\b", re.IGNORECASE), "CA"),
    (re.compile(r"\baustralia\b", re.IGNORECASE), "AU"),
    (re.compile(r"\buae|united arab emirates\b", re.IGNORECASE), "AE"),
)

IN_LOCATION_PATTERN = re.compile(r"\bin\s+([A-Za-z][A-Za-z\s\-.']{2,48})")

CITY_NAME_TO_COUNTRY: dict[str, tuple[str, str]] = {
    "london": ("London", "GB"),
    "paris": ("Paris", "FR"),
    "madrid": ("Madrid", "ES"),
    "barcelona": ("Barcelona", "ES"),
    "berlin": ("Berlin", "DE"),
    "prague": ("Prague", "CZ"),
    "praha": ("Prague", "CZ"),
    "vienna": ("Vienna", "AT"),
    "rome": ("Rome", "IT"),
    "amsterdam": ("Amsterdam", "NL"),
    "brussels": ("Brussels", "BE"),
    "reykjavik": ("Reykjavik", "IS"),
    "singapore": ("Singapore", "SG"),
    "bangkok": ("Bangkok", "TH"),
    "kuala lumpur": ("Kuala Lumpur", "MY"),
    "seoul": ("Seoul", "KR"),
    "tokyo": ("Tokyo", "JP"),
    "new york": ("New York", "US"),
    "washington": ("Washington", "US"),
    "dubai": ("Dubai", "AE"),
    "abu dhabi": ("Abu Dhabi", "AE"),
}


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
    title_text = title or ""
    summary_text = summary or ""

    for pattern, city, country in CITY_HINTS:
        if pattern.search(title_text):
            return city, country
    for pattern, country in COUNTRY_HINTS:
        if pattern.search(title_text):
            return None, country

    for pattern, city, country in CITY_HINTS:
        if pattern.search(summary_text):
            return city, country
    for pattern, country in COUNTRY_HINTS:
        if pattern.search(summary_text):
            return None, country

    for match in IN_LOCATION_PATTERN.finditer(title_text):
        candidate = _normalize_location_phrase(match.group(1))
        if not candidate:
            continue

        city_hit = CITY_NAME_TO_COUNTRY.get(candidate.lower())
        if city_hit is not None:
            city, country = city_hit
            return city, country

        country = normalize_country_code(candidate)
        if country is not None:
            return None, country

    return None, None


def _normalize_location_phrase(text: str) -> str:
    cleaned = text.split("(", 1)[0]
    cleaned = cleaned.split("|", 1)[0]
    cleaned = cleaned.split(".", 1)[0]
    cleaned = cleaned.split("  ", 1)[0]
    cleaned = cleaned.strip(" ,;:-")
    return " ".join(cleaned.split())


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
