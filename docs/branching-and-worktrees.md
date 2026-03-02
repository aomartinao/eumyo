# Branching and Worktree Strategy

## Branch naming
- Format: `codex/<linear-id>-<short-slug>`
- Example: `codex/EUMYO-129-public-api-filters`

## Worktree layout (recommended)
Create one worktree per active agent to prevent local branch collisions:

```bash
git worktree add ../eumyo-ingestion codex/EUMYO-106-static-crawler
git worktree add ../eumyo-nlp codex/EUMYO-118-llm-classifier
git worktree add ../eumyo-api codex/EUMYO-129-public-api-v1
git worktree add ../eumyo-frontend codex/EUMYO-134-map-markers
```

## Swarm scripts (7-agent setup)
Use these scripts to bootstrap and manage dedicated worktrees for:
`orchestrator`, `ingestion`, `nlp-data`, `geo-dedup`, `api-search`, `frontend`, `ops-qa`.

```bash
# Create all worktrees with default branch naming (codex/swarm-<agent>)
./scripts/bootstrap_swarm_worktrees.sh

# Override specific agent branches with Linear issue branches
./scripts/bootstrap_swarm_worktrees.sh \
  --agent-branch api-search=codex/EUMYO-129-public-api-v1 \
  --agent-branch frontend=codex/EUMYO-134-map-markers

# Show branch + dirty state across swarm worktrees
./scripts/swarm_worktree_status.sh

# Remove worktrees (and optionally delete local swarm branches)
./scripts/teardown_swarm_worktrees.sh --delete-branches
```

## PR policy
- One PR per Linear issue.
- Required PR title prefix: `<LINEAR-ID>: <summary>`.
- Required reviewers:
  - Contract changes: Orchestrator + affected domain owner.
  - Security-sensitive changes: Ops/QA reviewer required.

## Merge policy
- Squash merge by default.
- No direct pushes to `main`.
- Merge blocked if required checks are red or missing.

## Required checks
- `lint`
- `typecheck`
- `unit-tests`
- `integration-tests` (for backend changes)
- `build`

## Hotfix policy
- Branch: `codex/hotfix-<short-slug>`
- Cherry-pick to `main` only via PR.
- Postmortem issue required in Linear within 24 hours.
