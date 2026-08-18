"""
Pydantic models shared across the backend: the request the frontend
sends, the structured critique the agent returns, and small supporting
types for retrieval results and error responses.
"""

from typing import Literal

from pydantic import BaseModel, Field, field_validator

Verdict = Literal[
    "Strong",
    "Promising",
    "Needs More Evidence",
    "High Risk",
    "Not Well Defined",
]

Confidence = Literal["low", "medium", "high"]


class CritiqueRequest(BaseModel):
    idea: str = Field(..., description="The user's raw ML/AI research idea.")

    @field_validator("idea")
    @classmethod
    def idea_must_not_be_blank(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("Research idea must not be empty.")
        if len(value.strip()) < 10:
            raise ValueError(
                "Research idea is too short to critique meaningfully. "
                "Add a bit more detail about what you want to try."
            )
        return value.strip()


class RetrievedSource(BaseModel):
    """A knowledge-base file that contributed context to the critique."""

    filename: str
    snippet: str = Field(
        default="", description="Short excerpt of the retrieved chunk, for transparency."
    )


class CritiqueResponse(BaseModel):
    research_question: str
    hypothesis: str
    assumptions: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    dataset_concerns: list[str] = Field(default_factory=list)
    methodology_concerns: list[str] = Field(default_factory=list)
    baseline: str = ""
    metrics: list[str] = Field(default_factory=list)
    experiments: list[str] = Field(default_factory=list)
    ablations: list[str] = Field(default_factory=list)
    falsification_criteria: list[str] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)
    verdict: Verdict = "Not Well Defined"
    confidence: Confidence = "medium"
    retrieved_sources: list[RetrievedSource] = Field(default_factory=list)


class ErrorResponse(BaseModel):
    error: str
    detail: str = ""
