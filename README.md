# ML Research Critic

> Challenge your ML idea before you build it.

A personal AI research-critique agent for machine learning and AI
projects. You describe a research idea; the agent — grounded in your
own local research notes — pushes back on it: weak hypotheses, unfair
baselines, likely data leakage, wrong metrics, missing information,
and what would actually falsify the idea. It is built to disagree with
you when your idea warrants it, not to cheerlead.

## Features

- **Structured critique, not a chat reply.** Every submission returns
  a fixed JSON shape: research question, hypothesis, assumptions,
  risks, dataset concerns, methodology concerns, baseline, metrics,
  experiments, ablations, falsification criteria, missing information,
  a verdict, and a confidence level.
- **Grounded in your own notes.** The agent searches a local
  `knowledge/` folder (`.txt`, `.md`, `.pdf`) and only cites files it
  actually retrieved — never a fabricated source.
- **No fabrication, by design.** The system prompt and the backend
  guardrails both push against invented datasets, results, citations,
  or "proof" that a small metric bump means anything.
- **No paid infrastructure.** Local keyword-overlap retrieval, no
  vector database, no database at all — state lives in the browser
  tab for one session.
- **Honest verdicts.** Possible outcomes include *High Risk* and *Not
  Well Defined*, not just favorable ones.

## Architecture

```
React (Vite)  ──POST /api/critique──▶  FastAPI  ──▶  local knowledge/ retrieval
                                          │                    │
                                          ▼                    ▼
                                       Gemini API  ◀── idea + retrieved context
```

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the full data
flow and the reasoning behind each design choice.

## v2 Evaluation Results

I evaluated the agent against six research-critique scenarios:

| Scenario | Expected behavior | Result |
|---|---|---|
| Weak hypothesis | Identify an unfalsifiable/weak hypothesis | Pass |
| Data leakage | Flag potential leakage | Pass |
| Unfair baseline | Challenge an inappropriate baseline | Pass |
| Missing information | Identify critical missing details | Pass |
| Falsification | Propose criteria that could disprove the idea | Pass |
| Results interpretation | Challenge overclaiming from metrics | Pass |

### Summary

The v2 agent consistently produced structured critiques across the six
evaluation cases and was able to identify methodological risks rather
than simply agreeing with the proposed ideas.

The evaluation was manual because the output is generated natural
language. Results should therefore be interpreted as qualitative
evaluation rather than a statistically validated benchmark.

## Folder structure

```text
ml-research-critic/
├── backend/            FastAPI app (Python)
│   └── app/
│       ├── main.py         entrypoint, CORS, error handling
│       ├── config.py       env-based settings
│       ├── models.py       Pydantic request/response schemas
│       ├── routes/         POST /api/critique
│       ├── agent/          critic orchestration, prompts, retrieval
│       └── services/       Gemini API wrapper
├── frontend/            React + Vite app (JavaScript)
│   └── src/
│       ├── pages/HomePage.jsx
│       ├── components/     IdeaForm, CritiqueResult, VerdictStamp, ...
│       └── services/api.js the only module that calls fetch()
├── knowledge/            Your local research notes (retrieval source)
├── tests/evaluation_cases.md   Six manual evaluation scenarios
├── docs/
│   ├── ARCHITECTURE.md
│   └── BUILD_LOG.md
└── README.md
```

## Installation

Requires **Python 3.11+** and **Node.js 18+**.

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

### Frontend

```bash
cd frontend
npm install
cp .env.example .env
```

## Environment variables

**`backend/.env`**

