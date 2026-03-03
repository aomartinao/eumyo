from __future__ import annotations

import httpx

from eumyo_api.ingestion.crawler import crawl_source, extract_candidate_links, normalize_source_url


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
