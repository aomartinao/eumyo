from __future__ import annotations

import re
from dataclasses import dataclass

from eumyo_api.geo.normalization import normalize_city, normalize_coordinates, normalize_country_code


@dataclass(frozen=True)
class ResolvedLocation:
    country_code: str | None
    city: str | None
    latitude: float | None
    longitude: float | None
    source: str


COUNTRY_COORDINATES: dict[str, tuple[float, float]] = {
    "EU": (50.08, 12.5),
    "IE": (53.3498, -6.2603),
    "GB": (51.5074, -0.1278),
    "PT": (38.7223, -9.1393),
    "DE": (52.52, 13.405),
    "CZ": (50.0755, 14.4378),
    "NL": (52.3676, 4.9041),
    "FR": (48.8566, 2.3522),
    "ES": (40.4168, -3.7038),
    "IT": (41.9028, 12.4964),
    "PL": (52.2297, 21.0122),
    "BE": (50.8503, 4.3517),
    "AT": (48.2082, 16.3738),
    "SK": (48.1486, 17.1077),
    "HU": (47.4979, 19.0402),
    "CH": (46.948, 7.4474),
    "DK": (55.6761, 12.5683),
    "NO": (59.9139, 10.7522),
    "SE": (59.3293, 18.0686),
    "FI": (60.1699, 24.9384),
    "EE": (59.437, 24.7536),
    "LV": (56.9496, 24.1052),
    "LT": (54.6872, 25.2797),
    "SI": (46.0569, 14.5058),
    "HR": (45.815, 15.9819),
    "RO": (44.4268, 26.1025),
    "BG": (42.6977, 23.3219),
    "RS": (44.7866, 20.4489),
    "UA": (50.4501, 30.5234),
    "MD": (47.0105, 28.8638),
    "US": (38.9072, -77.0369),
    "CA": (45.4215, -75.6972),
    "CN": (39.9042, 116.4074),
    "HK": (22.3193, 114.1694),
    "SG": (1.3521, 103.8198),
    "TH": (13.7563, 100.5018),
    "MY": (3.139, 101.6869),
    "JP": (35.6762, 139.6503),
    "KR": (37.5665, 126.978),
    "AU": (-35.2809, 149.13),
    "AE": (24.4539, 54.3773),
    "IS": (64.1466, -21.9426),
}

CITY_TO_LOCATION: dict[str, tuple[str, str, float, float]] = {
    "london": ("London", "GB", 51.5074, -0.1278),
    "paris": ("Paris", "FR", 48.8566, 2.3522),
    "madrid": ("Madrid", "ES", 40.4168, -3.7038),
    "barcelona": ("Barcelona", "ES", 41.3874, 2.1686),
    "berlin": ("Berlin", "DE", 52.52, 13.405),
    "prague": ("Prague", "CZ", 50.0755, 14.4378),
    "praha": ("Prague", "CZ", 50.0755, 14.4378),
    "vienna": ("Vienna", "AT", 48.2082, 16.3738),
    "rome": ("Rome", "IT", 41.9028, 12.4964),
    "amsterdam": ("Amsterdam", "NL", 52.3676, 4.9041),
    "brussels": ("Brussels", "BE", 50.8503, 4.3517),
    "reykjavik": ("Reykjavik", "IS", 64.1466, -21.9426),
    "singapore": ("Singapore", "SG", 1.3521, 103.8198),
    "bangkok": ("Bangkok", "TH", 13.7563, 100.5018),
    "kuala lumpur": ("Kuala Lumpur", "MY", 3.139, 101.6869),
    "seoul": ("Seoul", "KR", 37.5665, 126.978),
    "tokyo": ("Tokyo", "JP", 35.6762, 139.6503),
    "new york": ("New York", "US", 40.7128, -74.006),
    "washington": ("Washington", "US", 38.9072, -77.0369),
    "dubai": ("Dubai", "AE", 25.2048, 55.2708),
    "abu dhabi": ("Abu Dhabi", "AE", 24.4539, 54.3773),
}

