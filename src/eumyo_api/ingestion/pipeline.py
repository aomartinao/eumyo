from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Callable, Protocol

import httpx
import psycopg
from psycopg.rows import dict_row

from eumyo_api.classification.rule_classifier import classify_type
from eumyo_api.dedup.candidates import DedupRecord, generate_duplicate_candidates
from eumyo_api.extraction.extractor import extract_opportunity_from_html
from eumyo_api.ingestion.default_sources import DEFAULT_SOURCE_REGISTRY
from eumyo_api.geo.resolution import resolve_opportunity_location
from eumyo_api.ingestion.crawler import DEFAULT_REQUEST_HEADERS, crawl_source
from eumyo_api.review.queue import review_queue
from eumyo_api.validation.schema_validator import validate_extracted


@dataclass(frozen=True)
class NormalizedOpportunity:
    source_url: str
    title: str
    summary: str
    opportunity_type: str
    country_code: str | None
    city: str | None
    latitude: float | None
    longitude: float | None
    min_age: int | None
    max_age: int | None
    deadline_at: datetime | None
    quality_score: float


@dataclass(frozen=True)
class PipelineRunResult:
    source_url: str
    discovered_links: int
    processed_links: int
    accepted: int
    rejected: int
    duplicate_candidates: int
    stored_ids: list[str]
    review_item_ids: list[str]
    started_at: datetime
    finished_at: datetime


class OpportunitySink(Protocol):
    def upsert(self, opportunity: NormalizedOpportunity) -> str: ...


class InMemoryOpportunitySink:
    def __init__(self) -> None:
        self._id_by_source_url: dict[str, str] = {}
        self._rows: dict[str, NormalizedOpportunity] = {}

    def upsert(self, opportunity: NormalizedOpportunity) -> str:
        existing_id = self._id_by_source_url.get(opportunity.source_url)
        if existing_id:
            self._rows[existing_id] = opportunity
            return existing_id

        row_id = f"opp-local-{len(self._rows) + 1:04d}"
        self._id_by_source_url[opportunity.source_url] = row_id
        self._rows[row_id] = opportunity
        return row_id

    def list_rows(self) -> list[tuple[str, NormalizedOpportunity]]:
        return sorted(self._rows.items(), key=lambda item: item[0])


class PostgresOpportunitySink:
    def __init__(self, dsn: str) -> None:
        self._dsn = dsn

    def upsert(self, opportunity: NormalizedOpportunity) -> str:
        with psycopg.connect(self._dsn, row_factory=dict_row) as conn:
            source_id = self._ensure_source(conn, opportunity.country_code)

            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id::text FROM opportunities WHERE source_url = %(source_url)s LIMIT 1",
                    {"source_url": opportunity.source_url},
                )
                existing = cur.fetchone()

                payload = {
                    "source_id": source_id,
                    "source_url": opportunity.source_url,
                    "title": opportunity.title,
                    "summary": opportunity.summary,
                    "opportunity_type": opportunity.opportunity_type,
                    "country_code": opportunity.country_code,
                    "city": opportunity.city,
                    "latitude": opportunity.latitude,
                    "longitude": opportunity.longitude,
                    "min_age": opportunity.min_age,
                    "max_age": opportunity.max_age,
                    "application_deadline_at": opportunity.deadline_at,
                    "quality_score": opportunity.quality_score,
                    "extracted_confidence": opportunity.quality_score,
                    "verification_status": "auto_validated",
                }

                if existing:
                    cur.execute(
                        """
                        UPDATE opportunities
                        SET
                            source_id = %(source_id)s,
                            title = %(title)s,
                            summary = %(summary)s,
                            opportunity_type = %(opportunity_type)s,
                            country_code = %(country_code)s,
                            city = %(city)s,
                            latitude = %(latitude)s,
                            longitude = %(longitude)s,
                            min_age = %(min_age)s,
                            max_age = %(max_age)s,
                            application_deadline_at = %(application_deadline_at)s,
                            quality_score = %(quality_score)s,
                            extracted_confidence = %(extracted_confidence)s,
                            verification_status = %(verification_status)s,
                            updated_at = now(),
                            active_status = TRUE
                        WHERE id::text = %(id)s
                        """,
                        {
                            **payload,
                            "id": existing["id"],
                        },
                    )
                    return existing["id"]

                cur.execute(
                    """
                    INSERT INTO opportunities (
                        source_id,
                        source_url,
                        title,
                        summary,
                        opportunity_type,
                        country_code,
                        city,
                        latitude,
                        longitude,
                        min_age,
                        max_age,
                        application_deadline_at,
                        quality_score,
                        extracted_confidence,
                        verification_status,
                        active_status
                    )
                    VALUES (
                        %(source_id)s,
                        %(source_url)s,
                        %(title)s,
                        %(summary)s,
                        %(opportunity_type)s,
                        %(country_code)s,
                        %(city)s,
                        %(latitude)s,
                        %(longitude)s,
                        %(min_age)s,
                        %(max_age)s,
                        %(application_deadline_at)s,
                        %(quality_score)s,
                        %(extracted_confidence)s,
                        %(verification_status)s,
                        TRUE
                    )
                    RETURNING id::text AS id
                    """,
                    payload,
                )
                inserted = cur.fetchone()
                if inserted is None:
                    raise RuntimeError("Failed to insert opportunity row")
                return inserted["id"]

    @staticmethod
    def _ensure_source(conn: psycopg.Connection, country_code: str | None) -> str:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id::text FROM sources WHERE homepage_url = %(homepage_url)s LIMIT 1",
                {"homepage_url": "https://eumyo.pipeline.local"},
            )
            found = cur.fetchone()
            if found:
                return found["id"]

            cur.execute(
                """
                INSERT INTO sources (name, homepage_url, language_code, country_code, crawl_cadence_hours)
                VALUES (%(name)s, %(homepage_url)s, %(language_code)s, %(country_code)s, %(crawl_cadence_hours)s)
                RETURNING id::text AS id
                """,
                {
                    "name": "EUMYO Pipeline",
                    "homepage_url": "https://eumyo.pipeline.local",
                    "language_code": "en",
                    "country_code": country_code,
                    "crawl_cadence_hours": 24,
                },
            )
            inserted = cur.fetchone()
            if inserted is None:
                raise RuntimeError("Failed to insert source row")
            return inserted["id"]


