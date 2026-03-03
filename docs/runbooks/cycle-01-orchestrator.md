# Cycle 01 Orchestrator Runbook

## Objective
Coordinate the first parallel implementation wave so each agent delivers one mergeable PR with green checks.

## Scope map
- EUMYO-101: orchestration baseline and CI standards.
- EUMYO-106: static crawling worker path.
- EUMYO-113: structured extraction pipeline.
- EUMYO-121: geocoding and region normalization.
- EUMYO-129: API v1 filtering and detail endpoints.
- EUMYO-133: frontend shell and responsive baseline.
- EUMYO-111: crawler observability and alerting baseline.

## Daily cadence
1. Pull branch status from all swarm worktrees.
2. Validate each issue has clear acceptance criteria and test evidence.
3. Resolve cross-agent contract changes before merge.
4. Merge low-risk branches first, contract-heavy branches last.

## Merge order recommendation
1. EUMYO-101 (baseline guardrails)
2. EUMYO-111 (monitoring foundations)
3. EUMYO-106 and EUMYO-113 (data pipeline core)
4. EUMYO-121 (enrichment)
5. EUMYO-129 (API exposure)
6. EUMYO-133 (frontend consumer)

## Exit criteria
- Seven PRs opened and linked to Linear issue IDs.
- CI/Security/CodeQL checks green on each PR.
- No unresolved contract mismatch (DB/API/taxonomy).
