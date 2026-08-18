"""
Thin wrapper around the Gemini API.

This is the only module that imports the Google GenAI SDK. Everything
else in the backend talks to `generate_critique_json()`, which returns
raw text (expected to be a JSON string) or raises a `GeminiError`.

Uses the unified `google-genai` SDK (`google.genai`), which is the
current recommended client for the Gemini API.
"""

from __future__ import annotations

from google import genai
from google.genai import types

from app.config import get_settings


class GeminiError(Exception):
    """Raised for any Gemini API failure: missing/invalid key, network
    error, or an unusable response. The message is safe to show to the
    end user (no stack traces, no key material)."""


def _get_client() -> genai.Client:
    settings = get_settings()
    if not settings.gemini_configured:
        raise GeminiError(
            "GEMINI_API_KEY is not set on the server. Add it to backend/.env "
            "and restart the backend."
        )
    return genai.Client(api_key=settings.gemini_api_key)


def generate_critique_json(system_prompt: str, user_prompt: str) -> str:
    """Call Gemini and return the raw text response (expected to be JSON).

    Raises GeminiError on any failure so the route layer can turn it
    into a clean HTTP error instead of a raw stack trace.
    """
    settings = get_settings()
    client = _get_client()

    try:
        response = client.models.generate_content(
            model=settings.gemini_model,
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                response_mime_type="application/json",
                temperature=0.4,
            ),
        )
    except Exception as exc:  # noqa: BLE001 - we deliberately funnel every
        # SDK/network failure into one clean, user-safe error type.
        message = str(exc)
        if "API_KEY_INVALID" in message or "API key not valid" in message:
            raise GeminiError(
                "The Gemini API key was rejected. Double-check GEMINI_API_KEY in "
                "backend/.env."
            ) from exc
        if "429" in message or "RESOURCE_EXHAUSTED" in message:
            raise GeminiError(
                "Gemini rate limit or quota exceeded. Wait a moment and try again."
            ) from exc
        raise GeminiError(f"Gemini API request failed: {message}") from exc

    text = getattr(response, "text", None)
    if not text or not text.strip():
        raise GeminiError("Gemini returned an empty response.")

    return text
