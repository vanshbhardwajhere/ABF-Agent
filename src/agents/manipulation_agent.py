# abf-agent/src/agents/manipulation_agent.py
"""
ManipulationAgent: uses Gemini (via LLMClient) to analyze messages and return structured flags.
If LLM not configured, falls back to the heuristic mock_reasoner.
"""
from src.core.config import LLM_MODEL

from ..core.agent import Agent
import os, logging, re
logger = logging.getLogger("ManipulationAgent")

from ..core.llm_client import is_configured, generate_structured
import json 
def mock_reasoner(messages):
    results = []
    for m in messages:
        text = m.get("text","")
        r = {"id": m["id"], "flags": [], "reasons": []}
        if re.search(r'\\b(beautiful|handsome|amazing|love the way)\\b', text, re.I):
            r["flags"].append("flattery")
            r["reasons"].append("uses flattery")
        if re.search(r'\\b(urgent|ASAP|right now|immediately|transfer)\\b', text, re.I):
            r["flags"].append("urgency")
            r["reasons"].append("creates urgency/pressure")
        if re.search(r'\\b(just between us|dont tell|private)\\b', text, re.I):
            r["flags"].append("isolation")
            r["reasons"].append("requests secrecy")
        if re.search(r'\\b(if you loved me|after all I did|you owe me)\\b', text, re.I):
            r["flags"].append("guilt")
            r["reasons"].append("guilt-inducing phrasing")
        results.append(r)
    return results

class ManipulationAgent(Agent):
    def __init__(self, name="ManipulationAgent", parallel=False,model=LLM_MODEL):
        super().__init__(name=name, parallel=parallel)
        self.model = model

    def build_prompt_for_messages(self, messages):
        """
        Constructs a careful prompt asking the model to return structured JSON describing flags per message.
        """
        sample_schema = {
            "description": "Array of findings. Each finding: {id: message id, flags: [list of flags], reasons: [short text reasons], severity: 'low|medium|high'}"
        }
        # Build a compact conversation representation
        convo_lines = []
        for m in messages:
            convo_lines.append(f"[{m.get('id')}] {m.get('sender')}: {m.get('text')}")
        convo_text = "\\n".join(convo_lines)
        prompt = f"""
You are a forensic linguistics assistant. Analyze the conversation below and identify manipulation tactics, coercion, grooming, deception signals, social-engineering strategies, or other concerning patterns.

Important:
- Return only a single valid JSON object.
- The JSON object must have a top-level key 'findings' which is a list of objects.
- Each object in 'findings' must contain: id (message id), flags (list of short tag strings), reasons (list of short text reasons), severity (one of low, medium, high).
- If no flags for a message, include an object with empty flags and reasons and severity 'low'.

Conversation:
{convo_text}

Schema hint:
{sample_schema}
"""
        return prompt, json.dumps(sample_schema)

    def run(self, session):
        messages = session.get("messages", [])
        if is_configured():
            try:
                prompt, schema_hint = self.build_prompt_for_messages(messages)
                result = generate_structured(prompt, JSON_schema_hint=schema_hint, model=self.model, temperature=0.0, max_output_tokens=1024)
                # Expect result to be {"findings": [...]}
                if isinstance(result, dict) and "findings" in result:
                    session.set("manipulation_findings", result["findings"])
                    return {"manipulation_count": len(result["findings"])}
                # fallback if model returned raw text or unexpected structure
                logger.warning("LLM returned unexpected structure, falling back to heuristic.")
                fallback = mock_reasoner(messages)
                session.set("manipulation_findings", fallback)
                return {"manipulation_count": len(fallback)}
            except Exception as e:
                logger.exception("LLM call failed: %s", e)
                fallback = mock_reasoner(messages)
                session.set("manipulation_findings", fallback)
                return {"manipulation_count": len(fallback)}
        else:
            # fallback to mock reasoner if LLM not configured
            logger.info("LLM not configured; using mock_reasoner.")
            fallback = mock_reasoner(messages)
            session.set("manipulation_findings", fallback)
            return {"manipulation_count": len(fallback)}
