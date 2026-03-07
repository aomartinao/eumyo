# Vercel Deployment (Native GitHub Integration)

## Deployment model

This project uses Vercel's native GitHub integration.
There is no custom GitHub Actions deploy workflow for Vercel.

Expected behavior:
- pull requests get Vercel preview deployments
- pushes/merges to `main` get production deployments

## One-time setup

1. In Vercel, import the GitHub repository.
2. Set the Root Directory to `frontend`.
3. Add environment variables in:
   `Project -> Settings -> Environment Variables`

Required variables:
- `EUMYO_API_BASE_URL`

Optional variables:
- `NEXT_PUBLIC_GOOGLE_MAPS_API_KEY`

## Notes

- You do not need GitHub Actions secrets like `VERCEL_TOKEN`, `VERCEL_ORG_ID`, or `VERCEL_PROJECT_ID` for this setup.
- If backend URLs differ between preview and production, configure the variables per Vercel environment.
- Frontend changes should still go through PRs so preview deployments remain reviewable.

## Troubleshooting

### Preview deploy did not appear

Check:
- the repo is connected to the correct Vercel project
- the Vercel GitHub app has access to the repository
- the PR includes frontend changes

### Production deploy points to the wrong API

Check the Vercel environment variables for the `Production` environment and verify `EUMYO_API_BASE_URL`.

### Google Maps does not render

Check that `NEXT_PUBLIC_GOOGLE_MAPS_API_KEY` is present in Vercel and that the key allows requests from the deployed domain.
