from __future__ import annotations

from dataclasses import dataclass


COUNTRY_ALIASES: dict[str, str] = {
    "czech republic": "CZ",
    "czechia": "CZ",
    "germany": "DE",
    "deutschland": "DE",
    "france": "FR",
    "spain": "ES",
    "italy": "IT",
    "poland": "PL",
    "netherlands": "NL",
    "belgium": "BE",
    "austria": "AT",
    "slovakia": "SK",
    "hungary": "HU",
}


@dataclass(frozen=True)
class GeoPoint:
    country_code: str | None
    city: str | None
    latitude: float | None
    longitude: float | None


def normalize_country_code(value: str | None) -> str | None:
    if value is None:
        return None

    raw = value.strip()
    if not raw:
        return None

    if len(raw) == 2 and raw.isalpha():
        return raw.upper()

    normalized = COUNTRY_ALIASES.get(raw.lower())
    if normalized:
        return normalized

    return None


def normalize_city(value: str | None) -> str | None:
    if value is None:
        return None

    text = " ".join(value.split())
    if not text:
        return None

    return text.title()


def normalize_coordinates(
    latitude: float | None,
    longitude: float | None,
    precision: int = 6,
) -> tuple[float | None, float | None]:
    if latitude is None or longitude is None:
        return None, None

    if latitude < -90 or latitude > 90:
        return None, None

    if longitude < -180 or longitude > 180:
        return None, None

    return round(latitude, precision), round(longitude, precision)


def normalize_geo_point(
    country: str | None,
    city: str | None,
    latitude: float | None,
    longitude: float | None,
) -> GeoPoint:
    norm_lat, norm_lon = normalize_coordinates(latitude, longitude)

    return GeoPoint(
        country_code=normalize_country_code(country),
        city=normalize_city(city),
        latitude=norm_lat,
        longitude=norm_lon,
    )
