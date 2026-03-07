from __future__ import annotations

from datetime import UTC, datetime

import httpx

from eumyo_api.ingestion.pipeline import InMemoryOpportunitySink, run_ingestion_pipeline
from eumyo_api.review.queue import ReviewQueue


def _build_response(url: str, body: str, status_code: int = 200) -> httpx.Response:
    request = httpx.Request("GET", url)
    return httpx.Response(status_code=status_code, text=body, request=request)


def test_pipeline_processes_valid_records_and_queues_rejections(monkeypatch) -> None:
    source_page = """
    <html><body>
      <a href="/opportunities/1">One</a>
      <a href="/opportunities/2">Two</a>
      <a href="/opportunities/3">Three</a>
    </body></html>
    """

    pages = {
        "https://source.example": source_page,
        "https://source.example/opportunities/1": """
            <html><head><title>European AI Hackathon 2026</title></head><body>
            <h1>European AI Hackathon 2026</h1>
            <p>Join our hackathon for students.</p>
            <p>Deadline: 2026-12-20</p>
            <p>Age 16-26 welcome.</p>
            </body></html>
        """,
        "https://source.example/opportunities/2": """
            <html><head><title>European AI Hackathon 2026 Finals</title></head><body>
            <h1>European AI Hackathon 2026 Finals</h1>
            <p>Join our hackathon for student finalists.</p>
            <p>Deadline: 2026-12-22</p>
            <p>Ages 17-27.</p>
            </body></html>
        """,
        "https://source.example/opportunities/3": """
            <html><body>
            <p>Mentoring opportunity page without a title tag.</p>
            </body></html>
        """,
    }

    def fetcher(url: str) -> httpx.Response:
        body = pages.get(url)
        if body is None:
            return _build_response(url, "not found", status_code=404)
        return _build_response(url, body)

    sink = InMemoryOpportunitySink()
    isolated_queue = ReviewQueue()
    monkeypatch.setattr("eumyo_api.ingestion.pipeline.review_queue", isolated_queue)

    result = run_ingestion_pipeline(
        source_url="https://source.example",
        sink=sink,
        max_links=10,
        default_country_code="cz",
        default_city="prague 1",
        fetcher=fetcher,
        now=datetime(2026, 1, 1, tzinfo=UTC),
    )

    assert result.discovered_links == 3
    assert result.processed_links == 3
    assert result.accepted == 2
    assert result.rejected == 1
    assert result.duplicate_candidates == 0
    assert len(result.review_item_ids) == 1
    assert len(result.stored_ids) == 2

    rows = sink.list_rows()
    assert len(rows) == 2
    assert all(record.country_code is None for _, record in rows)
    assert all(record.city is None for _, record in rows)


def test_pipeline_uses_source_policy_to_skip_noise_links(monkeypatch) -> None:
    source_page = """
    <html><body>
      <a href="/2026/global-youth-hackathon">Good</a>
      <a href="/category/stem">Category</a>
      <a href="/privacy-policy">Privacy</a>
    </body></html>
    """

    pages = {
        "https://opportunitiescorners.com": source_page,
        "https://opportunitiescorners.com/2026/global-youth-hackathon": """
            <html><head><title>Global Youth Hackathon 2026 in Spain</title></head><body>
            <h1>Global Youth Hackathon 2026 in Spain</h1>
            <p>Join our hackathon for young builders.</p>
            <p>Deadline: 2026-12-20</p>
            <p>Age 16-26 welcome.</p>
            </body></html>
        """,
    }

    def fetcher(url: str) -> httpx.Response:
        body = pages.get(url)
        if body is None:
            return _build_response(url, "not found", status_code=404)
        return _build_response(url, body)

    sink = InMemoryOpportunitySink()
    isolated_queue = ReviewQueue()
    monkeypatch.setattr("eumyo_api.ingestion.pipeline.review_queue", isolated_queue)

    result = run_ingestion_pipeline(
        source_url="https://opportunitiescorners.com",
        sink=sink,
        max_links=10,
        fetcher=fetcher,
        now=datetime(2026, 1, 1, tzinfo=UTC),
    )

    assert result.discovered_links == 1
    assert result.processed_links == 1
    assert result.accepted == 1
    assert result.rejected == 0
