# Ingestion And Quality Control

## Objective

The ingestion system should maximize useful opportunity coverage without filling the database with category pages, policy pages, thin listings, expired pages, or pages that are off-topic for EUMYO.

The practical target is not raw recall.
It is high precision on automatically accepted rows, with ambiguous rows pushed into review.

## Current pipeline stages

### 1. Crawl discovery

Code:
- [src/eumyo_api/ingestion/crawler.py](/Users/mho/clauding/eumyo/src/eumyo_api/ingestion/crawler.py)

The crawler loads a source root page and extracts links.

### 2. Source adapter filtering

Code:
- [src/eumyo_api/ingestion/default_sources.py](/Users/mho/clauding/eumyo/src/eumyo_api/ingestion/default_sources.py)
- [src/eumyo_api/ingestion/source_registry.py](/Users/mho/clauding/eumyo/src/eumyo_api/ingestion/source_registry.py)

Each known source can define:
- `allow_domains`
- `allow_url_patterns`
- `deny_url_patterns`
- `deny_title_patterns`
- `required_any_keywords`

This is the first hard filter against junk.

### 3. Extraction

Code:
- [src/eumyo_api/extraction/extractor.py](/Users/mho/clauding/eumyo/src/eumyo_api/extraction/extractor.py)

The extractor produces:
- title
- summary
- opportunity type
- city/country hints
- age range
- deadline

### 4. Validation and relevance gates

Code:
- [src/eumyo_api/validation/schema_validator.py](/Users/mho/clauding/eumyo/src/eumyo_api/validation/schema_validator.py)

The validator currently rejects:
- missing title
- missing summary
- missing or unknown opportunity type
- invalid age range
- deadlines in the past
- blocked pages such as privacy/about/contact/category/tag pages
- low-relevance pages that fail source keyword policy

### 5. Geo resolution

Code:
- [src/eumyo_api/geo/resolution.py](/Users/mho/clauding/eumyo/src/eumyo_api/geo/resolution.py)

The geo resolver assigns the opportunity location from title/summary text and stored fields.
This prevents source location from polluting the map.

### 6. Persistence and review queue

Code:
- [src/eumyo_api/ingestion/pipeline.py](/Users/mho/clauding/eumyo/src/eumyo_api/ingestion/pipeline.py)
- [src/eumyo_api/review/queue.py](/Users/mho/clauding/eumyo/src/eumyo_api/review/queue.py)

Accepted records are upserted.
Rejected records can be queued for review with a structured reason.

## Current source policies

### Opportunities Corners

Intent:
- accept concrete article pages for real programs/opportunities
- reject category and policy pages early

Examples of accepted URL signals:
- year-specific article URLs
- URLs containing `hackathon`, `competition`, `conference`, `grant`, `fellowship`, `program`, `training`, `volunteer`

Examples of rejected URL signals:
- `/category/`
- `/tag/`
- `/privacy-policy`
- `/cookie-policy`
- `/terms-and-conditions`
- `/about-us`
- `/contact-us`

### F6S

Intent:
- prefer program-like opportunities
- avoid generic platform utility pages

Examples of accepted URL signals:
- `/programs/`
- `/accelerators/`
- selected company/program URLs with opportunity language

Examples of rejected URL signals:
- `/jobs`
- `/events`
- `/blog`
- `/privacy`
- `/terms`
- `/about`
- `/contact`

## How to add a new source

1. Add a `SourceConfig` entry in [src/eumyo_api/ingestion/default_sources.py](/Users/mho/clauding/eumyo/src/eumyo_api/ingestion/default_sources.py).
2. Start strict, not broad.
3. Define:
   - allowed domains
   - 2-5 URL patterns that strongly indicate real opportunities
   - explicit deny patterns for policy/category/tag/about/contact pages
   - keyword policy for pages that survive URL filtering
4. Add tests for link filtering and validation behavior.
5. Run a limited ingestion pass first.
6. Review false positives before widening the rules.

## Operating commands

Run a one-off pipeline pass:

```bash
source .venv/bin/activate
./scripts/run_pipeline_once.py https://opportunitiescorners.com --max-links 25
```

Backfill stored locations:

```bash
make backfill-locations
```

Run the full local MVP:

```bash
make dev-mvp
```

## What “good quality” means for auto-ingested rows

For now, an auto-accepted row should satisfy all of the following:
- page is from a known or explicitly allowed source domain
- URL and title do not look like a policy/category/navigation page
- page has enough text to produce title and summary
- opportunity type is recognized
- deadlines and ages are internally consistent
- location can be resolved at least to country level when possible

## What should move next

The current rule layer is necessary, but not sufficient.
The next quality step should be a learned relevance scorer that outputs a calibrated confidence and supports a review band.
That recommendation is detailed in:
- [docs/relevance-evaluation-research.md](/Users/mho/clauding/eumyo/docs/relevance-evaluation-research.md)
