from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum

from eumyo_api.extraction.schema import ExtractedOpportunity
from eumyo_api.ingestion.source_registry import SourceConfig


class RejectionReason(StrEnum):
    MISSING_TITLE = "missing_title"
    MISSING_SUMMARY = "missing_summary"
    MISSING_TYPE = "missing_type"
    INVALID_AGE_RANGE = "invalid_age_range"
    DEADLINE_IN_PAST = "deadline_in_past"
    BLOCKED_PAGE = "blocked_page"
    LOW_RELEVANCE = "low_relevance"


@dataclass(frozen=True)
class RejectionRecord:
    rejected_at: datetime
    reason: RejectionReason
    source_url: str
    details: str


@dataclass(frozen=True)
class ValidationResult:
    accepted: bool
    rejection: RejectionRecord | None = None


ALLOWED_TYPES = {
    "hackathon",
    "mentoring",
    "grant",
    "competition",
    "course",
    "conference",
    "fellowship",
}

BLOCKED_TITLE_FRAGMENTS = (
    "terms and conditions",
    "privacy policy",
    "cookie policy",
    "disclaimer",
    "about us",
    "contact us",
    "whatsapp groups",
)

BLOCKED_URL_FRAGMENTS = (
    "/category/",
    "/tag/",
    "/about",
    "/contact",
    "/privacy",
    "/cookie",
    "/terms",
    "/disclaimer",
    "/whatsapp-groups",
)


def validate_extracted(
    extracted: ExtractedOpportunity,
    source_url: str,
    now: datetime | None = None,
    source_config: SourceConfig | None = None,
) -> ValidationResult:
    current_time = now or datetime.now(UTC)

    if not extracted.title or not extracted.title.strip():
        return _reject(source_url, RejectionReason.MISSING_TITLE, "Title is required")

    if not extracted.summary or not extracted.summary.strip():
        return _reject(source_url, RejectionReason.MISSING_SUMMARY, "Summary is required")

    if _looks_like_blocked_page(extracted.title, source_url, source_config):
        return _reject(source_url, RejectionReason.BLOCKED_PAGE, "Blocked page pattern matched")

    if extracted.opportunity_type not in ALLOWED_TYPES:
        return _reject(source_url, RejectionReason.MISSING_TYPE, "Unknown or missing opportunity_type")

    if source_config is not None and not source_config.matches_keyword_signal(
        extracted.title,
        extracted.summary,
        source_url,
    ):
        return _reject(source_url, RejectionReason.LOW_RELEVANCE, "Source keyword policy rejected this page")

    if extracted.min_age is not None and extracted.max_age is not None and extracted.min_age > extracted.max_age:
        return _reject(source_url, RejectionReason.INVALID_AGE_RANGE, "min_age is greater than max_age")

    if extracted.deadline_at is not None:
        deadline = extracted.deadline_at
        if deadline.tzinfo is None:
            deadline = deadline.replace(tzinfo=UTC)
        if deadline < current_time:
            return _reject(source_url, RejectionReason.DEADLINE_IN_PAST, "deadline_at is in the past")

    return ValidationResult(accepted=True)


def _looks_like_blocked_page(title: str, source_url: str, source_config: SourceConfig | None) -> bool:
    lowered_title = title.lower()
    lowered_url = source_url.lower()

    if any(fragment in lowered_title for fragment in BLOCKED_TITLE_FRAGMENTS):
        return True

    if any(fragment in lowered_url for fragment in BLOCKED_URL_FRAGMENTS):
        return True

    if source_config is not None:
        if not source_config.allows_url(source_url):
            return True
        if source_config.blocks_title(title):
            return True

    return False


def _reject(source_url: str, reason: RejectionReason, details: str) -> ValidationResult:
    return ValidationResult(
        accepted=False,
        rejection=RejectionRecord(
            rejected_at=datetime.now(UTC),
            reason=reason,
            source_url=source_url,
            details=details,
        ),
    )
