# EUMYO Frontend Shell (EUMYO-133)

## Run

```bash
cd frontend
npm install
export EUMYO_API_BASE_URL=http://localhost:8000/api/v1
export NEXT_PUBLIC_GOOGLE_MAPS_API_KEY=your_key_here
npm run dev
```

Open `http://localhost:3000`.

For API testing GUI, open `http://localhost:3000/mvp-test`.

If admin actions return `Invalid bearer token`, start backend with `.env` loaded
(for local defaults use `cp ../.env.example ../.env` and run `make dev-mvp` from repo root).
