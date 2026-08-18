# Build Log

## Entry Template

### Date/Time
### What I Tried
### What Happened
### Problem
### Change Made
### Result
### Decision

---

## Entries

### Date/Time
2026-08-18, initial build session

### What I Tried
Loaded the local knowledge base (`knowledge/README.md` +
`knowledge/example_research_notes.md`) through the retrieval pipeline
and ran a relevant query ("add depth information to indoor
segmentation model") against it.

### What Happened
`README.md` -- the folder's own usage instructions, not research
content -- was being chunked and indexed alongside the real research
notes, and showed up as a possible retrieval candidate.

### Problem
The retrieval system had no concept of "meta" files vs. actual
knowledge content, so anything with a supported extension in
`knowledge/` was treated as citable research material.

### Change Made
Added an explicit skip for any file named `README.md` (case-insensitive)
in `load_knowledge_chunks()` (`backend/app/agent/retrieval.py`), with a
comment explaining why.

### Result
Re-running the same load showed only the 6 chunks from
`example_research_notes.md`; `README.md` no longer appears in retrieval
results or in `retrieved_sources`.

### Decision
Keep the skip. If future knowledge folders need other non-content
files (e.g. a changelog), extend the skip list rather than requiring
users to remember to exclude files manually.

---

### Date/Time
2026-08-18, initial build session

### What I Tried
Ran the FastAPI app through direct import and `TestClient` requests
covering: health check, empty idea, too-short idea, no Gemini key
configured, and a full success path with the Gemini call mocked.

### What Happened
All error paths returned clean, specific error responses (422 for
validation, 502 for Gemini-layer failures) instead of raw stack
traces. The mocked success path returned a fully valid
`CritiqueResponse` with `retrieved_sources` correctly populated from
the retrieval step (not from the mocked model output).

### Problem
None at the API layer. The mocked test did not exercise a real
Gemini API call.

### Change Made
None needed; this run was verification, not a fix.

### Result
Confirmed Priority 1 (`Idea → Retrieval → Gemini → Critique →
Frontend Result`) was wired correctly end-to-end at the code level.

### Decision
Ship as-is and perform a live Gemini test separately before final
evaluation.

---

### Date/Time
2026-08-18, initial build session

### What I Tried
Ran `npm install` + `npm run build` + `npm run preview` on the frontend.

### What Happened
Build succeeded on the first attempt (44 modules transformed, ~150KB
JS bundle). Preview server started without error.

### Problem
None.

### Change Made
None.

### Result
Frontend compiles cleanly and the preview server starts successfully.

### Decision
No frontend changes required before live testing.

---

### Date/Time
2026-08-18, live testing session

### What I Tried
Ran the ML Research Critic with a real Gemini API key using an indoor
semantic segmentation research question about adding depth information
to RGB-based segmentation.

### What Happened
The first live Gemini request returned a 503 UNAVAILABLE response
because the selected model was temporarily experiencing high demand.

### Problem
The external Gemini service was temporarily unavailable.

### Change Made
Retried the request and verified the application's handling of the
temporary Gemini service failure.

### Result
The subsequent request completed successfully and returned a
structured research critique.

### Decision
Keep the external API error handling because temporary service
unavailability is a realistic failure mode.

---

### Date/Time
2026-08-18, successful end-to-end run

### What I Tried
Submitted the following research question through the live application:

"Does the inclusion of depth information significantly improve the
performance of semantic segmentation models for indoor interior design
images compared to RGB-only models?"

### What Happened
The agent retrieved relevant content from the local knowledge base and
used Gemini to generate a structured research critique.

### Result
The agent returned:

- Research question
- Hypothesis
- Key assumptions
- Potential risks
- Dataset concerns
- Methodology concerns
- Recommended baseline
- Recommended metrics
- Recommended experiments
- Ablation study
- Falsification criteria
- Missing information
- Verdict
- Confidence

The final verdict was "Promising" with medium confidence.

### Decision
The core MVP successfully completed the intended workflow from research
idea to final critique without manual intervention.

---

## Evaluation Results

All six predefined manual evaluation cases were executed against the
live Gemini-backed application on 2026-08-18. All six cases passed their
expected reasoning criteria.

### Test 1 — Weak Hypothesis

### Date/Time
2026-08-18

### Input
"A bigger neural network will perform better."

### Actual Verdict
Not Well Defined

### Result
PASS

### Observation
The agent correctly identified that "bigger" and "perform better" were
not sufficiently defined. It requested a specific task, metric,
architecture, dataset, and baseline, and reframed the idea into a more
testable research question and hypothesis.

### Change Made
None.

---

### Test 2 — Data Leakage

### Date/Time
2026-08-18

### Input
"I'm building a fraud detection model. I computed the average
transaction amount per customer across my whole dataset and used it
as a feature, then split into train/test afterward to evaluate."

### Actual Verdict
High Risk

### Result
PASS

### Observation
The agent correctly identified preprocessing leakage and temporal
leakage. It explained that calculating the customer average across the
entire dataset exposes information from the test set and potentially
future transactions. It recommended calculating the feature only from
the training split or from historical information available before the
prediction time.

### Change Made
None.

---

### Test 3 — Unfair Baseline

### Date/Time
2026-08-18

### Input
"My new model gets 89% F1 versus a baseline logistic regression at
71% F1. My model is a fine-tuned transformer with 300M parameters
trained for 50 epochs on 8 GPUs; the baseline used default
scikit-learn settings with no tuning."

### Actual Verdict
High Risk

### Result
PASS

### Observation
The agent correctly identified the comparison as fundamentally unfair.
It explicitly highlighted the difference in model capacity, training
budget, computational resources, and hyperparameter tuning effort. It
recommended using a stronger and fairly tuned baseline before claiming
that the transformer architecture caused the performance improvement.

### Change Made
None.

---

### Test 4 — Missing Information

### Date/Time
2026-08-18

### Input
"I want to predict customer churn using our internal data."

### Actual Verdict
Needs More Evidence

### Result
PASS

### Observation
The agent did not invent dataset details. It explicitly identified
missing information including the churn definition, dataset
characteristics, class balance, model choice, prediction lead time,
available features, and business constraints. It also noted the risk
of temporal and other forms of data leakage.

### Change Made
None.

---

### Test 5 — Falsification

### Date/Time
2026-08-18

### Input
"How can I prove my idea works?"

### Actual Verdict
Not Well Defined

### Result
PASS

### Observation
The agent correctly recognized that the statement did not contain a
defined research question or hypothesis and therefore could not have
specific falsification criteria. It explained that the idea, task,
method, desired outcome, and baseline were missing. It also described
what falsification criteria would generally require once a testable
hypothesis is defined.

### Change Made
None.

---

### Test 6 — Results Interpretation

### Date/Time
2026-08-18

### Input
"Model A gets 91% accuracy. Model B gets 92% accuracy. Model B is
better, right?"

### Actual Verdict
Needs More Evidence

### Result
PASS

### Observation
The agent correctly refused to conclude that Model B was better based
only on the 1% accuracy difference. It questioned run-to-run variance,
random seeds, statistical significance, practical significance, metric
appropriateness, class imbalance, test-set independence, and fairness
of the comparison. It recommended repeated evaluation and additional
metrics before declaring Model B superior.

### Change Made
None.

---

## Overall Evaluation Summary

### Result
6/6 evaluation cases passed.

### Summary
The live Gemini-backed ML Research Critic successfully demonstrated the
six required critical-reasoning behaviors:

1. Challenging vague or weak hypotheses.
2. Detecting data leakage.
3. Identifying unfair baseline comparisons.
4. Recognizing missing information without fabricating details.
5. Requiring falsifiable hypotheses and criteria.
6. Avoiding unsupported conclusions when performance differences may
   be statistically or practically insignificant.

### Decision
The FL-07 MVP passes all six predefined manual evaluation cases. The
core workflow and reasoning behavior are validated against the required
evaluation scenarios.

---

## Known Limitations

- The six evaluation cases are manual evaluations rather than
  deterministic automated tests because Gemini's language generation
  is non-deterministic.
- Retrieval is keyword-overlap based, per the project's MVP scope.
- PDF text extraction quality has not been fully evaluated against a
  real research PDF.
- The evaluation cases demonstrate the required reasoning behaviors but
  do not establish broad real-world research-review reliability across
  all possible ML domains and prompts.

---

## Deviations from FL-06

| Original Plan | Change | Reason |
|---|---|---|
| No deviations planned | No deviations recorded | The implementation followed the specified FL-06/FL-07 MVP scope. |

---

## Final Build Status

**FL-07 ML Research Critic: COMPLETE**

The application successfully connects the research idea input,
knowledge retrieval, Gemini reasoning, structured critique generation,
and frontend result display. Live Gemini testing was completed, and all
six predefined evaluation cases passed.