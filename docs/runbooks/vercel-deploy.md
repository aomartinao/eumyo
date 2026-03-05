# Vercel Deployment (Frontend)

This repo now supports automatic Vercel deployments from GitHub Actions.

## What deploys

- `pull_request` touching `frontend/**`: Vercel Preview deployment.
- `push` to `main` touching `frontend/**`: Vercel Production deployment.

Workflow file: `.github/workflows/vercel-deploy.yml`

## One-time setup

1. In Vercel, import this GitHub repository.
2. Set project Root Directory to `frontend`.
3. In Vercel Project Settings -> Environment Variables, add:
- `EUMYO_API_BASE_URL` (your deployed backend API base, for example `https://api.example.com/api/v1`)
- `NEXT_PUBLIC_GOOGLE_MAPS_API_KEY` (optional, enables Google Maps tiles)
4. In GitHub repo settings -> Secrets and variables -> Actions, add:
- `VERCEL_TOKEN`
- `VERCEL_ORG_ID`
- `VERCEL_PROJECT_ID`

## How to get Vercel IDs

Option A (dashboard):
- `VERCEL_ORG_ID` and `VERCEL_PROJECT_ID` are visible in Vercel project settings.

Option B (CLI):
1. Run `vercel link` in `frontend/` locally.
2. Read `.vercel/project.json` for `orgId` and `projectId`.

## Behavior

- PRs get a preview URL comment automatically.
- Merges to `main` trigger production deployment.
- If Vercel GitHub secrets are missing, Vercel jobs are skipped (CI does not fail).
