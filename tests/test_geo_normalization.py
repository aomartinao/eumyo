from __future__ import annotations

from eumyo_api.geo.normalization import normalize_coordinates, normalize_country_code, normalize_geo_point


def test_normalize_country_code_supports_aliases() -> None:
    assert normalize_country_code("czech republic") == "CZ"
    assert normalize_country_code("de") == "DE"
    assert normalize_country_code("Unknownland") is None


def test_normalize_coordinates_rejects_invalid_ranges() -> None:
    assert normalize_coordinates(100.0, 14.4) == (None, None)
    assert normalize_coordinates(50.1, 190.0) == (None, None)


def test_normalize_geo_point_happy_path() -> None:
    point = normalize_geo_point(
        country="Czechia",
        city="  prague  ",
        latitude=50.087465123,
        longitude=14.421253912,
    )

    assert point.country_code == "CZ"
    assert point.city == "Prague"
    assert point.latitude == 50.087465
    assert point.longitude == 14.421254
