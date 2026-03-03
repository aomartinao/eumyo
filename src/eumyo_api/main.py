from __future__ import annotations

from fastapi import FastAPI

from eumyo_api.api.routes import router as opportunities_router
from eumyo_api.api.review_routes import router as review_router

app = FastAPI(title="EUMYO API", version="0.1.0")


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(opportunities_router)


app.include_router(review_router)
