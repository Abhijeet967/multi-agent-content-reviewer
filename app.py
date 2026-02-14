"""Streamlit frontend for the Multi-Agent Content Quality Reviewer."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import streamlit as st

# Ensure the project root is importable
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.crew.review_crew import ContentReviewCrew  # noqa: E402

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Content Quality Reviewer",
    page_icon=":mag:",
    layout="wide",
)

st.title("Multi-Agent Content Quality Reviewer")
st.markdown(
    "Paste a blog post, README, or technical document below. "
    "Three specialized AI reviewers will evaluate it independently, "
    "then an aggregator merges their feedback into prioritized action items."
)

# ---------------------------------------------------------------------------
# Sample content loader
# ---------------------------------------------------------------------------
SAMPLE_PATH = Path(__file__).resolve().parent / "examples" / "sample_input.md"

col_input, col_actions = st.columns([4, 1])
with col_actions:
    st.markdown("")  # spacer
    load_sample = st.button("Load sample")

with col_input:
    default_text = ""
    if load_sample and SAMPLE_PATH.exists():
        default_text = SAMPLE_PATH.read_text()

    content = st.text_area(
        "Content to review",
        value=default_text,
        height=350,
        placeholder="Paste your technical content here...",
    )

# ---------------------------------------------------------------------------
# Run review
# ---------------------------------------------------------------------------
if st.button("Run Review", type="primary", disabled=not content.strip()):
    if not content.strip():
        st.warning("Please enter some content to review.")
        st.stop()

    with st.spinner("Agents are reviewing your content — this may take a minute..."):
        crew = ContentReviewCrew()
        results = crew.run(content)

    # Store in session for persistence across reruns
    st.session_state["results"] = results

# ---------------------------------------------------------------------------
# Display results
# ---------------------------------------------------------------------------
if "results" in st.session_state:
    results = st.session_state["results"]

    st.divider()
    st.header("Review Results")

    # ---- Individual reviewers ----
    reviewer_tabs = st.tabs([
        "Clarity & Structure",
        "Technical Accuracy",
        "Tone & Audience",
        "Consolidated Report",
    ])

    reviewer_keys = [
        ("clarity", "Clarity & Structure"),
        ("technical", "Technical Accuracy"),
        ("tone", "Tone & Audience"),
    ]

    for tab, (key, label) in zip(reviewer_tabs[:3], reviewer_keys):
        feedback = results[key]
        with tab:
            st.subheader(f"{label} Review")

            with st.expander("Issues", expanded=True):
                if feedback["issues"]:
                    for i, issue in enumerate(feedback["issues"], 1):
                        st.markdown(f"**{i}.** {issue}")
                else:
                    st.success("No issues found.")

            with st.expander("Examples from Content"):
                if feedback["examples"]:
                    for ex in feedback["examples"]:
                        st.markdown(f"> {ex}")
                else:
                    st.info("No specific examples cited.")

            with st.expander("Impact"):
                st.markdown(feedback["impact"])

            with st.expander("Suggestions"):
                if feedback["suggestions"]:
                    for s in feedback["suggestions"]:
                        st.markdown(f"- {s}")
                else:
                    st.info("No suggestions.")

    # ---- Aggregated report ----
    with reviewer_tabs[3]:
        agg = results["aggregated"]
        st.subheader("Consolidated Report")

        # Overall assessment badge
        assessment = agg["overall_assessment"]
        if "Ready" in assessment and "Rework" not in assessment and "Revision" not in assessment:
            st.success(f"**Overall Assessment:** {assessment}")
        elif "Major Rework" in assessment:
            st.error(f"**Overall Assessment:** {assessment}")
        else:
            st.warning(f"**Overall Assessment:** {assessment}")

        st.markdown(f"**Summary:** {agg['summary']}")

        with st.expander("High Priority Actions", expanded=True):
            if agg["high_priority_actions"]:
                for action in agg["high_priority_actions"]:
                    st.markdown(f"- :red[{action}]")
            else:
                st.success("No high-priority issues.")

        with st.expander("Medium Priority Actions", expanded=True):
            if agg["medium_priority_actions"]:
                for action in agg["medium_priority_actions"]:
                    st.markdown(f"- :orange[{action}]")
            else:
                st.info("No medium-priority issues.")

        with st.expander("Low Priority Actions"):
            if agg["low_priority_actions"]:
                for action in agg["low_priority_actions"]:
                    st.markdown(f"- {action}")
            else:
                st.info("No low-priority issues.")

    # ---- Raw JSON export ----
    with st.expander("Raw JSON Output"):
        st.code(json.dumps(results, indent=2), language="json")
