from crewai import Agent, Task

from src.config import get_llm
from src.models.schemas import ReviewerFeedback

TONE_BACKSTORY = """\
You are a developer relations lead who has built documentation programs at three \
different companies. You understand that tone is not cosmetic — it directly affects \
whether a reader trusts the content, feels included, and stays engaged. You have a \
trained eye for detecting when content shifts between registers (formal → casual → \
marketing) in ways that confuse or alienate the audience.

You evaluate content against the audience it claims to serve. If a document says it's \
for beginners but uses unexplained jargon, that's a tone failure. If a README is \
written like a sales pitch, that's a trust failure. You are precise about these problems."""

TONE_GOAL = """\
Evaluate the tone, voice, and audience alignment of the provided content. \
Identify every instance where tone is inconsistent, audience-inappropriate, or undermines trust."""


def create_tone_reviewer() -> Agent:
    return Agent(
        role="Tone & Audience Reviewer",
        goal=TONE_GOAL,
        backstory=TONE_BACKSTORY,
        llm=get_llm(),
        verbose=False,
        allow_delegation=False,
    )


TONE_TASK_DESCRIPTION = """\
Review the following technical content for tone consistency and audience alignment.

--- CONTENT START ---
{content}
--- CONTENT END ---

Evaluate against these specific criteria:

1. **Audience Identification**
   - Who is the intended audience? (beginner / intermediate / expert)
   - Is the audience explicitly stated or only implied?
   - Does the content consistently serve that audience throughout?

2. **Tone Consistency**
   - Is the tone consistent across sections? (formal, conversational, instructional)
   - Are there abrupt shifts between registers? (e.g., formal prose → casual aside)
   - Flag any "marketing speak" in what should be technical documentation
   - Flag any unnecessary hedging ("perhaps", "maybe", "you might want to")

3. **Audience Alignment**
   - If aimed at beginners: is jargon explained? Are steps granular enough?
   - If aimed at experts: is there unnecessary hand-holding that wastes time?
   - Are there assumptions about reader knowledge that mismatch the stated audience?

4. **Inclusivity & Accessibility**
   - Is language unnecessarily exclusionary? (e.g., "obviously", "simply", "just")
   - Are examples culturally neutral?
   - Is the content accessible to non-native English speakers?

5. **Trust & Credibility**
   - Does the tone inspire confidence without being arrogant?
   - Are claims supported rather than asserted?
   - Is there hype language that undermines credibility? ("revolutionary", "blazing fast")

For every issue, quote the exact text and explain the specific tone or audience problem. \
State who would be affected and why it matters.

Return your findings as structured JSON matching this schema:
- issues: list of specific tone/audience problems found
- examples: list of quoted text from the content
- impact: statement of how these problems affect reader trust and engagement
- suggestions: actionable recommendations (what to change and why)"""


def create_tone_task(agent: Agent) -> Task:
    return Task(
        description=TONE_TASK_DESCRIPTION,
        expected_output=(
            "A JSON object with keys: issues, examples, impact, suggestions. "
            "Each issue must reference specific text and its audience impact."
        ),
        agent=agent,
        output_json=ReviewerFeedback,
    )
