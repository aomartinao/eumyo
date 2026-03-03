from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ClassificationResult:
    opportunity_type: str
    confidence: float
    matched_keywords: list[str]


TYPE_RULES: dict[str, tuple[str, ...]] = {
    "hackathon": ("hackathon", "buildathon", "code sprint"),
    "mentoring": ("mentor", "mentoring", "advisor"),
    "grant": ("grant", "funding", "seed grant"),
    "competition": ("competition", "contest", "challenge"),
    "course": ("course", "training", "bootcamp"),
    "conference": ("conference", "summit", "expo"),
    "fellowship": ("fellowship", "fellow"),
}


def classify_type(title: str, summary: str) -> ClassificationResult:
    haystack = f"{title} {summary}".lower()

    best_type = "program"
    best_matches: list[str] = []

    for opportunity_type, keywords in TYPE_RULES.items():
        matches = [keyword for keyword in keywords if keyword in haystack]
        if len(matches) > len(best_matches):
            best_type = opportunity_type
            best_matches = matches

    if not best_matches:
        return ClassificationResult(opportunity_type="program", confidence=0.55, matched_keywords=[])

    confidence = min(0.98, 0.65 + (0.12 * len(best_matches)))
    return ClassificationResult(
        opportunity_type=best_type,
        confidence=round(confidence, 2),
        matched_keywords=best_matches,
    )
