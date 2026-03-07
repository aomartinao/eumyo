# EUMYO

EUMYO maps youth opportunities across Europe and adjacent global ecosystems relevant to young people in science, innovation, technology, STEM, and entrepreneurship.

The current MVP does three things end-to-end:
- crawls and extracts opportunity candidates from public web sources,
- normalizes and stores them in Postgres,
- exposes them through a FastAPI backend and a Next.js map/list UI.

## Product scope

EUMYO is designed to build an opportunity landscape map, not just a directory.
The target output is a browsable, filterable, quality-controlled dataset of programs such as:
- hackathons
- mentoring programs
- grants
- competitions
- courses and bootcamps
- conferences
- fellowships
- volunteer and training programs

## Current architecture

High-level flow:
1. crawler discovers candidate links from a source homepage
2. source-specific policy filters drop obvious junk before fetch
3. extractor pulls structured fields from HTML
4. validator enforces schema and relevance gates
5. geo resolver assigns opportunity location and coordinates
6. sink upserts records into Postgres
7. API serves normalized opportunities to the frontend
8. frontend renders filters, list, details, and map markers

Core stack:
- backend: FastAPI
- frontend: Next.js App Router
- database: PostgreSQL
- ingestion: Python crawler/extraction pipeline
- CI/security: GitHub Actions, CodeQL, secret scanning, branch guards
- frontend hosting: native Vercel GitHub integration

## Repo layout

- [src/eumyo_api](/Users/mho/clauding/eumyo/src/eumyo_api): backend API, ingestion, validation, geo, review queue
- [frontend](/Users/mho/clauding/eumyo/frontend): Next.js frontend
- [db/migrations](/Users/mho/clauding/eumyo/db/migrations): SQL schema
- [scripts](/Users/mho/clauding/eumyo/scripts): local dev and operational scripts
- [docs](/Users/mho/clauding/eumyo/docs): architecture, runbooks, research notes
- [.github/workflows](/Users/mho/clauding/eumyo/.github/workflows): CI, security, CodeQL, branch guardrails

## Quick start

### 1. Install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cd frontend && npm install && cd ..
```

### 2. Start local infrastructure

```bash
make infra-up
```

### 3. Configure environment

```bash
cp .env.example .env
```

Important variables:
- `DATABASE_URL`
- `EUMYO_USE_POSTGRES=1`
- `EUMYO_API_TOKENS` for admin/reviewer endpoints
- `NEXT_PUBLIC_GOOGLE_MAPS_API_KEY` for Google basemap tiles
- `EUMYO_API_BASE_URL` for frontend-to-backend routing outside local dev

### 4. Run the MVP locally

```bash
make dev-mvp
```

Open:
- [http://localhost:3000/](http://localhost:3000/) for the map UI
- [http://localhost:3000/mvp-test](http://localhost:3000/mvp-test) for the test console
- [http://localhost:8000/docs](http://localhost:8000/docs) for FastAPI docs

## Ingestion workflow

One-off crawl + extraction run:

```bash
source .venv/bin/activate
./scripts/run_pipeline_once.py https://opportunitiescorners.com --max-links 25
```

Sitemap-driven batch ingestion:

```bash
make run-sitemap-batch \
  SITEMAP_URL=https://opportunitiescorners.com/sitemap_index.xml \
  ARGS="--target-accepted 120 --max-sitemaps 12 --max-links-per-run 80"
```

Location backfill for existing rows:

```bash
make backfill-locations
```

What now happens before a row is accepted:
- source adapter rules restrict which URLs are even considered
- blocked pages like policy/category/about pages are rejected
- source-specific keyword policies reduce low-relevance pages
- schema validation checks title, summary, type, age range, and deadlines
- opportunity location is resolved from opportunity text, not source location

## Deployment

Frontend deployment uses native Vercel integration.

Setup summary:
1. Import the GitHub repository into Vercel.
2. Set the project root to `frontend/`.
3. Add Vercel environment variables:
   - `EUMYO_API_BASE_URL`
   - `NEXT_PUBLIC_GOOGLE_MAPS_API_KEY` (optional)
4. Vercel will create preview deployments for PRs and production deployments for `main` automatically.

Detailed guide:
- [docs/runbooks/vercel-deploy.md](/Users/mho/clauding/eumyo/docs/runbooks/vercel-deploy.md)

## Documentation map

- [docs/architecture.md](/Users/mho/clauding/eumyo/docs/architecture.md)
- [docs/ingestion-quality.md](/Users/mho/clauding/eumyo/docs/ingestion-quality.md)
- [docs/relevance-evaluation-research.md](/Users/mho/clauding/eumyo/docs/relevance-evaluation-research.md)
- [docs/runbooks/local-infra-stack.md](/Users/mho/clauding/eumyo/docs/runbooks/local-infra-stack.md)
- [docs/swarm-operating-protocol.md](/Users/mho/clauding/eumyo/docs/swarm-operating-protocol.md)
- [docs/branching-and-worktrees.md](/Users/mho/clauding/eumyo/docs/branching-and-worktrees.md)

## Development rules

- work on `codex/*` branches only
- merge through PRs only
- do not push directly to `main`
- keep backend contract changes covered by tests
- keep frontend behavior validated with `npm run build`

## Current limitations

- extraction is still heuristic-first, not model-first
- source adapters currently cover only a small set of public sources
- quality scoring exists, but a learned relevance ranker is not yet in place
- deduplication is still lightweight and should become cluster-based over time

## Suggested next technical priorities

1. add more curated source adapters and a source quality score
2. introduce a learned relevance classifier with abstain thresholds
3. build a labeled evaluation set for precision-oriented ingestion QA
4. strengthen deduplication and canonical opportunity clustering
