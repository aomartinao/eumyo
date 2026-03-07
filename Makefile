.PHONY: help setup test lint security run-api run-pipeline run-sitemap-batch backfill-locations dev-mvp swarm-status

help:
	@echo "Targets:"
	@echo "  setup         Create venv and install dev dependencies"
	@echo "  test          Run test suite"
	@echo "  lint          Run local lint checks"
	@echo "  security      Run local security checks used in CI"
	@echo "  run-api       Start local API server"
	@echo "  run-pipeline  Run one ingestion pipeline pass (SOURCE_URL required)"
	@echo "  run-sitemap-batch  Run sitemap-driven ingestion batch (SITEMAP_URL required)"
	@echo "  backfill-locations  Resolve and persist opportunity locations in Postgres"
	@echo "  dev-mvp       Start API + frontend for MVP testing"
	@echo "  swarm-status  Show branch/dirty status for all swarm worktrees"

setup:
	python3 -m venv .venv
	. .venv/bin/activate && pip install -e ".[dev]"

test:
	. .venv/bin/activate && pytest

lint:
	@if command -v actionlint >/dev/null 2>&1; then actionlint; else echo "actionlint not installed"; fi
	@if command -v yamllint >/dev/null 2>&1; then yamllint .; else echo "yamllint not installed"; fi
	@if command -v markdownlint-cli2 >/dev/null 2>&1; then markdownlint-cli2 "**/*.md"; else echo "markdownlint-cli2 not installed"; fi

security:
	@if command -v gitleaks >/dev/null 2>&1; then gitleaks detect --source .; else echo "gitleaks not installed"; fi
	@if command -v trivy >/dev/null 2>&1; then trivy fs --severity HIGH,CRITICAL .; else echo "trivy not installed"; fi

run-api:
	./scripts/dev_api.sh

run-pipeline:
	@if [ -z "$(SOURCE_URL)" ]; then echo "Usage: make run-pipeline SOURCE_URL=https://example.org"; exit 1; fi
	. .venv/bin/activate && ./scripts/run_pipeline_once.py "$(SOURCE_URL)"

run-sitemap-batch:
	@if [ -z "$(SITEMAP_URL)" ]; then echo "Usage: make run-sitemap-batch SITEMAP_URL=https://example.org/sitemap.xml"; exit 1; fi
	. .venv/bin/activate && ./scripts/run_sitemap_batch_ingestion.py "$(SITEMAP_URL)" $(ARGS)

backfill-locations:
	. .venv/bin/activate && ./scripts/backfill_opportunity_locations.py

dev-mvp:
	./scripts/dev_mvp.sh

swarm-status:

infra-up:
	docker compose up -d

infra-down:
	docker compose down

infra-logs:
	docker compose logs -f --tail=100
	./scripts/swarm_worktree_status.sh
