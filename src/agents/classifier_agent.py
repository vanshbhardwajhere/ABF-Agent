"""
ClassifierAgent: loads a trained sklearn pipeline (vectorizer + model) and predicts intent score.
If no model exists it suggests running train_intent_classifier.py.
"""
from ..core.agent import Agent
import joblib
import os
import numpy as np
import logging

logger = logging.getLogger("ClassifierAgent")

MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "models", "intent_model.pkl")
VECT_PATH = os.path.join(os.path.dirname(__file__), "..", "models", "vectorizer.pkl")

class ClassifierAgent(Agent):
    def __init__(self, name="ClassifierAgent", parallel=False):
        super().__init__(name=name, parallel=parallel)
        self.model = None
        self.vectorizer = None
        self._load()

    def _load(self):
        if os.path.exists(MODEL_PATH) and os.path.exists(VECT_PATH):
            self.model = joblib.load(MODEL_PATH)
            self.vectorizer = joblib.load(VECT_PATH)
            logger.info("Loaded model and vectorizer.")
        else:
            logger.warning("Model or vectorizer not found. Run src/models/train_intent_classifier.py first.")

    def run(self, session):
        messages = session.get("messages", [])
        texts = [m.get("text","") for m in messages]
        if self.model is None or self.vectorizer is None:
            # fallback: naive heuristic scoring
            scores = [0.2 if len(t.split())<3 else 0.5 for t in texts]
            logger.info("Using heuristic fallback classifier.")
        else:
            X = self.vectorizer.transform(texts)
            probs = self.model.predict_proba(X)[:,1]
            scores = probs.tolist()
        per_msg_scores = [{"id": m["id"], "score": float(s)} for m,s in zip(messages, scores)]
        session.set("ml_scores", per_msg_scores)
        overall = float(np.mean([p["score"] for p in per_msg_scores])) if per_msg_scores else 0.0
        session.set("ml_overall", overall)
        logger.info("Classifier set overall score: %.3f", overall)
        return {"ml_overall": overall}
