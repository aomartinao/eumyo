from __future__ import annotations

from eumyo_api.dedup.candidates import DedupRecord, generate_duplicate_candidates


def test_generate_duplicate_candidates_returns_similar_pairs() -> None:
    records = [
        DedupRecord(
            id="opp-001",
            title="European Youth Tech Hack 2026",
            country_code="DE",
            city="Berlin",
        ),
        DedupRecord(
            id="opp-002",
            title="European Youth Tech Hackathon 2026",
            country_code="DE",
            city="Berlin",
        ),
        DedupRecord(
            id="opp-003",
            title="STEM Mentoring Cohort",
            country_code="CZ",
            city="Prague",
        ),
    ]

    candidates = generate_duplicate_candidates(records, threshold=0.82)

    assert len(candidates) == 1
    assert candidates[0].left_id == "opp-001"
    assert candidates[0].right_id == "opp-002"
    assert candidates[0].combined_score >= 0.82


def test_generate_duplicate_candidates_filters_cross_country_mismatch() -> None:
    records = [
        DedupRecord(id="a", title="AI Bootcamp Europe", country_code="DE", city="Berlin"),
        DedupRecord(id="b", title="AI Bootcamp Europe", country_code="FR", city="Paris"),
    ]

    candidates = generate_duplicate_candidates(records, threshold=0.5)
    assert candidates == []
