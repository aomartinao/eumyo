from __future__ import annotations

from datetime import UTC, datetime, timedelta

from eumyo_api.extraction.schema import ExtractedOpportunity
from eumyo_api.validation.schema_validator import RejectionReason, validate_extracted


def _valid_payload() -> ExtractedOpportunity:
    return ExtractedOpportunity(
        title="European Youth AI Hackathon",
        summary="Build AI prototypes with peers and mentors.",
        opportunity_type="hackathon",
        deadline_at=datetime.now(UTC) + timedelta(days=10),
        min_age=16,
        max_age=25,
    )


def test_validator_accepts_valid_record() -> None:
    result = validate_extracted(_valid_payload(), source_url="https://example.org/opportunity")
    assert result.accepted is True
    assert result.rejection is None


def test_validator_rejects_missing_title() -> None:
    payload = _valid_payload()
    payload.title = None

    result = validate_extracted(payload, source_url="https://example.org/opportunity")

    assert result.accepted is False
    assert result.rejection is not None
    assert result.rejection.reason == RejectionReason.MISSING_TITLE


def test_validator_rejects_past_deadline() -> None:
    payload = _valid_payload()
    payload.deadline_at = datetime.now(UTC) - timedelta(days=1)

    result = validate_extracted(payload, source_url="https://example.org/opportunity")

    assert result.accepted is False
    assert result.rejection is not None
    assert result.rejection.reason == RejectionReason.DEADLINE_IN_PAST
