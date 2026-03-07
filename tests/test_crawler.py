from __future__ import annotations

import httpx

from eumyo_api.ingestion.crawler import (
    crawl_source,
    extract_candidate_links,
    extract_candidate_links_from_response,
    normalize_source_url,
)
from eumyo_api.ingestion.default_sources import DEFAULT_SOURCE_REGISTRY
from eumyo_api.ingestion.source_registry import SourceConfig


def test_normalize_source_url_rejects_invalid_scheme() -> None:
    try:
        normalize_source_url("ftp://example.org")
    except ValueError as exc:
        assert "Unsupported scheme" in str(exc)
    else:
        raise AssertionError("Expected ValueError for unsupported scheme")


def test_extract_candidate_links_dedupes_and_resolves_relative_paths() -> None:
    html = """
    <html>
      <body>
        <a href="/opportunities/1">One</a>
        <a href="/opportunities/1">One Again</a>
        <a href="https://other.example/opportunities/2">Two</a>
      </body>
    </html>
    """

    links = extract_candidate_links("https://source.example", html)

    assert links == [
        "https://source.example/opportunities/1",
        "https://other.example/opportunities/2",
    ]


def test_crawl_source_collects_links_and_checksum() -> None:
    html = '<a href="/a">A</a><a href="/b">B</a>'

    def fetcher(url: str) -> httpx.Response:
        request = httpx.Request("GET", url)
        return httpx.Response(status_code=200, text=html, request=request)

    result = crawl_source("https://source.example", fetcher=fetcher)

    assert result.source_url == "https://source.example"
    assert result.http_status == 200
    assert len(result.checksum) == 64
    assert result.discovered_links == [
        "https://source.example/a",
        "https://source.example/b",
    ]


def test_extract_candidate_links_from_sitemap_xml() -> None:
    xml = """
    <urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
      <url><loc>https://source.example/2026/program-one/</loc></url>
      <url><loc>https://source.example/2026/program-two/</loc></url>
    </urlset>
    """

    links = extract_candidate_links_from_response(
        "https://source.example/post-sitemap.xml",
        xml,
        "text/xml",
    )

    assert links == [
        "https://source.example/2026/program-one",
        "https://source.example/2026/program-two",
    ]


def test_extract_candidate_links_applies_source_allow_and_deny_rules() -> None:
    html = """
    <html>
      <body>
        <a href="/2026/program-opportunity">Good</a>
        <a href="/category/stem">Category</a>
        <a href="https://other.example/2026/foreign">Foreign</a>
      </body>
    </html>
    """
    source_config = SourceConfig.model_validate(
        {
            "key": "test-source",
            "name": "Test Source",
            "homepage_url": "https://source.example",
            "allow_domains": ["source.example"],
            "allow_url_patterns": [r"/2026/"],
            "deny_url_patterns": [r"/category/"],
        }
    )

    links = extract_candidate_links("https://source.example", html, source_config=source_config)

    assert links == ["https://source.example/2026/program-opportunity"]


def test_default_opportunities_corners_policy_blocks_guide_pages() -> None:
    html = """
    <html>
      <body>
        <a href="/scholarship-essay-format">Essay Guide</a>
        <a href="/2026/global-youth-hackathon-spain">Opportunity</a>
      </body>
    </html>
    """
    source_config = DEFAULT_SOURCE_REGISTRY.match_for_url("https://opportunitiescorners.com")
    assert source_config is not None

    links = extract_candidate_links("https://opportunitiescorners.com", html, source_config=source_config)

    assert links == ["https://opportunitiescorners.com/2026/global-youth-hackathon-spain"]


def test_default_opportunities_corners_policy_allows_flat_post_slugs_with_opportunity_keywords() -> None:
    source_config = DEFAULT_SOURCE_REGISTRY.match_for_url("https://opportunitiescorners.com")
    assert source_config is not None

    assert source_config.allows_url("https://opportunitiescorners.com/world-energy-congress-2024") is True
    assert source_config.allows_url("https://opportunitiescorners.com/wmo-internship") is True
    assert source_config.allows_url("https://opportunitiescorners.com/scholarship-essay-format") is False
