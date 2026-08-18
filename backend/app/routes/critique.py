"""
The /api/critique route. Thin by design: validate input, call the
agent pipeline, translate known failure types into clean HTTP errors.
Anything unexpected becomes a generic 500 rather than a leaked
stack trace.
"""

import logging

from fastapi import APIRouter, HTTPException
from pydantic import ValidationError

from app.agent.critic import CritiqueError, run_critique
from app.models import CritiqueRequest, CritiqueResponse
from app.services.gemini import GeminiError

logger = logging.getLogger("ml_research_critic")

router = APIRouter()


@router.post("/critique", response_model=CritiqueResponse)
def critique(request: CritiqueRequest) -> CritiqueResponse:
    try:
        return run_critique(request.idea)
    except GeminiError as exc:
        # Missing/invalid key, quota, network/API failure.
        logger.warning("Gemini error: %s", exc)
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except CritiqueError as exc:
        # Model responded, but the output was unusable (malformed JSON,
        # schema mismatch).
        logger.warning("Critique parsing error: %s", exc)
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except ValidationError as exc:
        # Defensive: request-level validation normally happens before
        # this point via CritiqueRequest, but Pydantic errors here are
        # still reported cleanly rather than as a 500.
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        logger.exception("Unexpected error during critique")
        raise HTTPException(
            status_code=500,
            detail="Something went wrong while generating the critique. Please try again.",
        ) from exc
