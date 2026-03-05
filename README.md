# EUMYO

AI-powered opportunity landscape mapping for youth opportunities across Europe.

## What is in this repo

- `docs/swarm-operating-protocol.md`: Multi-agent execution protocol.
- `docs/branching-and-worktrees.md`: Branch, worktree, and merge rules.
- `templates/handoff-template.md`: Required handoff format between agents.
- `templates/issue-template.md`: Linear issue implementation checklist.
- `scripts/bootstrap_private_repo.sh`: Private GitHub repo bootstrap helper.
- `.github/workflows/`: CI, security scanning, and CodeQL workflows.
- `.github/workflows/vercel-deploy.yml`: Automatic Vercel preview + production deploys for frontend.
- `.github/CODEOWNERS`: Default code ownership and review routing.
- `.github/pull_request_template.md`: PR checklist with quality and security gates.

## Quick start

```bash
./scripts/bootstrap_private_repo.sh
```

This initializes git (if needed), creates a private GitHub repository, sets `origin`, and pushes `main`.

## API local run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
./scripts/dev_api.sh
```

Open `http://localhost:8000/docs` for the OpenAPI UI.

## MVP local run (GUI)

Create `.env` first (optional but recommended for admin token tests):

```bash
cp .env.example .env
```

Then run both API + frontend:

```bash
make dev-mvp
```

Open `http://localhost:3000/mvp-test`.

For real basemap tiles on landing page map, set Google Maps key:

```bash
NEXT_PUBLIC_GOOGLE_MAPS_API_KEY=your_key_here
```

## Vercel deployment

Automatic frontend deploy from GitHub Actions is configured in `.github/workflows/vercel-deploy.yml`.

Setup guide: `docs/runbooks/vercel-deploy.md`

## End-to-end pipeline run

```bash
source .venv/bin/activate
./scripts/run_pipeline_once.py https://example.org --max-links 20 --country CZ --city Prague
```

If `DATABASE_URL` is set, pipeline outputs are upserted into Postgres; otherwise it uses an in-memory sink.

## Admin API auth

Admin review endpoints under `/api/v1/admin/review-items` require bearer auth.

Set tokens in `.env`:

```bash
EUMYO_API_TOKENS=admin-token:admin,reviewer-token:reviewer
```

- `reviewer` can list review items.
- `admin` can list, approve, and reject review items.

## Swarm worktrees

```bash
# Bootstrap 7-agent worktrees
./scripts/bootstrap_swarm_worktrees.sh

# Check status
./scripts/swarm_worktree_status.sh

# Tear down
./scripts/teardown_swarm_worktrees.sh
```

## Branch policy note

GitHub branch protection/rulesets for private repositories are not available on the current plan.
Use PR-only flow with `codex/*` branches and keep `main` pushes restricted by team practice.
