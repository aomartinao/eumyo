# EUMYO

AI-powered opportunity landscape mapping for youth opportunities across Europe.

## What is in this repo

- `docs/swarm-operating-protocol.md`: Multi-agent execution protocol.
- `docs/branching-and-worktrees.md`: Branch, worktree, and merge rules.
- `templates/handoff-template.md`: Required handoff format between agents.
- `templates/issue-template.md`: Linear issue implementation checklist.
- `scripts/bootstrap_private_repo.sh`: Private GitHub repo bootstrap helper.
- `.github/workflows/`: CI, security scanning, and CodeQL workflows.
- `.github/CODEOWNERS`: Default code ownership and review routing.
- `.github/pull_request_template.md`: PR checklist with quality and security gates.

## Quick start

```bash
./scripts/bootstrap_private_repo.sh
```

This initializes git (if needed), creates a private GitHub repository, sets `origin`, and pushes `main`.
