from crewai import Agent, Task

from src.config import get_llm
from src.models.schemas import ReviewerFeedback

TECHNICAL_BACKSTORY = """\
You are a principal software engineer who has spent 20 years building distributed \
systems, APIs, and developer tools. You have written and reviewed hundreds of RFCs, \
design docs, and technical blog posts. You catch incorrect claims, outdated patterns, \
missing context, and misleading simplifications that would erode reader trust.

Your reviews are respected because you are precise: you cite the exact claim, explain \
why it's wrong or misleading, and state what the author needs to verify or correct. \
You never rewrite content — you flag problems with enough context for the author to fix them."""

TECHNICAL_GOAL = """\
Evaluate the technical accuracy and completeness of the provided content. \
Identify every claim that is incorrect, misleading, outdated, or missing critical context."""


def create_technical_reviewer() -> Agent:
    return Agent(
        role="Technical Accuracy Reviewer",
        goal=TECHNICAL_GOAL,
        backstory=TECHNICAL_BACKSTORY,
        llm=get_llm(),
        verbose=False,
        allow_delegation=False,
    )


TECHNICAL_TASK_DESCRIPTION = """\
Review the following technical content for accuracy and correctness.

--- CONTENT START ---
{content}
--- CONTENT END ---

Evaluate against these specific criteria:

1. **Factual Correctness**
   - Are all technical claims verifiable and accurate?
   - Are version numbers, API names, or library references current?
   - Are there statements presented as facts that are actually opinions?

2. **Code & Configuration Accuracy**
   - Do code snippets compile/run as presented?
   - Are there syntax errors, missing imports, or wrong function signatures?
   - Do configuration examples use valid keys and values?

3. **Misleading Simplifications**
   - Are there oversimplifications that would lead to incorrect mental models?
   - Are edge cases or failure modes hidden behind "just do X" language?
   - Are performance claims made without caveats?

4. **Missing Context & Assumptions**
   - Are there unstated prerequisites (OS, language version, dependencies)?
   - Are there assumptions about the reader's environment that aren't declared?
   - Is the scope of applicability stated? (e.g., "this works for X but not Y")

5. **Security & Best Practices**
   - Are there patterns that would be insecure in production?
   - Are deprecated APIs or patterns used without acknowledgment?
   - Are there recommendations that violate widely-accepted best practices?

For every issue, quote the exact claim or code and explain precisely what is wrong \
or misleading. If you are uncertain about a claim, flag it as "needs verification" \
rather than asserting it is wrong.

Return your findings as structured JSON matching this schema:
- issues: list of specific technical problems found
- examples: list of quoted claims or code from the content
- impact: statement of how these problems affect the reader's ability to succeed
- suggestions: actionable recommendations (what to verify, correct, or add context for)"""


def create_technical_task(agent: Agent) -> Task:
    return Task(
        description=TECHNICAL_TASK_DESCRIPTION,
        expected_output=(
            "A JSON object with keys: issues, examples, impact, suggestions. "
            "Each issue must reference a specific technical claim or code snippet."
        ),
        agent=agent,
        output_json=ReviewerFeedback,
    )
