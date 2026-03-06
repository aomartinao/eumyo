from __future__ import annotations

from collections import Counter

from eumyo_api.core.models import Opportunity
from eumyo_api.core.repository import list_opportunities


def search_opportunities(
    query: str | None = None,
    country_code: str | None = None,
    opportunity_type: str | None = None,
) -> list[Opportunity]:
    items = list_opportunities(country_code=country_code)

    if opportunity_type is not None:
        wanted = opportunity_type.lower().strip()
        items = [item for item in items if item.opportunity_type.value == wanted]

    if query is None or not query.strip():
        return items

    needle = query.lower().strip()

    return [
        item
        for item in items
        if needle in item.title.lower() or needle in item.summary.lower()
    ]


def build_facets(items: list[Opportunity]) -> dict[str, dict[str, int]]:
    by_type = Counter(item.opportunity_type.value for item in items)
    by_country = Counter(item.country_code for item in items if item.country_code != "ZZ")

    return {
        "type": dict(sorted(by_type.items())),
        "country": dict(sorted(by_country.items())),
    }
