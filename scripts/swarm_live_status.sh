#!/usr/bin/env bash
set -euo pipefail

REPO="aomartinao/eumyo"

agents=(
  "orchestrator|codex/EUMYO-101-monorepo-ci-environments"
  "ingestion|codex/EUMYO-106-static-crawler-workers"
  "nlp-data|codex/EUMYO-113-html-structured-extraction"
  "geo-dedup|codex/EUMYO-121-geocoding-region-normalization"
  "api-search|codex/EUMYO-129-public-api-v1"
  "frontend|codex/EUMYO-133-nextjs-app-shell"
  "ops-qa|codex/EUMYO-111-crawler-observability-dashboards"
)

printf '%-14s | %-45s | %-8s | %-10s | %s\n' "agent" "branch" "pr" "ci" "url"
printf '%-14s-+-%-45s-+-%-8s-+-%-10s-+-%s\n' "--------------" "---------------------------------------------" "--------" "----------" "-----------------------------------------------"

for entry in "${agents[@]}"; do
  agent="${entry%%|*}"
  branch="${entry#*|}"

  pr_info="$(gh pr list --repo "$REPO" --head "$branch" --limit 1 --json number,url,state --jq 'if length==0 then "-|-|none" else (.[] | (.number|tostring)+"|"+.url+"|"+.state) end')"
  pr_number="${pr_info%%|*}"
  rest="${pr_info#*|}"
  pr_url="${rest%%|*}"
  pr_state="${rest##*|}"

  run_info="$(gh run list --repo "$REPO" --branch "$branch" --limit 1 --json status,conclusion,url --jq 'if length==0 then "none|-|-" else (.[] | .status+"|"+(.conclusion // "-")+"|"+.url) end')"
  run_status="${run_info%%|*}"
  run_rest="${run_info#*|}"
  run_conclusion="${run_rest%%|*}"
  run_url="${run_rest#*|}"

  ci_summary="$run_status/$run_conclusion"
  if [[ "$pr_state" == "OPEN" && "$pr_number" != "-" ]]; then
    pr_summary="#${pr_number}"
    url="$pr_url"
  else
    pr_summary="-"
    url="$run_url"
  fi

  printf '%-14s | %-45s | %-8s | %-10s | %s\n' "$agent" "$branch" "$pr_summary" "$ci_summary" "$url"
done
