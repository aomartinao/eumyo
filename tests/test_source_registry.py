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


def test_registry_matches_url_and_applies_url_policy() -> None:
    registry = SourceRegistry.model_validate(
        {
            "version": 1,
            "sources": [
                {
                    "key": "opportunity-source",
                    "name": "Opportunity Source",
                    "homepage_url": "https://example.org",
                    "allow_domains": ["example.org"],
                    "allow_url_patterns": [r"/programs/"],
                    "deny_url_patterns": [r"/privacy"],
                }
            ],
        }
    )

    source = registry.match_for_url("https://example.org/programs/demo")
    assert source is not None
    assert source.allows_url("https://example.org/programs/demo") is True
    assert source.allows_url("https://example.org/privacy") is False
    assert source.allows_url("https://other.example/programs/demo") is False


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
