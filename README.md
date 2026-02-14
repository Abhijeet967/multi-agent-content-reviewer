# Multi-Agent Content Quality Reviewer

A production-grade multi-agent system that reviews technical content (blog posts, documentation, READMEs) using specialized AI reviewers and merges their feedback into clear, prioritized action items.

Built with **CrewAI**, **OpenAI**, **Pydantic**, and **Streamlit**.

## Why Multi-Agent Review?

A single LLM pass over a document produces generic, surface-level feedback. It tries to do everything at once — check facts, evaluate tone, assess structure — and does none of them well. The result is vague advice like "improve clarity" that doesn't tell an author what to actually fix.

Multi-agent review solves this by giving each agent a narrow mandate:

| Agent | Focus | What it catches that a single pass misses |
|-------|-------|------------------------------------------|
| **Clarity Reviewer** | Structure, flow, readability | Forward references, information order problems, paragraph-level issues |
| **Technical Reviewer** | Correctness, completeness | Incorrect claims, missing prerequisites, insecure patterns |
| **Tone Reviewer** | Voice, audience alignment | Register shifts, audience mismatches, trust-undermining language |
| **Aggregator** | Synthesis, prioritization | Deduplicates overlapping feedback, resolves contradictions, ranks by impact |

Each agent produces focused, non-overlapping analysis. The aggregator then merges, deduplicates, and prioritizes — delivering a report that reads like it came from a professional editorial review board.

## How the Agents Collaborate

```
Content
  │
  ├──► Clarity Reviewer ──────┐
  │                            │
  ├──► Technical Reviewer ─────┼──► Aggregator ──► Prioritized Report
  │                            │
  └──► Tone Reviewer ─────────┘
```

1. All three reviewers receive the same content and analyze it independently.
2. Each reviewer produces structured JSON output (issues, examples, impact, suggestions).
3. The Aggregator receives all three outputs, deduplicates, resolves contradictions, and produces a single prioritized report with high/medium/low action items.

The agents **do not** communicate with each other directly. This prevents feedback contamination — each review is independent, and synthesis happens only at the aggregation layer.

## Project Structure

```
multi-agent-content-reviewer/
├── app.py                          # Streamlit frontend
├── pyproject.toml                  # Project metadata & dependencies (uv)
├── .env.example
├── examples/
│   └── sample_input.md             # Sample content for testing
└── src/
    ├── config.py                   # LLM configuration (reads env vars)
    ├── agents/
    │   ├── clarity_reviewer.py     # Clarity & structure agent + prompt
    │   ├── technical_reviewer.py   # Technical accuracy agent + prompt
    │   ├── tone_reviewer.py        # Tone & audience agent + prompt
    │   └── aggregator.py           # Feedback synthesis agent + prompt
    ├── crew/
    │   └── review_crew.py          # CrewAI orchestration pipeline
    └── models/
        └── schemas.py              # Pydantic output contracts
```

## Running Locally

### 1. Install uv (if you haven't already)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Install dependencies

```bash
cd multi-agent-content-reviewer
uv sync
```

### 3. Configure your API key

```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

### 4. Run the app

```bash
uv run streamlit run app.py
```

The app opens at `http://localhost:8501`. Paste content or click **Load sample** to try the included example.

### Configuration Options

| Environment Variable | Default | Description |
|---------------------|---------|-------------|
| `OPENAI_API_KEY` | (required) | Your OpenAI API key |
| `OPENAI_MODEL` | `openai/gpt-4o` | Model to use (any OpenAI-compatible model) |
| `LLM_TEMPERATURE` | `0.2` | Lower = more consistent, higher = more creative |

## Extending with More Reviewers

Adding a new reviewer agent takes three steps:

### 1. Create the agent file

Create `src/agents/your_reviewer.py` following the existing pattern:

```python
from crewai import Agent, Task
from src.config import get_llm
from src.models.schemas import ReviewerFeedback

def create_your_reviewer() -> Agent:
    return Agent(
        role="Your Reviewer Role",
        goal="What this agent evaluates",
        backstory="Expert persona and review philosophy",
        llm=get_llm(),
        verbose=False,
        allow_delegation=False,
    )

def create_your_task(agent: Agent) -> Task:
    return Task(
        description="Detailed review instructions with {content} placeholder",
        expected_output="Description of expected JSON structure",
        agent=agent,
        output_json=ReviewerFeedback,
    )
```

### 2. Register in the crew

In `src/crew/review_crew.py`, add your agent to the `__init__` and `run` methods:

```python
self.your_agent = create_your_reviewer()
your_task = create_your_task(self.your_agent)
# Add to the context_tasks list for the aggregator
```

### 3. Add to the frontend

In `app.py`, add a tab for your reviewer's output.

### Ideas for Additional Reviewers

- **SEO Reviewer** — evaluates title tags, keyword density, meta description quality
- **Accessibility Reviewer** — checks alt text, heading hierarchy, link text quality
- **Code Quality Reviewer** — deeper analysis of code samples (linting, best practices)
- **Localization Reviewer** — flags idioms, cultural references, and translation-hostile patterns
