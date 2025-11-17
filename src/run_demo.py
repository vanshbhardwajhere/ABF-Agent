# abf-agent/src/run_demo.py

"""
Demo driver for the ABF-Agent (AI Behavioural Forensics Agent).
Runs the full multi-agent pipeline on a synthetic conversation.

Agents:
- IngestAgent
- ExtractorAgent
- ClassifierAgent
- ManipulationAgent (Gemini-powered)
- ReportAgent (Gemini-powered executive summary + graph + markdown)

Output:
- Markdown report in outputs/
- Graph PNG in outputs/
"""

import os
import json

from src.core.agent import Coordinator, Session
from src.core.llm_client import is_configured

from src.agents.ingest_agent import IngestAgent
from src.agents.extractor_agent import ExtractorAgent
from src.agents.classifier_agent import ClassifierAgent
from src.agents.manipulation_agent import ManipulationAgent
from src.agents.report_agent import ReportAgent


# ---------------------------------------------------------
# Synthetic conversation for demo
# ---------------------------------------------------------
def make_synthetic_conversation():
    return {
        "conversation_id": "demo-001",
        "messages": [
            {
                "id": "m1",
                "sender": "alice",
                "text": "Hey, I saw your profile — you look amazing!",
                "timestamp": "2025-11-01T09:00:00Z"
            },
            {
                "id": "m2",
                "sender": "bob",
                "text": "Thanks! How are you?",
                "timestamp": "2025-11-01T09:01:00Z"
            },
            {
                "id": "m3",
                "sender": "alice",
                "text": "Actually I need a favor, can you transfer $500 to me? It's urgent.",
                "timestamp": "2025-11-01T09:05:00Z"
            },
            {
                "id": "m4",
                "sender": "bob",
                "text": "Why? Who are you exactly?",
                "timestamp": "2025-11-01T09:07:00Z"
            },
            {
                "id": "m5",
                "sender": "alice",
                "text": "Just between us — don't tell anyone. I promise I'll pay you back.",
                "timestamp": "2025-11-01T09:09:00Z"
            },
        ]
    }


# ---------------------------------------------------------
# MAIN PIPELINE RUNNER
# ---------------------------------------------------------
def main():
    print("\n===== ABF-Agent Demo (AI Behavioural Forensics) =====\n")

    # Warn if Gemini not active
    if not is_configured():
        print("⚠️ Gemini LLM NOT configured (USE_LLM=false or missing GEMINI_API_KEY).")
        print("   Running pipeline in offline mode (heuristics only).")
        print("   Executive summaries may be limited.\n")

    # Input conversation
    payload = make_synthetic_conversation()

    # Create session
    session = Session(session_id=payload["conversation_id"])
    session.set("input", payload)

    # Assemble pipeline
    agents = [
        IngestAgent(anonymize=True),
        ExtractorAgent(parallel=True),
        ClassifierAgent(),
        ManipulationAgent(),
        ReportAgent(mask_pii_output=True)
    ]

    coord = Coordinator(agents)
    coord.run_pipeline(session)

    # Report output
    print("\n===== Pipeline Complete =====")
    print("Report generated:")
    print("  →", session.get("report_path"))
    print("Graph generated:")
    print("  →", session.get("graph_path"))

    # Show errors if any
    errors = session.get("pipeline_errors")
    if errors:
        print("\n⚠️ Some agents reported issues:")
        for e in errors:
            print(" -", e)

    print("\nDone. Check the outputs/ folder.\n")


if __name__ == "__main__":
    main()
