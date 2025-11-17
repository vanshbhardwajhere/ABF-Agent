"""
ExtractorAgent: extracts simple linguistic and lexical features.
Uses spaCy small model if available, otherwise falls back to simple heuristics.
"""
from ..core.agent import Agent
import logging
import re
try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
except Exception:
    nlp = None

logger = logging.getLogger("ExtractorAgent")

URGENCY_PATTERNS = [
    r'urgent',
    r'ASAP',
    r'right now',
    r'now or never',
    r'immediately',
    r'give me',
    r'transfer',
    r'pay now',
]

class ExtractorAgent(Agent):
    def __init__(self, name="ExtractorAgent", parallel=True):
        super().__init__(name=name, parallel=parallel)

    def simple_features(self, text):
        features = {}
        features["length"] = len(text)
        features["word_count"] = len(text.split())
        features["exclamations"] = text.count("!")
        features["question_marks"] = text.count("?")
        features["uppercase_words"] = sum(1 for w in text.split() if w.isupper() and len(w)>1)
        features["urgency_hits"] = sum(1 for p in URGENCY_PATTERNS if re.search(p, text, re.I))
        return features

    def run(self, session):
        messages = session.get("messages", [])
        per_msg = []
        global_stats = {"total_words":0}
        for m in messages:
            text = m.get("text","")
            feats = self.simple_features(text)
            # pronoun usage via spaCy if available
            pronouns = 0
            if nlp:
                doc = nlp(text)
                pronouns = sum(1 for t in doc if t.pos_ == "PRON")
            else:
                pronouns = sum(1 for w in text.lower().split() if w in ("i","you","we","they","he","she","him","her"))
            feats["pronouns"] = pronouns
            per_msg.append({"id": m["id"], "features": feats})
            global_stats["total_words"] += feats["word_count"]
        session.set("extractor_per_msg", per_msg)
        session.set("extractor_stats", global_stats)
        logger.info("Extractor produced features for %d messages", len(per_msg))
        return {"per_msg_count": len(per_msg)}
