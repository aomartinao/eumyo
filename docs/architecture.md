# EUMYO Architecture

## Goal

EUMYO builds a structured, reviewable map of youth opportunities from heterogeneous public web sources.
The core technical problem is not just crawling pages. It is deciding which pages are real opportunities, normalizing them into a consistent schema, and exposing them in a way the frontend can trust.

## System components

### Backend API

Code:
- [src/eumyo_api/main.py](/Users/mho/clauding/eumyo/src/eumyo_api/main.py)
- [src/eumyo_api/api/routes.py](/Users/mho/clauding/eumyo/src/eumyo_api/api/routes.py)

Responsibilities:
- serve public opportunity endpoints
- serve search/facet endpoints
- expose admin review queue endpoints
- map repository objects into stable API responses

### Ingestion pipeline

Code:
- [src/eumyo_api/ingestion/pipeline.py](/Users/mho/clauding/eumyo/src/eumyo_api/ingestion/pipeline.py)
- [src/eumyo_api/ingestion/crawler.py](/Users/mho/clauding/eumyo/src/eumyo_api/ingestion/crawler.py)
- [src/eumyo_api/extraction/extractor.py](/Users/mho/clauding/eumyo/src/eumyo_api/extraction/extractor.py)
- [src/eumyo_api/validation/schema_validator.py](/Users/mho/clauding/eumyo/src/eumyo_api/validation/schema_validator.py)

Responsibilities:
- discover candidate URLs
- fetch pages
- extract structured fields from HTML
- enforce relevance and schema gates
- normalize location and write records

### Source policy layer

Code:
- [src/eumyo_api/ingestion/source_registry.py](/Users/mho/clauding/eumyo/src/eumyo_api/ingestion/source_registry.py)
- [src/eumyo_api/ingestion/default_sources.py](/Users/mho/clauding/eumyo/src/eumyo_api/ingestion/default_sources.py)

Responsibilities:
- match a source by domain
- allow only plausible opportunity URLs
- deny obvious noise pages
- define source-specific keyword expectations

This layer exists because broad aggregators often mix real opportunities with policy pages, category pages, tag pages, and platform utility pages.

### Geo normalization

Code:
- [src/eumyo_api/geo/normalization.py](/Users/mho/clauding/eumyo/src/eumyo_api/geo/normalization.py)
- [src/eumyo_api/geo/resolution.py](/Users/mho/clauding/eumyo/src/eumyo_api/geo/resolution.py)

Responsibilities:
- normalize country and city fields
- resolve opportunity location from title/summary text
- assign stable latitude/longitude for map rendering
- avoid confusing source location with opportunity location

### Persistence

Code:
- [src/eumyo_api/core/postgres_repository.py](/Users/mho/clauding/eumyo/src/eumyo_api/core/postgres_repository.py)
- [db/migrations/0001_initial_schema.sql](/Users/mho/clauding/eumyo/db/migrations/0001_initial_schema.sql)

Responsibilities:
- store normalized opportunities in Postgres
- read opportunities for API/filter/search use
- resolve stale location values on read until the table is fully normalized

### Frontend

Code:
- [frontend/app/page.tsx](/Users/mho/clauding/eumyo/frontend/app/page.tsx)
- [frontend/app/_lib/opportunities.ts](/Users/mho/clauding/eumyo/frontend/app/_lib/opportunities.ts)
- [frontend/app/mvp-test/page.tsx](/Users/mho/clauding/eumyo/frontend/app/mvp-test/page.tsx)

Responsibilities:
- fetch opportunities and filters from the API
- render filtered list and detail panel
- render Google Maps markers using backend-provided coordinates
- expose an MVP test console for health/search/review flows

## Data flow

1. A source URL is passed to the pipeline.
2. EUMYO matches the source against the source registry.
3. The crawler discovers links and applies source URL allow/deny rules.
4. Each surviving page is fetched and parsed.
5. The extractor emits a structured `ExtractedOpportunity`.
6. The validator rejects pages that are incomplete, stale, blocked, or low relevance.
7. The geo resolver computes the opportunity location.
8. The sink upserts the record into Postgres.
9. The repository reads rows back into API models.
10. The frontend consumes those models directly.

## Key design decisions

### 1. Backend is the source of truth for geography

The frontend used to guess map positions from raw text. That was brittle and produced misleading maps.
Now the backend resolves geography and returns coordinates explicitly.

### 2. Source-specific policy is upstream of validation

Filtering junk only in the UI is too late.
Filtering only after full extraction is also wasteful.
The source policy layer removes obvious junk at the candidate-link stage and then the validator enforces stricter acceptance rules on fetched pages.

### 3. Read-time normalization is acceptable for MVP, but not the final state

The repository currently resolves stale location values at read time so already-ingested rows do not stay broken.
Long term, normalized values should be fully materialized at write time and periodically backfilled.

### 4. Review queue is part of the architecture, not a fallback hack

In a noisy ecosystem crawl, some fraction of rows will always be ambiguous.
The right architecture is precision-first automatic acceptance plus a review band, not pretending the pipeline can be fully unsupervised from the start.

## Current operational scripts

- [scripts/dev_api.sh](/Users/mho/clauding/eumyo/scripts/dev_api.sh): run backend locally
- [scripts/dev_mvp.sh](/Users/mho/clauding/eumyo/scripts/dev_mvp.sh): run backend + frontend locally
- [scripts/run_pipeline_once.py](/Users/mho/clauding/eumyo/scripts/run_pipeline_once.py): one pipeline pass
- [scripts/backfill_opportunity_locations.py](/Users/mho/clauding/eumyo/scripts/backfill_opportunity_locations.py): normalize stored locations

## Known limitations

- source registry is still curated in code, not loaded from an external managed config
- extraction is heuristic-heavy and not yet benchmarked on a labeled gold set
- quality scoring is still simple confidence logic, not a calibrated relevance model
- deduplication is useful but not yet canonical-cluster quality

## Recommended next architecture step

Build a learned relevance scoring service behind the validator, but keep the source policy layer in front of it.
That order matters: allow/deny rules handle obvious junk cheaply, while the model handles ambiguous pages.
