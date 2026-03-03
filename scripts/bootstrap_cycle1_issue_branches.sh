#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(git rev-parse --show-toplevel 2>/dev/null || true)"
if [[ -z "$ROOT_DIR" ]]; then
  echo "Error: run this script inside a git repository." >&2
  exit 1
fi

BASE_BRANCH="main"
PARENT_DIR="$(dirname "$ROOT_DIR")"
REPO_NAME="$(basename "$ROOT_DIR")"
DRY_RUN=0

if [[ "${1:-}" == "--dry-run" ]]; then
  DRY_RUN=1
fi

ensure_branch_in_worktree() {
  local worktree_path="$1"
  local branch="$2"

  if [[ ! -d "$worktree_path" ]] || ! git -C "$worktree_path" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    echo "Error: worktree missing: $worktree_path" >&2
    exit 1
  fi

  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[dry-run] git -C $worktree_path fetch origin"
    echo "[dry-run] create/switch branch $branch from origin/$BASE_BRANCH"
    echo "[dry-run] git -C $worktree_path push -u origin $branch"
    return
  fi

  git -C "$worktree_path" fetch origin

  if git -C "$worktree_path" show-ref --verify --quiet "refs/heads/$branch"; then
    git -C "$worktree_path" checkout "$branch"
  elif git -C "$worktree_path" ls-remote --exit-code --heads origin "$branch" >/dev/null 2>&1; then
    git -C "$worktree_path" checkout -b "$branch" --track "origin/$branch"
  else
    git -C "$worktree_path" checkout -b "$branch" "origin/$BASE_BRANCH"
  fi

  git -C "$worktree_path" push -u origin "$branch"
  echo "ready: $worktree_path -> $branch"
}

ensure_branch_in_worktree "$PARENT_DIR/$REPO_NAME-orchestrator" "codex/EUMYO-101-monorepo-ci-environments"
ensure_branch_in_worktree "$PARENT_DIR/$REPO_NAME-ingestion" "codex/EUMYO-106-static-crawler-workers"
ensure_branch_in_worktree "$PARENT_DIR/$REPO_NAME-nlp-data" "codex/EUMYO-113-html-structured-extraction"
ensure_branch_in_worktree "$PARENT_DIR/$REPO_NAME-geo-dedup" "codex/EUMYO-121-geocoding-region-normalization"
ensure_branch_in_worktree "$PARENT_DIR/$REPO_NAME-api-search" "codex/EUMYO-129-public-api-v1"
ensure_branch_in_worktree "$PARENT_DIR/$REPO_NAME-frontend" "codex/EUMYO-133-nextjs-app-shell"
ensure_branch_in_worktree "$PARENT_DIR/$REPO_NAME-ops-qa" "codex/EUMYO-111-crawler-observability-dashboards"
