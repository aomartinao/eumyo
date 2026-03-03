from __future__ import annotations

from dataclasses import dataclass
from difflib import SequenceMatcher


@dataclass(frozen=True)
class DedupRecord:
    id: str
    title: str
    country_code: str | None
    city: str | None


@dataclass(frozen=True)
class CandidateScore:
    left_id: str
    right_id: str
    title_similarity: float
    location_match: float
    combined_score: float


def _normalize_text(value: str) -> str:
    return " ".join(value.lower().split())


def title_similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, _normalize_text(a), _normalize_text(b)).ratio()


def location_match_score(a: DedupRecord, b: DedupRecord) -> float:
    if a.country_code and b.country_code and a.country_code.upper() != b.country_code.upper():
        return 0.0

    if a.city and b.city:
        return 1.0 if _normalize_text(a.city) == _normalize_text(b.city) else 0.5

    return 0.75


def score_pair(a: DedupRecord, b: DedupRecord) -> CandidateScore:
    t_score = title_similarity(a.title, b.title)
    l_score = location_match_score(a, b)
    combined = (t_score * 0.8) + (l_score * 0.2)

    return CandidateScore(
        left_id=a.id,
        right_id=b.id,
        title_similarity=round(t_score, 4),
        location_match=round(l_score, 4),
        combined_score=round(combined, 4),
    )


def generate_duplicate_candidates(records: list[DedupRecord], threshold: float = 0.82) -> list[CandidateScore]:
    candidates: list[CandidateScore] = []

    for i in range(len(records)):
        for j in range(i + 1, len(records)):
            score = score_pair(records[i], records[j])
            if score.location_match == 0.0:
                continue
            if score.combined_score >= threshold:
                candidates.append(score)

    return sorted(candidates, key=lambda item: item.combined_score, reverse=True)
