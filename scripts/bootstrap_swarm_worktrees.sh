#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'USAGE'
Bootstrap worktrees for the 7-agent EUMYO swarm.

Usage:
  ./scripts/bootstrap_swarm_worktrees.sh [options]

Options:
  --base <branch>                Base branch for new swarm branches (default: main)
  --parent <path>                Parent directory for worktrees (default: parent of repo)
  --prefix <value>               Branch prefix (default: codex/swarm)
  --repo-name <value>            Directory name prefix for worktrees (default: current repo dir)
  --agent-branch <a>=<branch>    Override branch for one agent (repeatable)
  --dry-run                      Print actions without executing
  -h, --help                     Show help

Agents:
  orchestrator, ingestion, nlp-data, geo-dedup, api-search, frontend, ops-qa

Example:
  ./scripts/bootstrap_swarm_worktrees.sh \
    --agent-branch api-search=codex/EUMYO-129-public-api-v1 \
    --agent-branch frontend=codex/EUMYO-134-map-markers
USAGE
}

is_valid_agent() {
  case "$1" in
    orchestrator|ingestion|nlp-data|geo-dedup|api-search|frontend|ops-qa)
      return 0
      ;;
    *)
      return 1
      ;;
  esac
}

set_override_branch() {
  local agent="$1"
  local branch="$2"

  case "$agent" in
    orchestrator) ORCHESTRATOR_BRANCH_OVERRIDE="$branch" ;;
    ingestion) INGESTION_BRANCH_OVERRIDE="$branch" ;;
    nlp-data) NLP_DATA_BRANCH_OVERRIDE="$branch" ;;
    geo-dedup) GEO_DEDUP_BRANCH_OVERRIDE="$branch" ;;
    api-search) API_SEARCH_BRANCH_OVERRIDE="$branch" ;;
    frontend) FRONTEND_BRANCH_OVERRIDE="$branch" ;;
    ops-qa) OPS_QA_BRANCH_OVERRIDE="$branch" ;;
  esac
}

get_override_branch() {
  local agent="$1"

  case "$agent" in
    orchestrator) printf '%s' "$ORCHESTRATOR_BRANCH_OVERRIDE" ;;
    ingestion) printf '%s' "$INGESTION_BRANCH_OVERRIDE" ;;
    nlp-data) printf '%s' "$NLP_DATA_BRANCH_OVERRIDE" ;;
    geo-dedup) printf '%s' "$GEO_DEDUP_BRANCH_OVERRIDE" ;;
    api-search) printf '%s' "$API_SEARCH_BRANCH_OVERRIDE" ;;
    frontend) printf '%s' "$FRONTEND_BRANCH_OVERRIDE" ;;
    ops-qa) printf '%s' "$OPS_QA_BRANCH_OVERRIDE" ;;
    *) printf '' ;;
  esac
}

ROOT_DIR="$(git rev-parse --show-toplevel 2>/dev/null || true)"
if [[ -z "$ROOT_DIR" ]]; then
  echo "Error: run this script inside a git repository." >&2
  exit 1
fi

BASE_BRANCH="main"
PARENT_DIR="$(dirname "$ROOT_DIR")"
REPO_NAME="$(basename "$ROOT_DIR")"
BRANCH_PREFIX="codex/swarm"
DRY_RUN=0

ORCHESTRATOR_BRANCH_OVERRIDE=""
INGESTION_BRANCH_OVERRIDE=""
NLP_DATA_BRANCH_OVERRIDE=""
GEO_DEDUP_BRANCH_OVERRIDE=""
API_SEARCH_BRANCH_OVERRIDE=""
FRONTEND_BRANCH_OVERRIDE=""
OPS_QA_BRANCH_OVERRIDE=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --base)
      BASE_BRANCH="${2:-}"
      shift 2
      ;;
    --parent)
      PARENT_DIR="${2:-}"
      shift 2
      ;;
    --prefix)
      BRANCH_PREFIX="${2:-}"
      shift 2
      ;;
    --repo-name)
      REPO_NAME="${2:-}"
      shift 2
      ;;
    --agent-branch)
      pair="${2:-}"
      if [[ "$pair" != *=* ]]; then
        echo "Error: --agent-branch expects <agent>=<branch>." >&2
        exit 1
      fi
      agent="${pair%%=*}"
      branch="${pair#*=}"
      if ! is_valid_agent "$agent"; then
        echo "Error: unknown agent '$agent'." >&2
        exit 1
      fi
      set_override_branch "$agent" "$branch"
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

if [[ -z "$BASE_BRANCH" || -z "$PARENT_DIR" || -z "$REPO_NAME" || -z "$BRANCH_PREFIX" ]]; then
  echo "Error: required option value is empty." >&2
  exit 1
fi

cd "$ROOT_DIR"

if ! git show-ref --verify --quiet "refs/heads/$BASE_BRANCH"; then
  if git ls-remote --exit-code --heads origin "$BASE_BRANCH" >/dev/null 2>&1; then
    if [[ "$DRY_RUN" -eq 1 ]]; then
      echo "[dry-run] git fetch origin $BASE_BRANCH"
      echo "[dry-run] git branch --track $BASE_BRANCH origin/$BASE_BRANCH"
    else
      git fetch origin "$BASE_BRANCH"
      git branch --track "$BASE_BRANCH" "origin/$BASE_BRANCH" || true
    fi
  else
    echo "Error: base branch '$BASE_BRANCH' not found locally or on origin." >&2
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

for agent in "${agents[@]}"; do
  override_branch="$(get_override_branch "$agent")"
  if [[ -n "$override_branch" ]]; then
    branch="$override_branch"
  else
    branch="$BRANCH_PREFIX-$agent"
  fi

  path="$PARENT_DIR/$REPO_NAME-$agent"

  existing_for_branch="$({
    git worktree list --porcelain | awk -v b="refs/heads/$branch" '
      /^worktree / { w = $2 }
      /^branch / { if ($2 == b) print w }
    '
  } || true)"

  if [[ -n "$existing_for_branch" && "$existing_for_branch" != "$path" ]]; then
    echo "skip: $agent uses branch '$branch' already checked out at '$existing_for_branch'"
    continue
  fi

  if git show-ref --verify --quiet "refs/heads/$branch"; then
    :
  elif git ls-remote --exit-code --heads origin "$branch" >/dev/null 2>&1; then
    if [[ "$DRY_RUN" -eq 1 ]]; then
      echo "[dry-run] git branch --track $branch origin/$branch"
    else
      git branch --track "$branch" "origin/$branch"
    fi
  else
    if [[ "$DRY_RUN" -eq 1 ]]; then
      echo "[dry-run] git branch $branch $BASE_BRANCH"
    else
      git branch "$branch" "$BASE_BRANCH"
    fi
  fi

  if [[ -d "$path" ]] && git -C "$path" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    echo "exists: $agent -> $path ($branch)"
    continue
  fi

  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[dry-run] git worktree add $path $branch"
  else
    git worktree add "$path" "$branch"
    echo "created: $agent -> $path ($branch)"
  fi
done
