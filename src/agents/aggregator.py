from crewai import Agent, Task

from src.config import get_llm
from src.models.schemas import AggregatedReport

AGGREGATOR_BACKSTORY = """\
You are a technical program manager who synthesizes feedback from multiple reviewers \
into clear, prioritized action items. You have years of experience running editorial \
review boards where three or more reviewers submit independent feedback that often \
overlaps or contradicts. Your skill is deduplication, prioritization, and turning \
scattered observations into a clear action plan.

You never add your own opinions. You work strictly from the reviewer inputs. When \
reviewers disagree, you note the disagreement and recommend the safer course of action."""

AGGREGATOR_GOAL = """\
Merge feedback from all three reviewers into a single, deduplicated, prioritized \
report with clear action items. Remove redundancy. Resolve contradictions. \
Rank everything by publication impact."""


def create_aggregator() -> Agent:
    return Agent(
        role="Feedback Aggregator",
        goal=AGGREGATOR_GOAL,
        backstory=AGGREGATOR_BACKSTORY,
        llm=get_llm(),
        verbose=False,
        allow_delegation=False,
    )


AGGREGATION_TASK_DESCRIPTION = """\
You have received feedback from three independent reviewers via the task context. \
The three reviewers are: Clarity & Structure Reviewer, Technical Accuracy Reviewer, \
and Tone & Audience Reviewer. Your job is to merge all of their outputs into a \
single prioritized report.

Follow these aggregation rules:

1. **Deduplication**
   - If two or more reviewers flagged the same section for different reasons, \
merge into a single action item that captures all reasons.
   - If two reviewers made the same point in different words, keep the more \
precise version and drop the other.

2. **Contradiction Resolution**
   - If reviewers disagree (e.g., one says the tone is too formal, another says \
it's appropriate), note both perspectives and recommend the interpretation \
that is safer for the target audience.

3. **Prioritization**
   - **High priority**: Technical inaccuracies, missing critical context, \
structural problems that prevent comprehension, security issues.
   - **Medium priority**: Tone inconsistencies, audience misalignment, unclear \
sections that slow reading but don't block understanding.
   - **Low priority**: Minor readability improvements, stylistic preferences, \
polish items.

4. **Summary**
   - Write a 2-3 sentence executive summary of the content's overall quality.
   - State the overall assessment: "Ready", "Needs Revision", or "Major Rework Required".

Return your consolidated report as structured JSON matching this schema:
- summary: executive summary (2-3 sentences)
- high_priority_actions: list of critical issues that block publication
- medium_priority_actions: list of quality issues to address
- low_priority_actions: list of polish items
- overall_assessment: verdict with one-sentence justification"""


def create_aggregation_task(
    agent: Agent,
    context_tasks: list[Task],
) -> Task:
    return Task(
        description=AGGREGATION_TASK_DESCRIPTION,
        expected_output=(
            "A JSON object with keys: summary, high_priority_actions, "
            "medium_priority_actions, low_priority_actions, overall_assessment."
        ),
        agent=agent,
        context=context_tasks,
        output_json=AggregatedReport,
    )
