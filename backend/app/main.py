"""
FastAPI entrypoint for the ML Research Critic backend.

Run with:
    uvicorn app.main:app --reload --port 8000
(from inside the backend/ directory, with the virtualenv active)
"""

import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.routes.critique import router as critique_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ml_research_critic")

settings = get_settings()

app = FastAPI(
    title="ML Research Critic API",
    description="Skeptical AI critique for ML/AI research ideas, grounded in local research notes.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.include_router(critique_router, prefix="/api")


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Last-resort safety net: never let a raw stack trace reach the client."""
    logger.exception("Unhandled exception on %s", request.url.path)
    return JSONResponse(
        status_code=500,
        content={"error": "internal_error", "detail": "An unexpected server error occurred."},
    )


@app.get("/api/health")
def health() -> dict:
    """Simple liveness + config check the frontend can use to detect
    an unreachable or misconfigured backend before the user submits an idea."""
    return {
        "status": "ok",
        "gemini_configured": settings.gemini_configured,
        "gemini_model": settings.gemini_model,
    }