def build_sink_from_env() -> OpportunitySink:
    dsn = os.getenv("DATABASE_URL")
    if dsn:
        return PostgresOpportunitySink(dsn=dsn)
    return InMemoryOpportunitySink()


def run_ingestion_pipeline(
    source_url: str,
    sink: OpportunitySink,
    *,
    max_links: int = 25,
    default_country_code: str | None = None,
    default_city: str | None = None,
    fetcher: Callable[[str], httpx.Response] | None = None,
    now: datetime | None = None,
) -> PipelineRunResult:
    started_at = datetime.now(UTC)
    current_time = now or started_at

    source_config = DEFAULT_SOURCE_REGISTRY.match_for_url(source_url)
    crawl_result = crawl_source(source_url, fetcher=fetcher, source_config=source_config)
    links = crawl_result.discovered_links[:max_links]

    stored_ids: list[str] = []
    review_item_ids: list[str] = []
    dedup_rows: list[DedupRecord] = []
    rejected = 0

    with httpx.Client(timeout=20.0, follow_redirects=True) as client:
        for link in links:
            try:
                if fetcher is None:
                    response = client.get(link, headers=DEFAULT_REQUEST_HEADERS)
                else:
                    response = fetcher(link)
                response.raise_for_status()
            except Exception as exc:
                rejected += 1
                review_item = review_queue.enqueue(
                    source_url=link,
                    reason="fetch_error",
                    payload_summary=f"Unable to fetch page: {exc}",
                )
                review_item_ids.append(review_item.id)
                continue

            extracted = extract_opportunity_from_html(response.text)
            if extracted.title and extracted.summary and extracted.opportunity_type is None:
                classification = classify_type(extracted.title, extracted.summary)
                extracted.opportunity_type = classification.opportunity_type
                confidence = classification.confidence
            else:
                confidence = 0.88

            validation = validate_extracted(
                extracted,
                source_url=link,
                now=current_time,
                source_config=source_config,
            )
            if not validation.accepted:
                rejected += 1
                reason = "validation_error"
                details = "Validation failed."
                if validation.rejection is not None:
                    reason = validation.rejection.reason.value
                    details = validation.rejection.details
                review_item = review_queue.enqueue(
                    source_url=link,
                    reason=reason,
                    payload_summary=details,
                )
                review_item_ids.append(review_item.id)
                continue

            resolved_location = resolve_opportunity_location(
                title=extracted.title,
                summary=extracted.summary,
                country_code=extracted.country,
                city=extracted.city,
            )

            record = NormalizedOpportunity(
                source_url=link,
                title=(extracted.title or "").strip(),
                summary=(extracted.summary or "").strip(),
                opportunity_type=(extracted.opportunity_type or "program").strip().lower(),
                country_code=resolved_location.country_code,
                city=resolved_location.city,
                latitude=resolved_location.latitude,
                longitude=resolved_location.longitude,
                min_age=extracted.min_age,
                max_age=extracted.max_age,
                deadline_at=extracted.deadline_at,
                quality_score=round(confidence, 2),
            )
            record_id = sink.upsert(record)
            stored_ids.append(record_id)
            dedup_rows.append(
                DedupRecord(
                    id=record_id,
                    title=record.title,
                    country_code=record.country_code,
                    city=record.city,
                )
            )

    duplicate_candidates = generate_duplicate_candidates(dedup_rows, threshold=0.86)
    finished_at = datetime.now(UTC)

    return PipelineRunResult(
        source_url=crawl_result.source_url,
        discovered_links=len(crawl_result.discovered_links),
        processed_links=len(links),
        accepted=len(stored_ids),
        rejected=rejected,
        duplicate_candidates=len(duplicate_candidates),
        stored_ids=stored_ids,
        review_item_ids=review_item_ids,
        started_at=started_at,
        finished_at=finished_at,
    )
