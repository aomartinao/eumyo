# EUMYO Swarm Operating Protocol

## 1) Objective
Run a coordinated multi-agent implementation swarm that delivers the 12-cycle Linear roadmap without integration chaos.

## 2) Agent topology
- Orchestrator: Owns Linear triage, dependency graph, release sequencing, and integration windows.
- Ingestion Agent: Crawlers, source adapters, crawl scheduling, robots compliance.
- NLP/Data Agent: Extraction, translation, taxonomy classification, confidence scoring.
- Geo/Dedup Agent: Geocoding, entity resolution, duplicate clustering, canonical merge rules.
- API/Search Agent: Public/admin APIs, search index, faceted filtering performance.
- Frontend Agent: Web app, map rendering, filter UX, detail pages.
- Ops/QA Agent: CI/CD, tests, observability, security and reliability gates.

## 3) Work intake rules
- No work starts without a Linear issue ID and acceptance criteria.
- Every issue must include: scope, non-goals, dependencies, test plan, rollback note.
- Cross-cutting issues (schema, taxonomy, API contract) require Orchestrator approval before coding.

## 4) Source of truth
- Product truth: Linear issue + acceptance criteria.
- Technical truth: versioned contracts in repo (`/contracts`, `/docs`).
- Operational truth: CI status + production dashboards.

## 5) Contract-first development
- Schema contract: DB migration + contract changelog entry.
- API contract: OpenAPI update required for endpoint changes.
- Event contract: queue/topic payload schemas versioned.
- Breaking changes require explicit migration task and consumer sign-off.

## 6) Branching and integration
- One issue per branch: `codex/<linear-id>-<slug>`.
- Rebase daily against `main`.
- Merge only via PR with green required checks.
- Integration window: once per day, orchestrated, for conflict-heavy areas.

## 7) Handoff standard
Each completed issue includes:
- What changed.
- Why it changed.
- Validation evidence (tests, logs, screenshots).
- Risks and follow-up.
- Files touched.
Use `templates/handoff-template.md`.

## 8) Quality gates (mandatory)
- Unit/integration tests for changed behavior.
- Lint + type check pass.
- Observability added for new runtime components.
- Security and privacy checklist completed for data-touching changes.
- No unresolved `TODO` without linked Linear issue.

## 9) Conflict prevention
- Database migrations: one owner per cycle (Ops/QA coordinates ordering).
- Taxonomy updates: NLP/Data owns, others consume via versioned artifact.
- API changes: API/Search owns contract; Frontend consumes pinned version.
- Dedup logic: Geo/Dedup owns score thresholds; changes require benchmark diff.

## 10) Execution cadence (2-week cycle)
- Day 1: planning + dependency lock.
- Day 2-8: implementation with daily async standup updates in Linear.
- Day 9: integration hardening + performance checks.
- Day 10: demo, retro, and next cycle adjustment.

## 11) Escalation policy
Escalate to Orchestrator immediately when:
- Contract change affects 2+ agents.
- P0/P1 bug found.
- Data quality KPI drops below threshold.
- Security/compliance risk is suspected.

## 12) Definition of done (issue level)
- All acceptance criteria met.
- Required checks green.
- Handoff template filled.
- Docs/contracts updated.
- Reviewer can reproduce expected behavior from issue description.
