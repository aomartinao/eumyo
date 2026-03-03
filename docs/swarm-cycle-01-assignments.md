# Swarm Cycle 01 Assignments

This file is the operational source of truth for the first 7-agent execution slice.

## Assignment matrix

| Agent | Linear Issue | Branch | Worktree | Goal |
|---|---|---|---|---|
| Orchestrator | EUMYO-101 | `codex/EUMYO-101-monorepo-ci-environments` | `/Users/mho/clauding/eumyo-orchestrator` | Lock sprint scope, CI standards, env conventions, and cross-agent dependency tracking. |
| Ingestion | EUMYO-106 | `codex/EUMYO-106-static-crawler-workers` | `/Users/mho/clauding/eumyo-ingestion` | Implement static crawler workers and first crawl execution path. |
| NLP/Data | EUMYO-113 | `codex/EUMYO-113-html-structured-extraction` | `/Users/mho/clauding/eumyo-nlp-data` | Build HTML-to-structured extraction pipeline with schema alignment. |
| Geo/Dedup | EUMYO-121 | `codex/EUMYO-121-geocoding-region-normalization` | `/Users/mho/clauding/eumyo-geo-dedup` | Add geocoding and region normalization for opportunity records. |
| API/Search | EUMYO-129 | `codex/EUMYO-129-public-api-v1` | `/Users/mho/clauding/eumyo-api-search` | Deliver API v1 filters and opportunity detail endpoints. |
| Frontend | EUMYO-133 | `codex/EUMYO-133-nextjs-app-shell` | `/Users/mho/clauding/eumyo-frontend` | Ship initial app shell and responsive frontend base. |
| Ops/QA | EUMYO-111 | `codex/EUMYO-111-crawler-observability-dashboards` | `/Users/mho/clauding/eumyo-ops-qa` | Create crawler observability dashboards and baseline alerts. |

## Execution rules

- One agent works only in its assigned worktree + branch.
- All PRs target `main` and include the corresponding Linear issue ID.
- Contract changes (DB/API/taxonomy) require Orchestrator review.
- Agents must update handoff using `templates/handoff-template.md`.

## Fast start

Run once from main repo to ensure branches/worktrees are aligned:

```bash
./scripts/bootstrap_cycle1_issue_branches.sh
```
