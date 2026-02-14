from __future__ import annotations

import json
import logging

from crewai import Crew, Process

from src.agents.clarity_reviewer import create_clarity_reviewer, create_clarity_task
from src.agents.technical_reviewer import (
    create_technical_reviewer,
    create_technical_task,
)
from src.agents.tone_reviewer import create_tone_reviewer, create_tone_task
from src.agents.aggregator import create_aggregator, create_aggregation_task
from src.models.schemas import AggregatedReport, ReviewerFeedback

logger = logging.getLogger(__name__)


class ContentReviewCrew:
    """Orchestrates the multi-agent content review pipeline.

    Workflow:
    1. Three reviewer agents run in parallel (CrewAI sequential with shared context).
    2. The aggregator consumes all three outputs and produces a merged report.
    """

    def __init__(self) -> None:
        # Reviewer agents
        self.clarity_agent = create_clarity_reviewer()
        self.technical_agent = create_technical_reviewer()
        self.tone_agent = create_tone_reviewer()
        self.aggregator_agent = create_aggregator()

    def run(self, content: str) -> dict:
        """Execute the full review pipeline on the given content.

        Returns a dict with keys:
            clarity, technical, tone  — individual ReviewerFeedback dicts
            aggregated                — the final AggregatedReport dict
        """
        # Build tasks — reviewer tasks are independent; aggregation depends on all three
        clarity_task = create_clarity_task(self.clarity_agent)
        technical_task = create_technical_task(self.technical_agent)
        tone_task = create_tone_task(self.tone_agent)

        aggregation_task = create_aggregation_task(
            self.aggregator_agent,
            context_tasks=[clarity_task, technical_task, tone_task],
        )

        crew = Crew(
            agents=[
                self.clarity_agent,
                self.technical_agent,
                self.tone_agent,
                self.aggregator_agent,
            ],
            tasks=[clarity_task, technical_task, tone_task, aggregation_task],
            process=Process.sequential,
            verbose=False,
        )

        logger.info("Starting content review pipeline")
        result = crew.kickoff(inputs={"content": content})
        logger.info("Review pipeline complete")

        # Parse individual task outputs
        clarity_output = self._parse_reviewer(clarity_task, "clarity")
        technical_output = self._parse_reviewer(technical_task, "technical")
        tone_output = self._parse_reviewer(tone_task, "tone")
        aggregated_output = self._parse_aggregated(aggregation_task, result)

        return {
            "clarity": clarity_output,
            "technical": technical_output,
            "tone": tone_output,
            "aggregated": aggregated_output,
        }

    @staticmethod
    def _parse_reviewer(task, label: str) -> dict:
        """Safely parse a reviewer task's output into a dict."""
        try:
            if hasattr(task, "output") and task.output is not None:
                raw = task.output.raw if hasattr(task.output, "raw") else str(task.output)
                if isinstance(raw, str):
                    parsed = json.loads(raw)
                else:
                    parsed = raw
                return ReviewerFeedback(**parsed).model_dump()
        except Exception:
            logger.warning("Failed to parse %s reviewer output, using fallback", label)
        return ReviewerFeedback(
            issues=["Unable to parse reviewer output"],
            examples=[],
            impact="Review could not be completed for this dimension.",
            suggestions=["Re-run the review or check logs for details."],
        ).model_dump()

    @staticmethod
    def _parse_aggregated(task, crew_result) -> dict:
        """Safely parse the aggregator task's output."""
        try:
            # Try task output first
            if hasattr(task, "output") and task.output is not None:
                raw = task.output.raw if hasattr(task.output, "raw") else str(task.output)
                if isinstance(raw, str):
                    parsed = json.loads(raw)
                else:
                    parsed = raw
                return AggregatedReport(**parsed).model_dump()
        except Exception:
            pass

        # Fall back to crew result
        try:
            raw = crew_result.raw if hasattr(crew_result, "raw") else str(crew_result)
            if isinstance(raw, str):
                parsed = json.loads(raw)
            else:
                parsed = raw
            return AggregatedReport(**parsed).model_dump()
        except Exception:
            logger.warning("Failed to parse aggregated output, using fallback")

        return AggregatedReport(
            summary="Aggregation could not be completed.",
            high_priority_actions=["Re-run the review pipeline."],
            medium_priority_actions=[],
            low_priority_actions=[],
            overall_assessment="Unable to assess — aggregation failed.",
        ).model_dump()
