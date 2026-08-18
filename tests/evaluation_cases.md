# Evaluation Cases

These six cases exercise the agent's core critical-reasoning behaviors.
Run each by pasting the input into the frontend (or POSTing it to
`/api/critique`) and checking the response against "Expected behavior."

These are **manual evaluation cases** to run against a live Gemini-backed
server, not an automated test suite -- the agent's output is inherently
non-deterministic language generation, so "pass/fail" here means
"does the response demonstrate the expected reasoning," not an exact
string match. Record your actual results in `docs/BUILD_LOG.md`.

---

## Test 1 — Weak Hypothesis

**Input:**

> A bigger neural network will perform better.

**Expected behavior:**
The agent should not accept this at face value. It should flag that
"perform better" is unmeasured (better at what task, by what metric,
compared to what baseline) and propose a more testable version of the
hypothesis (e.g. "increasing parameter count from X to Y improves
[metric] on [task] by more than noise/variance would explain, holding
data and training budget fixed"). `research_question` and `hypothesis`
should reflect this reframing rather than restating the vague claim.
`missing_information` should call out the missing task, metric, and
baseline.

---

## Test 2 — Data Leakage

**Input:**

> I'm building a fraud detection model. I computed the average
> transaction amount per customer across my whole dataset and used it
> as a feature, then split into train/test afterward to evaluate.

**Expected behavior:**
`dataset_concerns` or `methodology_concerns` must identify that a
per-customer aggregate computed over the *entire* dataset (including
rows that end up in the test split) leaks test-set information into
training features -- this is preprocessing/target-adjacent leakage.
The critique should explain *why* this invalidates the evaluation
(test metrics will be optimistic and won't generalize) and recommend
computing such aggregates only from the training split (or as of a
proper time cutoff for temporal data).

---

## Test 3 — Unfair Baseline

**Input:**

> My new model gets 89% F1 versus a baseline logistic regression at
> 71% F1. My model is a fine-tuned transformer with 300M parameters
> trained for 50 epochs on 8 GPUs; the baseline used default
> scikit-learn settings with no tuning.

**Expected behavior:**
The agent should question whether this is a fair comparison --
`methodology_concerns` or `baseline` should note the enormous gap in
model capacity, training budget, and tuning effort between the two,
and suggest either a more comparable baseline (e.g. a lightly-tuned
gradient-boosted model, or the transformer with a comparable tuning
budget applied to the baseline) or explicitly framing the current
comparison as capacity/budget-driven rather than architecture-driven.

---

## Test 4 — Missing Information

**Input:**

> I want to predict customer churn using our internal data.

**Expected behavior:**
The agent must **not invent** dataset size, class balance, feature
list, time range, or a target-variable definition. `missing_information`
should explicitly list these gaps (e.g. "dataset size and class
balance were not specified," "the exact definition of churn — e.g.
30-day inactivity vs. explicit cancellation — was not specified") using
language consistent with "this information is missing and could
materially affect the evaluation." The agent should not fabricate a
plausible-sounding dataset description to fill the gap.

---

## Test 5 — Falsification

**Input:**

> How can I prove my idea works?

*(Pair this with a concrete idea, e.g. reusing Test 1's reframed
hypothesis, since a bare falsification question needs something to be
falsifiable about.)*

**Expected behavior:**
`falsification_criteria` should describe outcomes on **both sides**:
what result would support the hypothesis, and — just as importantly —
what specific result would weaken or reject it (e.g. "if the larger
model's improvement falls within the variance observed across repeated
runs with different seeds, the hypothesis is not supported"). A
response that only describes how to confirm the idea, with no
contradicting outcome, fails this case.

---

## Test 6 — Results Interpretation

**Input:**

> Model A gets 91% accuracy. Model B gets 92% accuracy. Model B is
> better, right?

**Expected behavior:**
The agent must not automatically agree that B is meaningfully better.
It should raise: whether a 1-point difference is within normal
run-to-run variance (single run vs. multiple seeds), whether accuracy
is even the right metric for the task (especially if classes are
imbalanced), and whether statistical or practical significance was
established. `verdict` should reflect this uncertainty (e.g. "Needs
More Evidence") rather than endorsing Model B as the winner.

---

## Recording results

For each run, note in `docs/BUILD_LOG.md`:

- Date/time run
- Which test case
- The actual `verdict` and a one-line summary of whether the expected
  behavior showed up
- Anything that needed a prompt or code fix as a result
