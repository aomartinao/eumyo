from __future__ import annotations

from eumyo_api.geo.resolution import infer_location_from_text, resolve_opportunity_location


def test_infer_location_from_title_returns_country_coordinates() -> None:
    resolved = infer_location_from_text(
        title="CRG Research Training Program 2026 in Spain (Fully Funded)",
        summary="Research training for young scientists.",
    )

    assert resolved.country_code == "ES"
    assert resolved.city is None
    assert resolved.latitude == 40.4168
    assert resolved.longitude == -3.7038



def test_resolve_location_overrides_source_default_with_actual_opportunity_location() -> None:
    resolved = resolve_opportunity_location(
        title="Iceland Writers Retreat Program 2026 (Fully Funded)",
        summary="International retreat for early-career writers.",
        country_code="EU",
        city="Brussels",
        latitude=50.08,
        longitude=12.5,
    )

    assert resolved.country_code == "IS"
    assert resolved.city is None
    assert resolved.latitude == 64.1466
    assert resolved.longitude == -21.9426



def test_resolve_location_preserves_stored_location_without_stronger_text_signal() -> None:
    resolved = resolve_opportunity_location(
        title="Youth Policy Fellowship 2026",
        summary="A Brussels-based fellowship for European policy students.",
        country_code="BE",
        city="Brussels",
        latitude=None,
        longitude=None,
    )

    assert resolved.country_code == "BE"
    assert resolved.city == "Brussels"
    assert resolved.latitude == 50.8503
    assert resolved.longitude == 4.3517
