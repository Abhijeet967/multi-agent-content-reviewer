from pydantic import BaseModel, Field


class ReviewerFeedback(BaseModel):
    """Structured output from each individual reviewer agent."""

    issues: list[str] = Field(
        description="Specific problems identified in the content. "
        "Each issue must reference the exact section or sentence."
    )
    examples: list[str] = Field(
        description="Concrete examples from the content that illustrate each issue. "
        "Quote the problematic text directly."
    )
    impact: str = Field(
        description="A concise statement of how these issues affect the reader's "
        "understanding, trust, or ability to act on the content."
    )
    suggestions: list[str] = Field(
        description="Actionable recommendations stating *what* to change and *why*. "
        "Never prescribe exact rewrites."
    )


class AggregatedReport(BaseModel):
    """Merged, deduplicated output from the aggregator agent."""

    summary: str = Field(
        description="A 2-3 sentence executive summary of the content's quality."
    )
    high_priority_actions: list[str] = Field(
        description="Issues that block publication or seriously mislead readers."
    )
    medium_priority_actions: list[str] = Field(
        description="Issues that degrade quality but don't block publication."
    )
    low_priority_actions: list[str] = Field(
        description="Polish items and minor improvements."
    )
    overall_assessment: str = Field(
        description="Final verdict: 'Ready', 'Needs Revision', or 'Major Rework Required', "
        "with a one-sentence justification."
    )
