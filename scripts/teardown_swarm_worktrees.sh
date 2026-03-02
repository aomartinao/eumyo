#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'USAGE'
Remove swarm worktrees created for the 7-agent setup.

Usage:
  ./scripts/teardown_swarm_worktrees.sh [options]

Options:
  --parent <path>        Parent directory for worktrees (default: parent of repo)
  --repo-name <value>    Directory name prefix for worktrees (default: current repo dir)
  --force                Force remove worktrees even if dirty
  --delete-branches      Delete local swarm branches after removing worktrees
  --prefix <value>       Swarm branch prefix for deletion (default: codex/swarm)
  --dry-run              Print actions without executing
  -h, --help             Show help
USAGE
}

ROOT_DIR="$(git rev-parse --show-toplevel 2>/dev/null || true)"
if [[ -z "$ROOT_DIR" ]]; then
  echo "Error: run this script inside a git repository." >&2
  exit 1
fi

PARENT_DIR="$(dirname "$ROOT_DIR")"
REPO_NAME="$(basename "$ROOT_DIR")"
FORCE=0
DELETE_BRANCHES=0
BRANCH_PREFIX="codex/swarm"
DRY_RUN=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --parent)
      PARENT_DIR="${2:-}"
      shift 2
      ;;
    --repo-name)
      REPO_NAME="${2:-}"
      shift 2
      ;;
    --force)
      FORCE=1
      shift
      ;;
    --delete-branches)
      DELETE_BRANCHES=1
      shift
      ;;
    --prefix)
      BRANCH_PREFIX="${2:-}"
      shift 2
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Error: unknown option: $1" >&2
      usage
      exit 1
      ;;
  esac
done

if [[ -z "$PARENT_DIR" || -z "$REPO_NAME" || -z "$BRANCH_PREFIX" ]]; then
  echo "Error: required option value is empty." >&2
  exit 1
fi

cd "$ROOT_DIR"

agents=(
  "orchestrator"
  "ingestion"
  "nlp-data"
  "geo-dedup"
  "api-search"
  "frontend"
  "ops-qa"
)

for agent in "${agents[@]}"; do
  path="$PARENT_DIR/$REPO_NAME-$agent"
  branch="$BRANCH_PREFIX-$agent"

  if [[ -d "$path" ]] && git -C "$path" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    if [[ "$DRY_RUN" -eq 1 ]]; then
      if [[ "$FORCE" -eq 1 ]]; then
        echo "[dry-run] git worktree remove --force $path"
      else
        echo "[dry-run] git worktree remove $path"
      fi
    else
      if [[ "$FORCE" -eq 1 ]]; then
        git worktree remove --force "$path"
      else
        git worktree remove "$path"
      fi
      echo "removed: $path"
    fi
  else
    echo "skip: worktree missing for $agent at $path"
  fi

  if [[ "$DELETE_BRANCHES" -eq 1 ]]; then
    if git show-ref --verify --quiet "refs/heads/$branch"; then
      if [[ "$DRY_RUN" -eq 1 ]]; then
        echo "[dry-run] git branch -D $branch"
      else
        git branch -D "$branch"
        echo "deleted branch: $branch"
      fi
    else
      echo "skip: branch missing $branch"
    fi
  fi
done
