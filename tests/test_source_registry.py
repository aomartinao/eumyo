from __future__ import annotations

from eumyo_api.ingestion.source_registry import SourceRegistry


def test_registry_lookup() -> None:
    registry = SourceRegistry.model_validate(
        {
            "version": 1,
            "sources": [
                {
                    "key": "eu-youth-hacks",
                    "name": "EU Youth Hacks",
                    "homepage_url": "https://example.org",
                    "crawl_mode": "static",
                    "crawl_cadence_hours": 24,
                }
            ],
        }
    )

    source = registry.get("eu-youth-hacks")
    assert source is not None
    assert source.name == "EU Youth Hacks"


def test_registry_rejects_duplicate_keys() -> None:
    registry = SourceRegistry.model_validate(
        {
            "version": 1,
            "sources": [
                {
                    "key": "dup-source",
                    "name": "Source A",
                    "homepage_url": "https://a.example",
                },
                {
                    "key": "dup-source",
                    "name": "Source B",
                    "homepage_url": "https://b.example",
                },
            ],
        }
    )

    try:
        registry.validate_unique_keys()
    except ValueError as exc:
        assert "Duplicate source keys" in str(exc)
    else:
        raise AssertionError("Expected duplicate key validation to fail")
