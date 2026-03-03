#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(git rev-parse --show-toplevel 2>/dev/null || true)"
if [[ -z "$ROOT_DIR" ]]; then
  echo "Error: run this script inside a git repository." >&2
  exit 1
fi

PARENT_DIR="$(dirname "$ROOT_DIR")"
REPO_NAME="$(basename "$ROOT_DIR")"
REPO="aomartinao/eumyo"

agents=(
  "orchestrator"
  "ingestion"
  "nlp-data"
  "geo-dedup"
  "api-search"
  "frontend"
  "ops-qa"
)

printf '%-14s | %-45s | %-8s | %-18s | %s\n' "agent" "branch" "pr" "ci" "url"
printf '%-14s-+-%-45s-+-%-8s-+-%-18s-+-%s\n' "--------------" "---------------------------------------------" "--------" "------------------" "-----------------------------------------------"

for agent in "${agents[@]}"; do
  wt="$PARENT_DIR/$REPO_NAME-$agent"

  if [[ ! -d "$wt" ]] || ! git -C "$wt" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    printf '%-14s | %-45s | %-8s | %-18s | %s\n' "$agent" "(missing worktree)" "-" "-" "-"
    continue
  fi

  branch="$(git -C "$wt" branch --show-current)"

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

  printf '%-14s | %-45s | %-8s | %-18s | %s\n' "$agent" "$branch" "$pr_summary" "$ci_summary" "$url"
done
