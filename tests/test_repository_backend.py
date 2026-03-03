from __future__ import annotations

from eumyo_api.core.repository import list_available_filters, list_opportunities


def test_in_memory_backend_is_default() -> None:
    items = list_opportunities()
    assert len(items) >= 2


def test_filter_listing_returns_expected_seed_values() -> None:
    filters = list_available_filters()
    assert "hackathon" in filters["types"]
    assert "DE" in filters["countries"]
