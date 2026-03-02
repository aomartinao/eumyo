#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(git rev-parse --show-toplevel 2>/dev/null || true)"
if [[ -z "$ROOT_DIR" ]]; then
  echo "Error: run this script inside a git repository." >&2
  exit 1
fi

PARENT_DIR="$(dirname "$ROOT_DIR")"
REPO_NAME="$(basename "$ROOT_DIR")"

if [[ $# -gt 0 ]]; then
  if [[ "$1" == "--parent" && -n "${2:-}" ]]; then
    PARENT_DIR="$2"
  else
    echo "Usage: ./scripts/swarm_worktree_status.sh [--parent <path>]" >&2
    exit 1
  fi
fi

agents=(
  "orchestrator"
  "ingestion"
  "nlp-data"
  "geo-dedup"
  "api-search"
  "frontend"
  "ops-qa"
)

printf '%-14s | %-8s | %-36s | %s\n' "agent" "state" "branch" "path"
printf '%-14s-+-%-8s-+-%-36s-+-%s\n' "--------------" "--------" "------------------------------------" "----------------------------------------"

for agent in "${agents[@]}"; do
  path="$PARENT_DIR/$REPO_NAME-$agent"

  if [[ ! -d "$path" ]] || ! git -C "$path" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    printf '%-14s | %-8s | %-36s | %s\n' "$agent" "missing" "-" "$path"
    continue
  fi

  branch="$(git -C "$path" branch --show-current)"
  dirty_count="$(git -C "$path" status --porcelain | wc -l | tr -d ' ')"

  if [[ "$dirty_count" == "0" ]]; then
    state="clean"
  else
    state="dirty($dirty_count)"
  fi

  printf '%-14s | %-8s | %-36s | %s\n' "$agent" "$state" "$branch" "$path"
done