CITY_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = tuple(
    (re.compile(rf"\b{re.escape(name)}\b", re.IGNORECASE), name)
    for name in CITY_TO_LOCATION
)

COUNTRY_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\biceland\b", re.IGNORECASE), "IS"),
    (re.compile(r"\bireland\b", re.IGNORECASE), "IE"),
    (re.compile(r"\bunited kingdom\b|\buk\b|\bengland\b", re.IGNORECASE), "GB"),
    (re.compile(r"\bnetherlands\b|\bholland\b|\bdutch\b", re.IGNORECASE), "NL"),
    (re.compile(r"\bgermany\b|\bdeutschland\b", re.IGNORECASE), "DE"),
    (re.compile(r"\bczechia\b|\bczech republic\b", re.IGNORECASE), "CZ"),
    (re.compile(r"\bfrance\b|\bfrench\b", re.IGNORECASE), "FR"),
    (re.compile(r"\bspain\b|\bspanish\b", re.IGNORECASE), "ES"),
    (re.compile(r"\bitaly\b|\bitalian\b", re.IGNORECASE), "IT"),
    (re.compile(r"\baustria\b", re.IGNORECASE), "AT"),
    (re.compile(r"\bpoland\b|\bpolish\b", re.IGNORECASE), "PL"),
    (re.compile(r"\bhungary\b|\bhungarian\b", re.IGNORECASE), "HU"),
    (re.compile(r"\bslovakia\b|\bslovak\b", re.IGNORECASE), "SK"),
    (re.compile(r"\bromania\b|\bromanian\b", re.IGNORECASE), "RO"),
    (re.compile(r"\bbulgaria\b|\bbulgarian\b", re.IGNORECASE), "BG"),
    (re.compile(r"\bserbia\b|\bserbian\b", re.IGNORECASE), "RS"),
    (re.compile(r"\bukraine\b|\bukrainian\b", re.IGNORECASE), "UA"),
    (re.compile(r"\bswitzerland\b|\bswiss\b", re.IGNORECASE), "CH"),
    (re.compile(r"\bfinland\b|\bfinnish\b", re.IGNORECASE), "FI"),
    (re.compile(r"\bsweden\b|\bswedish\b", re.IGNORECASE), "SE"),
    (re.compile(r"\bnorway\b|\bnorwegian\b", re.IGNORECASE), "NO"),
    (re.compile(r"\bdenmark\b|\bdanish\b", re.IGNORECASE), "DK"),
    (re.compile(r"\bestonia\b", re.IGNORECASE), "EE"),
    (re.compile(r"\blatvia\b", re.IGNORECASE), "LV"),
    (re.compile(r"\blithuania\b", re.IGNORECASE), "LT"),
    (re.compile(r"\bslovenia\b", re.IGNORECASE), "SI"),
    (re.compile(r"\bcroatia\b", re.IGNORECASE), "HR"),
    (re.compile(r"\bsingapore\b", re.IGNORECASE), "SG"),
    (re.compile(r"\bthailand\b", re.IGNORECASE), "TH"),
    (re.compile(r"\bmalaysia\b", re.IGNORECASE), "MY"),
    (re.compile(r"\bjapan\b|\bjapanese\b", re.IGNORECASE), "JP"),
    (re.compile(r"\bsouth korea\b|\bkorea\b", re.IGNORECASE), "KR"),
    (re.compile(r"\bunited states\b|\busa\b|\bu\.s\.\b|\bamerica\b", re.IGNORECASE), "US"),
    (re.compile(r"\bcanada\b", re.IGNORECASE), "CA"),
    (re.compile(r"\baustralia\b", re.IGNORECASE), "AU"),
    (re.compile(r"\bchina\b", re.IGNORECASE), "CN"),
    (re.compile(r"\bhong kong\b", re.IGNORECASE), "HK"),
    (re.compile(r"\buae\b|\bunited arab emirates\b", re.IGNORECASE), "AE"),
    (re.compile(r"\beuropean union\b", re.IGNORECASE), "EU"),
)

