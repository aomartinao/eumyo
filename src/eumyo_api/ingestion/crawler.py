from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from hashlib import sha256
from html.parser import HTMLParser
from typing import Callable
from xml.etree import ElementTree
from urllib.parse import urljoin, urlparse

import httpx

from eumyo_api.ingestion.source_registry import SourceConfig

DEFAULT_REQUEST_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}


@dataclass
class CrawlResult:
    source_url: str
    fetched_at: datetime
    http_status: int
    checksum: str
    discovered_links: list[str]


class _AnchorParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "a":
            return
        for key, value in attrs:
            if key == "href" and value:
                self.links.append(value)


def _extract_sitemap_links(xml_text: str, max_links: int) -> list[str]:
    try:
        root = ElementTree.fromstring(xml_text)
    except ElementTree.ParseError:
        return []

    namespace = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    values: list[str] = []

    for tag in ("sm:url/sm:loc", "sm:sitemap/sm:loc"):
        for node in root.findall(tag, namespace):
            if node.text and node.text.strip():
                values.append(node.text.strip().rstrip("/"))
                if len(values) >= max_links:
                    return values

    return values


def normalize_source_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError(f"Unsupported scheme in source URL: {url}")
    if not parsed.netloc:
        raise ValueError(f"Invalid source URL: {url}")
    return parsed.geturl().rstrip("/")


def extract_candidate_links(
    base_url: str,
    html: str,
    max_links: int = 100,
    source_config: SourceConfig | None = None,
) -> list[str]:
    parser = _AnchorParser()
    parser.feed(html)

    deduped: list[str] = []
    seen: set[str] = set()

    for link in parser.links:
        full = urljoin(base_url + "/", link).rstrip("/")
        parsed = urlparse(full)

        if parsed.scheme not in {"http", "https"}:
            continue

        if source_config is not None and not source_config.allows_url(full):
            continue

        if full in seen:
            continue

        seen.add(full)
        deduped.append(full)

        if len(deduped) >= max_links:
            break

    return deduped


def extract_candidate_links_from_response(
    base_url: str,
    body: str,
    content_type: str | None,
    max_links: int = 100,
    source_config: SourceConfig | None = None,
) -> list[str]:
    normalized_content_type = (content_type or "").lower()
    if "xml" in normalized_content_type or base_url.endswith(".xml"):
        raw_links = _extract_sitemap_links(body, max_links=max_links)
        if raw_links:
            filtered: list[str] = []
            seen: set[str] = set()
            for link in raw_links:
                if source_config is not None and not source_config.allows_url(link):
                    continue
                if link in seen:
                    continue
                seen.add(link)
                filtered.append(link)
                if len(filtered) >= max_links:
                    break
            return filtered

    return extract_candidate_links(base_url, body, max_links=max_links, source_config=source_config)


def crawl_source(
    source_url: str,
    fetcher: Callable[[str], httpx.Response] | None = None,
    source_config: SourceConfig | None = None,
) -> CrawlResult:
    normalized_source = normalize_source_url(source_url)

    if fetcher is None:
        with httpx.Client(timeout=20.0, follow_redirects=True) as client:
            response = client.get(normalized_source, headers=DEFAULT_REQUEST_HEADERS)
    else:
        response = fetcher(normalized_source)

    response.raise_for_status()
    body = response.text

    return CrawlResult(
        source_url=normalized_source,
        fetched_at=datetime.now(UTC),
        http_status=response.status_code,
        checksum=sha256(body.encode("utf-8")).hexdigest(),
        discovered_links=extract_candidate_links_from_response(
            normalized_source,
            body,
            response.headers.get("content-type"),
            source_config=source_config,
        ),
    )
