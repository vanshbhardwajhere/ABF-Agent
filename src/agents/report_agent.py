# abf-agent/src/agents/report_agent.py

from ..core.agent import Agent
from ..core.llm_client import is_configured, generate_text

from ..tools.graph_visualizer import conversation_graph_png
from ..tools.pii_detector import mask_pii

import os
import json
import logging
import datetime
from src.core.config import LLM_MODEL

logger = logging.getLogger("ReportAgent")

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def make_human_summary(messages, manip_findings, overall_score):
    """
    Generates an LLM-based 3–4 sentence executive forensic summary.

    Falls back safely when:
      - LLM disabled
      - key missing
      - error occurs during model call
    """

    # --- Handle no LLM ---
    if not is_configured():
        return "LLM is not configured. Showing deterministic analytical report."

    # --- Build conversation for LLM ---
    convo_lines = [
        f"[{m['id']}] {m['sender']}: {m['text']}" for m in messages
    ]
    convo_text = "\n".join(convo_lines)

    # --- Structured prompt ---
    prompt = f"""
You are a professional behavioural forensics analyst.

Given:
- A set of messages (conversation)
- Manipulation/grooming findings per message
- An overall machine-learning risk score

Write a **3–4 sentence executive summary** explaining:
- Key behavioural risks
- Severity
- Psychological manipulations (if any)
- Whether escalation is recommended
- What the user should do next

Use clear professional language.

Findings JSON:
{json.dumps({"overall_score": overall_score, "findings": manip_findings}, indent=2)}

Conversation:
{convo_text}

Return only plain text. No JSON. No markdown. No numbering.
"""

    try:
        summary = generate_text(
            prompt,
            model=LLM_MODEL,
            max_output_tokens=256,
            temperature=0.0
        )
        return summary.strip()

    except Exception as e:
        logger.exception("Failed to generate LLM summary: %s", e)
        return "LLM summary generation failed. Proceed with analytical review only."


class ReportAgent(Agent):
    """
    Generates:
      1) A Markdown forensic report (with PII masking)
      2) A conversation graph PNG
      3) A Gemini-powered executive summary (optional)
    """

    def __init__(self, name="ReportAgent", parallel=False, mask_pii_output=True):
        super().__init__(name=name, parallel=parallel)
        self.mask_pii_output = mask_pii_output

    def generate_metadata(self, session):
        return {
            "conversation_id": session.get("conversation_id", "unknown"),
            "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
            "messages_count": len(session.get("messages", [])),
            "overall_score": session.get("ml_overall", 0.0)
        }

    def run(self, session):
        messages = session.get("messages", [])
        manip = session.get("manipulation_findings", [])
        ml_scores = session.get("ml_scores", [])
        meta = self.generate_metadata(session)

        # ----------- Executive Summary (LLM) --------------
        summary_text = make_human_summary(messages, manip, meta["overall_score"])

        # ----------- Markdown Report ----------------------
        md = []
        md.append(f"# Forensic Behavioural Analysis Report")
        md.append(f"**Conversation ID:** {meta['conversation_id']}")
        md.append(f"**Generated:** {meta['timestamp']}")
        md.append(f"**Total Messages:** {meta['messages_count']}")
        md.append(f"**ML Overall Risk Score:** {meta['overall_score']:.3f}")
        md.append("\n---\n")

        # Executive summary
        md.append("## 🔎 Executive Summary (LLM-Generated)")
        md.append(summary_text)
        md.append("\n---\n")

        # Per-message timeline section
        md.append("## 📜 Timeline & Evidence")
        for m in messages:
            text = m["text"]
            if self.mask_pii_output:
                text = mask_pii(text)

            md.append(f"### Message `{m['id']}` — {m['timestamp']}")
            md.append(f"**Sender:** `{m['sender']}`")
            md.append(f"**Text:** {text}")

            # Attach manipulation findings for this message
            for f in manip:
                if f["id"] == m["id"]:
                    if f["flags"]:
                        md.append(f"**Flags:** {', '.join(f['flags'])}")
                        md.append(f"**Reasons:** {', '.join(f['reasons'])}")
                        md.append(f"**Severity:** `{f['severity']}`")
                    else:
                        md.append("No manipulation detected.")

            md.append("")

        md.append("\n---\n")
        md.append("## 🤖 ML Per-Message Scores")
        for s in ml_scores:
            md.append(f"- `{s['id']}` → score: **{s['score']:.3f}**")

        md.append("\n---\n")
        md.append("## 📈 Conversation Graph")
        md.append("Graph generated and saved as PNG in the outputs folder.")

        # Save markdown file
        md_text = "\n".join(md)
        md_path = os.path.join(OUTPUT_DIR, f"report_{meta['conversation_id']}.md")

        with open(md_path, "w", encoding="utf-8") as f:
            f.write(md_text)

        logger.info("Forensic report written to %s", md_path)

        # ----------- Graph PNG Generation --------------
        graph_path = os.path.join(OUTPUT_DIR, f"graph_{meta['conversation_id']}.png")

        try:
            conversation_graph_png(messages, graph_path)
            logger.info("Graph saved to %s", graph_path)
        except Exception as e:
            logger.exception("Graph generation failed: %s", e)

        # save paths in session
        session.set("report_path", md_path)
        session.set("graph_path", graph_path)

        return {"report": md_path, "graph": graph_path}
