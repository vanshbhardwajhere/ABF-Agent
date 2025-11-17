"""
IngestAgent: receives a conversation payload and normalizes it.
Payload format expected:
{
  "conversation_id": "...",
  "messages": [
     {"id": "m1", "sender":"alice", "text":"hi", "timestamp": "2025-11-01T10:00:00Z"}
  ]
}
"""
from ..core.agent import Agent
import re
from datetime import datetime
import logging

logger = logging.getLogger("IngestAgent")

class IngestAgent(Agent):
    def __init__(self, name="IngestAgent", parallel=False, anonymize=True):
        super().__init__(name=name, parallel=parallel)
        self.anonymize = anonymize

    def sanitize_text(self, text):
        t = text.strip()
        t = re.sub(r'\\s+', ' ', t)
        return t

    def normalize_ts(self, ts):
        # naive parse, accept string or numeric epoch
        try:
            if isinstance(ts, (int,float)):
                return datetime.utcfromtimestamp(ts).isoformat() + "Z"
            return datetime.fromisoformat(ts.replace("Z","")).isoformat() + "Z"
        except Exception:
            return ts

    def anonymize_sender(self, sender):
        # simple anonymization using lowercase
        return "user:" + str(abs(hash(sender)) % (10**8))

    def run(self, session):
        payload = session.get("input")
        if payload is None:
            raise ValueError("No input in session under 'input' key.")
        conv_id = payload.get("conversation_id", "conv-unknown")
        msgs = payload.get("messages", [])
        cleaned = []
        for m in msgs:
            text = self.sanitize_text(m.get("text",""))
            ts = self.normalize_ts(m.get("timestamp", ""))
            sender = m.get("sender","unknown")
            if self.anonymize:
                sender = self.anonymize_sender(sender)
            cleaned.append({
                "id": m.get("id"),
                "sender": sender,
                "text": text,
                "timestamp": ts
            })
        session.set("conversation_id", conv_id)
        session.set("messages", cleaned)
        logger.info("Ingested %d messages.", len(cleaned))
        return {"messages_count": len(cleaned)}
