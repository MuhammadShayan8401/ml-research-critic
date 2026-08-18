# Architecture

## Overview

ML Research Critic is a three-tier application: a React/Vite frontend,
a FastAPI backend, and Gemini as the reasoning engine, grounded by a
local keyword-retrieval system over the `knowledge/` folder. There is
no database and no authentication layer -- state lives entirely in the
browser tab for a single critique session.

## Data flow

```
┌─────────────┐        POST /api/critique         ┌──────────────────┐
│   React UI   │  { "idea": "..." }  ─────────────▶│  FastAPI backend  │
│ (IdeaForm)   │                                    │  (routes/critique) │
└─────────────┘                                    └────────┬─────────┘
       ▲                                                     │
       │                                          1. Validate via
       │                                             CritiqueRequest
       │                                             (Pydantic)
       │                                                     │
       │                                                     ▼
       │                                          2. retrieve(idea)
       │                                             (app/agent/retrieval.py)
       │                                             - load knowledge/*.txt,
       │                                               *.md, *.pdf
       │                                             - chunk with overlap
       │                                             - score by keyword
       │                                               overlap vs. idea
       │                                             - return top-K chunks
       │                                                     │
       │                                                     ▼
       │                                          3. build_user_prompt()
       │                                             (app/agent/prompts.py)
       │                                             - SYSTEM_PROMPT (critic
       │                                               persona + rules)
       │                                             - idea + retrieved
       │                                               chunks, or an explicit
       │                                               "nothing retrieved"
       │                                               note if empty
       │                                                     │
       │                                                     ▼
       │                                          4. generate_critique_json()
       │                                             (app/services/gemini.py)
       │                                             - calls Gemini with
       │                                               response_mime_type=
       │                                               "application/json"
       │                                             - maps SDK/network
       │                                               failures to GeminiError
       │                                                     │
       │                                                     ▼
       │                                          5. Parse + validate
       │                                             (app/agent/critic.py)
       │                                             - strip stray markdown
       │                                               fences defensively
       │                                             - json.loads()
       │                                             - attach retrieved_sources
       │                                               from step 2 (never from
       │                                               the model's own output)
       │                                             - validate against
       │                                               CritiqueResponse
       │                                                     │
       │            structured CritiqueResponse JSON         │
       └─────────────────────────────────────────────────────┘
                (rendered as VerdictStamp + SectionCards)
```

## Why retrieval never trusts the model for its own sources

`retrieved_sources` in the final response is built exclusively from
the `ScoredChunk` list that `retrieve()` actually returned to the
prompt -- not from anything Gemini says about its sources. This is a
deliberate guardrail against the agent fabricating citations: even if
a prompt-injected or malformed model response claimed to have used a
file that was never retrieved, the backend would not surface that
claim as a "retrieved source."

## Why keyword retrieval instead of embeddings

The project scope explicitly avoids paid vector databases and
unnecessary infrastructure for the MVP. A personal knowledge base of a
few dozen research-notes files doesn't need approximate nearest-neighbor
search -- a normalized token-overlap score over paragraph-based chunks
is enough to reliably surface relevant notes (and, just as importantly,
to reliably surface *nothing* when nothing is relevant, which matters
for not hallucinating grounding). See `backend/app/agent/retrieval.py`.

If the knowledge base grows large enough that keyword overlap misses
paraphrased or synonymous matches, the natural upgrade path is a local
embedding model (e.g. `sentence-transformers` running on CPU) behind
the same `retrieve()` function signature -- callers (`critic.py`)
wouldn't need to change.

## Why the backend, not the frontend, owns the Gemini call

The Gemini API key only ever lives in `backend/.env` and is read by
`app/config.py`. The frontend has no code path that could reach the
key: it only ever calls `POST /api/critique` on the FastAPI backend
(`frontend/src/services/api.js`), and CORS is restricted to configured
origins. This satisfies the "never expose the Gemini API key to the
frontend" guardrail.

## Error handling strategy

Every layer that can fail maps its failure to a specific, user-safe
message rather than letting a raw exception propagate:

| Failure | Where it's caught | What the user sees |
|---|---|---|
| Empty/too-short idea | `CritiqueRequest` validator | 422 with a specific message |
| No `GEMINI_API_KEY` set | `services/gemini.py` → `GeminiError` | 502, "GEMINI_API_KEY is not set..." |
| Invalid API key | `services/gemini.py` → `GeminiError` | 502, "API key was rejected..." |
| Gemini rate limit / quota | `services/gemini.py` → `GeminiError` | 502, "rate limit or quota exceeded..." |
| Gemini returns empty text | `services/gemini.py` → `GeminiError` | 502, "returned an empty response" |
| Malformed/non-JSON model output | `agent/critic.py` → `CritiqueError` | 502, "could not be parsed..." |
| Response doesn't match schema | `agent/critic.py` → `CritiqueError` | 502, "didn't match the expected format..." |
| Anything else unexpected | `main.py` global exception handler | 500, generic message, full trace only in server logs |
| Backend unreachable from browser | `frontend/src/services/api.js` | Inline banner, "Can't reach the backend..." |

## Frontend structure

- `pages/HomePage.jsx` — owns request state (submitting/error/result),
  runs a `/api/health` check on mount to warn early if the backend or
  Gemini key isn't configured.
- `components/IdeaForm.jsx` — input + client-side length validation.
- `components/CritiqueResult.jsx` — assembles the 11 `SectionCard`s plus
  the `VerdictStamp` and `SourcesList` from one `CritiqueResponse`.
- `components/SectionCard.jsx` — generic renderer for a string-or-list
  critique field; renders "Nothing flagged here" instead of an empty
  box when a field is empty.
- `services/api.js` — the only module that calls `fetch`; everything
  else is presentational.
