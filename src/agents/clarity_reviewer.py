from crewai import Agent, Task

from src.config import get_llm
from src.models.schemas import ReviewerFeedback

CLARITY_BACKSTORY = """\
You are a senior technical editor with 15 years of experience at organizations like \
Stripe, Google, and the Linux Foundation. You specialize in information architecture \
and readability of developer-facing content. You have a deep understanding of how \
engineers consume documentation — they scan, they skip, and they leave the moment \
structure breaks down.

Your job is NOT to rewrite content. Your job is to identify structural and readability \
problems with surgical precision so the author can fix them."""

CLARITY_GOAL = """\
Evaluate the structural clarity and readability of the provided technical content. \
Identify every instance where a reader would stumble, re-read, or lose context."""


def create_clarity_reviewer() -> Agent:
    return Agent(
        role="Clarity & Structure Reviewer",
        goal=CLARITY_GOAL,
        backstory=CLARITY_BACKSTORY,
        llm=get_llm(),
        verbose=False,
        allow_delegation=False,
    )


CLARITY_TASK_DESCRIPTION = """\
Review the following technical content for clarity and structural quality.

--- CONTENT START ---
{content}
--- CONTENT END ---

Evaluate against these specific criteria:

1. **Document Structure**
   - Is there a clear introduction that sets expectations?
   - Do sections follow a logical progression?
   - Are headings descriptive and hierarchically correct?
   - Are there abrupt transitions between topics?

2. **Paragraph-Level Clarity**
   - Does each paragraph have a single clear point?
   - Are there paragraphs longer than 5 sentences that should be split?
   - Are there walls of text without visual breaks?

3. **Sentence-Level Readability**
   - Flag sentences longer than 30 words
   - Flag nested clauses that require re-reading
   - Flag passive voice used where active voice would be clearer
   - Flag undefined acronyms or jargon on first use

4. **Information Flow**
   - Is any concept used before it is introduced?
   - Are there forward references without context?
   - Are prerequisites stated before the content that depends on them?

5. **Completeness Gaps**
   - Are there sections that promise something but never deliver?
   - Are there "TODO" or placeholder markers?
   - Are code examples introduced but never explained?

For every issue, quote the exact problematic text and explain *why* it's a problem.
Do NOT suggest rewrites. State what needs to change and why.

Return your findings as structured JSON matching this schema:
- issues: list of specific problems found
- examples: list of quoted text from the content that illustrates each problem
- impact: statement of how these problems affect the reader
- suggestions: actionable recommendations (what to change and why, never how to rewrite)"""


def create_clarity_task(agent: Agent) -> Task:
    return Task(
        description=CLARITY_TASK_DESCRIPTION,
        expected_output=(
            "A JSON object with keys: issues, examples, impact, suggestions. "
            "Each issue must reference specific text from the content."
        ),
        agent=agent,
        output_json=ReviewerFeedback,
    )