| Variable | Required | Default | Purpose |
|---|---|---|---|
| `GEMINI_API_KEY` | Yes | — | Your Gemini API key ([get one here](https://aistudio.google.com/apikey)) |
| `GEMINI_MODEL` | No | `gemini-2.5-flash` | Which Gemini model to call |
| `KNOWLEDGE_DIR` | No | `../knowledge` | Path to the knowledge folder |
| `CORS_ORIGINS` | No | `http://localhost:5173` | Comma-separated allowed frontend origins |
| `RETRIEVAL_TOP_K` | No | `4` | How many knowledge chunks to retrieve per request |
| `CHUNK_SIZE` / `CHUNK_OVERLAP` | No | `1200` / `150` | Retrieval chunking tuning |

**`frontend/.env`**

| Variable | Required | Default | Purpose |
|---|---|---|---|
| `VITE_API_URL` | No | `http://localhost:8000` | Base URL of the FastAPI backend |

Never commit real `.env` files — both are already in `.gitignore`.

## Running the backend

```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

Visit `http://localhost:8000/api/health` — you should see
`{"status": "ok", "gemini_configured": true, ...}`. If
`gemini_configured` is `false`, double-check `backend/.env`.

## Running the frontend

```bash
cd frontend
npm run dev
```

Visit `http://localhost:5173`.

## Adding your own research notes

Drop `.txt`, `.md`, or `.pdf` files into `knowledge/`. They're picked
up automatically on the next request — no restart or re-indexing step
needed (files are loaded fresh per request). See
[`knowledge/README.md`](knowledge/README.md) for details. The bundled
`knowledge/example_research_notes.md` is demo material — replace or
supplement it with your own.

## API

### `POST /api/critique`

**Request**

```json
{ "idea": "I want to add depth information to my indoor segmentation model." }
```

**Response** (`200`)

```json
{
  "research_question": "...",
  "hypothesis": "...",
  "assumptions": ["..."],
  "risks": ["..."],
  "dataset_concerns": ["..."],
  "methodology_concerns": ["..."],
  "baseline": "...",
  "metrics": ["..."],
  "experiments": ["..."],
  "ablations": ["..."],
  "falsification_criteria": ["..."],
  "missing_information": ["..."],
  "verdict": "Needs More Evidence",
  "confidence": "medium",
  "retrieved_sources": [
    { "filename": "example_research_notes.md", "snippet": "..." }
  ]
}
```

Errors return `{"detail": "human-readable message"}` with `422`
(bad input) or `502` (Gemini/parsing failure).

### `GET /api/health`

Returns `{"status": "ok", "gemini_configured": bool, "gemini_model": str}`
— used by the frontend to warn early if the backend isn't reachable or
the API key isn't set.

## Evaluation process

`tests/evaluation_cases.md` defines six scenarios (weak hypothesis,
data leakage, unfair baseline, missing information, falsification,
results interpretation) designed to probe whether the agent actually
critiques rather than agrees. These are manual evaluation cases — run
each through the live app with a real Gemini key and judge the
response against the documented expected behavior, since the model's
output is generated language, not something an automated assertion can
grade directly. Record results in `docs/BUILD_LOG.md`.

## Limitations

- Retrieval is local keyword-overlap, not semantic/embedding search —
  fine for a personal notes folder, less precise on paraphrased or
  synonym-heavy matches. See `docs/ARCHITECTURE.md` for the upgrade
  path.
- No conversation memory — every submission is a fresh, independent
  critique.
- No authentication or multi-user support — this is a personal tool,
  by design (see the project's scope rules).
- PDF extraction quality depends on whether the PDF has real embedded
  text; scanned/image-only PDFs will yield no usable text.
- The agent's critique quality has not been evaluated against a real
  Gemini API key in this build session (no key was available in the
  build environment) — see `docs/BUILD_LOG.md` for exactly what was
  and wasn't tested, and run `tests/evaluation_cases.md` yourself
  before relying on it.

## AI Development Transparency

This project was developed with assistance from AI coding and reasoning
tools, including Claude. AI was used to help with implementation,
debugging, documentation, and refinement of the agent workflow.

I reviewed the generated code, architecture, prompts, evaluation
criteria, and final behavior myself, and made the project-specific
design decisions and validation judgments.

## Future improvements

- Swap keyword retrieval for a local embedding model
  (e.g. `sentence-transformers`) behind the same `retrieve()` interface
  if the knowledge base grows large.
- Persist past critiques locally (e.g. SQLite) so you can track how an
  idea's verdict changes as you refine it.
- Support pasting a paper/PDF directly as the "idea" input for a
  critique of existing work, not just a proposed idea.
- Streaming responses so section cards populate as Gemini generates
  them, instead of waiting for the full JSON object.
