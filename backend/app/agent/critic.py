"""
The critic agent itself: wires together retrieval, prompt-building,
the Gemini call, and response parsing into one function -
`run_critique()` - used by the /api/critique route.
"""

from __future__ import annotations

import json
import re

from app.agent.prompts import SYSTEM_PROMPT, build_user_prompt
from app.agent.retrieval import retrieve
from app.config import get_settings
from app.models import CritiqueResponse, RetrievedSource
from app.services.gemini import GeminiError, generate_critique_json

_JSON_FENCE_RE = re.compile(r"^```(?:json)?\s*|\s*```$", re.MULTILINE)


class CritiqueError(Exception):
    """Raised when the critique pipeline cannot produce a usable result.
    The message is safe to surface directly to the frontend."""


def _clean_json_text(raw: str) -> str:
    """Strip markdown code fences if the model added them despite
    instructions not to, and trim to the outermost JSON object."""
    text = _JSON_FENCE_RE.sub("", raw).strip()

    # If there's leading/trailing prose around the JSON object, extract
    # the outermost {...} span defensively.
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        text = text[start:end + 1]
    return text


def _parse_model_json(raw: str) -> dict:
    cleaned = _clean_json_text(raw)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise CritiqueError(
            "The model's response could not be parsed as structured JSON. "
            "Try rephrasing your idea, or try again."
        ) from exc


def run_critique(idea: str) -> CritiqueResponse:
    """Run the full pipeline: retrieve -> prompt -> Gemini -> validate.

    Raises CritiqueError (bad/unparseable model output) or GeminiError
    (API-level failure) -- the route layer maps both to clean HTTP errors.
    """
    settings = get_settings()

    scored_chunks = retrieve(idea, top_k=settings.retrieval_top_k)
    user_prompt = build_user_prompt(idea, scored_chunks)

    raw_response = generate_critique_json(SYSTEM_PROMPT, user_prompt)
    data = _parse_model_json(raw_response)

    # Only ever report sources that were genuinely retrieved from disk --
    # never let the model's own output determine what "retrieved_sources"
    # contains, so we can't accidentally fabricate a citation.
    data["retrieved_sources"] = [
        RetrievedSource(
            filename=sc.chunk.filename,
            snippet=(sc.chunk.text[:220] + "...") if len(sc.chunk.text) > 220 else sc.chunk.text,
        ).model_dump()
        for sc in scored_chunks
    ]

    try:
        return CritiqueResponse.model_validate(data)
    except Exception as exc:  # noqa: BLE001
        raise CritiqueError(
            "The model's response didn't match the expected critique format. "
            "Try again -- if this keeps happening, the model may need a smaller "
            "or more specific prompt."
        ) from exc
