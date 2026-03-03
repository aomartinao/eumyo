# Crawler Observability Runbook (EUMYO-111)

## Metrics contract

Crawler services should publish these metrics:
- `eumyo_crawler_jobs_total{status="success|error"}`
- `eumyo_crawler_queue_backlog`
- `eumyo_crawler_stale_sources`
- `eumyo_crawler_duration_seconds_bucket`

## Alert handling

1. `EumyoCrawlerSuccessRateLow`
- Check recent deploys and source-specific error spikes.
- Verify network/DNS issues and upstream source outages.

2. `EumyoCrawlerQueueBacklogHigh`
- Check worker concurrency and queue consumer health.
- Increase workers temporarily if required.

3. `EumyoCrawlerStaleSources`
- Validate scheduler and retry pipeline.
- Prioritize stale high-impact sources for forced recrawl.

## Dashboard

Import JSON from:
- `ops/observability/grafana/crawler_health_dashboard.json`

## SLO baseline

- Crawl success rate: >= 90% (15m rolling)
- Backlog: <= 500 jobs
- Stale sources: <= 25