GENERIC_LOCATION_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\bin\s+([A-Za-z][A-Za-z\s\-.']{2,48})", re.IGNORECASE),
    re.compile(r"\blocated in\s+([A-Za-z][A-Za-z\s\-.']{2,48})", re.IGNORECASE),
    re.compile(r"\bhosted in\s+([A-Za-z][A-Za-z\s\-.']{2,48})", re.IGNORECASE),
)



def infer_location_from_text(title: str | None, summary: str | None) -> ResolvedLocation:
    for label, text in (("title", title), ("summary", summary)):
        match = _match_location_text(text)
        if match is not None:
            return ResolvedLocation(
                country_code=match.country_code,
                city=match.city,
                latitude=match.latitude,
                longitude=match.longitude,
                source=label,
            )

    return ResolvedLocation(None, None, None, None, "unresolved")



def resolve_opportunity_location(
    *,
    title: str | None,
    summary: str | None,
    country_code: str | None,
    city: str | None,
    latitude: float | None = None,
    longitude: float | None = None,
) -> ResolvedLocation:
    normalized_country = normalize_country_code(country_code)
    normalized_city = normalize_city(city)
    normalized_latitude, normalized_longitude = normalize_coordinates(latitude, longitude)

    inferred = infer_location_from_text(title=title, summary=summary)
    looks_like_source_default = (normalized_country in {"EU", "BE"}) and (normalized_city == "Brussels")

    if inferred.country_code is not None and (
        normalized_country is None
        or looks_like_source_default
        or inferred.source == "title"
        or inferred.country_code != normalized_country
    ):
        return inferred

    if normalized_city is not None:
        city_match = CITY_TO_LOCATION.get(normalized_city.lower())
        if city_match is not None:
            canonical_city, canonical_country, city_latitude, city_longitude = city_match
            return ResolvedLocation(canonical_country, canonical_city, city_latitude, city_longitude, "stored-city")

    if normalized_country is not None:
        country_coords = COUNTRY_COORDINATES.get(normalized_country)
        if country_coords is not None:
            lat_value = normalized_latitude if normalized_latitude is not None else country_coords[0]
            lng_value = normalized_longitude if normalized_longitude is not None else country_coords[1]
            return ResolvedLocation(normalized_country, normalized_city, lat_value, lng_value, "stored-country")

    if inferred.country_code is not None:
        return inferred

    return ResolvedLocation(normalized_country, normalized_city, normalized_latitude, normalized_longitude, "fallback")



def _match_location_text(text: str | None) -> ResolvedLocation | None:
    if text is None:
        return None

    for pattern, city_key in CITY_PATTERNS:
        if pattern.search(text):
            return _city_location(city_key)

    for pattern, country_code in COUNTRY_PATTERNS:
        if pattern.search(text):
            return _country_location(country_code)

    for pattern in GENERIC_LOCATION_PATTERNS:
        for raw_candidate in pattern.findall(text):
            candidate = _normalize_location_phrase(raw_candidate)
            if not candidate:
                continue

            city_location = CITY_TO_LOCATION.get(candidate.lower())
            if city_location is not None:
                return _city_location(candidate.lower())

            country = normalize_country_code(candidate)
            if country is not None:
                return _country_location(country)

    return None



def _normalize_location_phrase(text: str) -> str:
    cleaned = text.split("(", 1)[0]
    cleaned = cleaned.split("|", 1)[0]
    cleaned = cleaned.split(".", 1)[0]
    cleaned = cleaned.split("  ", 1)[0]
    cleaned = cleaned.strip(" ,;:-")
    return " ".join(cleaned.split())



def _city_location(city_key: str) -> ResolvedLocation:
    city, country_code, latitude, longitude = CITY_TO_LOCATION[city_key]
    return ResolvedLocation(country_code, city, latitude, longitude, "city")



def _country_location(country_code: str) -> ResolvedLocation:
    latitude, longitude = COUNTRY_COORDINATES[country_code]
    return ResolvedLocation(country_code, None, latitude, longitude, "country")
