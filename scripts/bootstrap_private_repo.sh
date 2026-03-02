#!/usr/bin/env bash
set -euo pipefail

REPO_NAME="${1:-eumyo}"
DEFAULT_BRANCH="main"

if ! command -v gh >/dev/null 2>&1; then
  echo "GitHub CLI (gh) is required." >&2
  exit 1
fi

if ! gh auth status >/dev/null 2>&1; then
  echo "Please run: gh auth login" >&2
  exit 1
fi

if [ ! -d .git ]; then
  git init -b "$DEFAULT_BRANCH"
fi

if ! git config user.name >/dev/null; then
  echo "git user.name is not configured." >&2
  exit 1
fi

if ! git config user.email >/dev/null; then
  echo "git user.email is not configured." >&2
  exit 1
fi

if [ -z "$(git status --porcelain)" ]; then
  echo "No changes to commit."
else
  git add .
  git commit -m "chore: initialize EUMYO swarm protocol and templates"
fi

OWNER="$(gh api user --jq .login)"

if gh repo view "$OWNER/$REPO_NAME" >/dev/null 2>&1; then
  echo "Repo $OWNER/$REPO_NAME already exists."
else
  gh repo create "$OWNER/$REPO_NAME" --private --source=. --remote=origin --push
  echo "Created private repo: https://github.com/$OWNER/$REPO_NAME"
fi

if ! git remote get-url origin >/dev/null 2>&1; then
  git remote add origin "git@github.com:$OWNER/$REPO_NAME.git"
fi

git push -u origin "$DEFAULT_BRANCH"

echo "Done. Private repository is configured and pushed."
