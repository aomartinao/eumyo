from __future__ import annotations

from eumyo_api.classification.rule_classifier import classify_type


def test_classifies_hackathon_from_keywords() -> None:
    result = classify_type(
        title="European Youth Hackathon 2026",
        summary="A cross-border buildathon for climate tech teams.",
    )

    assert result.opportunity_type == "hackathon"
    assert result.confidence >= 0.75
    assert "hackathon" in result.matched_keywords


def test_defaults_to_program_when_no_rule_matches() -> None:
    result = classify_type(
        title="Innovation Opportunity",
        summary="General program for youth development.",
    )

    assert result.opportunity_type == "program"
    assert result.confidence == 0.55
    assert result.matched_keywords == []
