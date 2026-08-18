import gradio as gr
import sys
from pathlib import Path

# Make the backend package importable
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from backend.app.agent.critic import run_critique
from backend.app.services.gemini import GeminiError
from backend.app.agent.critic import CritiqueError


def critique_idea(idea):
    if not idea or not idea.strip():
        return "Please enter an ML/AI research idea."

    try:
        result = run_critique(idea.strip())

        output = f"""
# Research Question

{result.research_question}

# Hypothesis

{result.hypothesis}

# Verdict

**{result.verdict}**

**Confidence:** {result.confidence}

## Key Assumptions

{format_list(result.assumptions)}

## Potential Risks

{format_list(result.risks)}

## Dataset Concerns

{format_list(result.dataset_concerns)}

## Methodology Concerns

{format_list(result.methodology_concerns)}

## Recommended Baseline

{result.baseline}

## Recommended Metrics

{format_list(result.metrics)}

## Recommended Experiments

{format_list(result.experiments)}

## Ablation Study

{format_list(result.ablations)}

## Falsification Criteria

{format_list(result.falsification_criteria)}

## Missing Information

{format_list(result.missing_information)}

## Retrieved Knowledge

{format_sources(result.retrieved_sources)}
"""

        return output

    except GeminiError as exc:
        return f"### Gemini API Error\n\n{exc}"

    except CritiqueError as exc:
        return f"### Critique Error\n\n{exc}"

    except Exception as exc:
        return f"### Unexpected Error\n\n{exc}"


def format_list(items):
    if not items:
        return "_None identified._"

    return "\n".join(f"- {item}" for item in items)


def format_sources(sources):
    if not sources:
        return "_No relevant local knowledge was retrieved._"

    return "\n\n".join(
        f"**{source.filename}**\n\n{source.snippet}"
        for source in sources
    )


demo = gr.Interface(
    fn=critique_idea,
    inputs=gr.Textbox(
        label="Research idea",
        placeholder=(
            "Example: Does adding depth information improve "
            "indoor semantic segmentation compared with RGB-only models?"
        ),
        lines=6,
    ),
    outputs=gr.Markdown(label="Review Findings"),
    title="ML Research Critic",
    description=(
        "Challenge your ML idea before you build it. "
        "The agent critiques hypotheses, datasets, baselines, "
        "metrics, experiments, leakage risks, and falsification criteria."
    ),
    submit_btn="Critique My Idea",
    clear_btn="Clear",
)


if __name__ == "__main__":
    demo.launch()