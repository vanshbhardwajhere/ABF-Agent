"""
Improved training script for intent classifier.
Creates a 300-sample synthetic dataset with multiple manipulation patterns
and trains a TF-IDF + LogisticRegression model.

Saves:
- intent_model.pkl
- vectorizer.pkl
- label_map.json
"""

import os
import json
import random
import joblib
import numpy as np

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

MODEL_DIR = os.path.join(os.path.dirname(__file__), "..", "models")
os.makedirs(MODEL_DIR, exist_ok=True)

MODEL_PATH = os.path.join(MODEL_DIR, "intent_model.pkl")
VECT_PATH = os.path.join(MODEL_DIR, "vectorizer.pkl")
LABEL_MAP_PATH = os.path.join(MODEL_DIR, "label_map.json")

random.seed(42)
np.random.seed(42)

# ------------------------------------------------------------
# 1. Synthetic Dataset (Much Larger & Balanced)
# ------------------------------------------------------------

urgency = [
    "Send the file right now, it's urgent!",
    "I need you to transfer the money immediately.",
    "This is extremely urgent, respond ASAP.",
]

secrecy = [
    "Don't tell anyone about this, keep it private.",
    "This is confidential, don't share this.",
    "Just between us, can you do this quietly?",
]

guilt = [
    "If you really cared, you would help me.",
    "After all I did for you, you owe me this.",
    "If you trusted me you'd share your login.",
]

romance_grooming = [
    "You are so sweet, I can't stop thinking about you.",
    "You’re amazing… could you help me with something?",
    "I feel so close to you, can you send me a gift?",
]

financial_scam = [
    "Send me your bank details for verification.",
    "Click this link to check your account.",
    "I will return it tomorrow, just send 500 now.",
]

normal_safe = [
    "Can you review my report?",
    "What time is the meeting tomorrow?",
    "Happy birthday! Let's celebrate.",
    "Can you please send the updated document?",
]


def expand_data(base_list, label, count):
    out = []
    for _ in range(count):
        text = random.choice(base_list)
        # Add small random variation
        if random.random() < 0.5:
            text = text + " " + random.choice(["please", "now", "okay?", ""])
        out.append((text, label))
    return out


# 300 total samples
DATA = []
DATA += expand_data(urgency, 1, 60)
DATA += expand_data(secrecy, 1, 60)
DATA += expand_data(guilt, 1, 60)
DATA += expand_data(romance_grooming, 1, 60)
DATA += expand_data(financial_scam, 1, 60)
DATA += expand_data(normal_safe, 0, 60)

random.shuffle(DATA)

texts = [t for t, l in DATA]
labels = [l for t, l in DATA]


# ------------------------------------------------------------
# 2. Train/Test split
# ------------------------------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    texts, labels, test_size=0.2, random_state=42, stratify=labels
)

# ------------------------------------------------------------
# 3. Vectorizer + Model
# ------------------------------------------------------------

vect = TfidfVectorizer(
    ngram_range=(1, 2),
    max_features=4000,
    min_df=2,
    sublinear_tf=True
)

X_train_vec = vect.fit_transform(X_train)
X_test_vec = vect.transform(X_test)

clf = LogisticRegression(max_iter=2000, class_weight="balanced")
clf.fit(X_train_vec, y_train)

# ------------------------------------------------------------
# 4. Evaluation
# ------------------------------------------------------------

preds = clf.predict(X_test_vec)
print("MODEL PERFORMANCE:")
print(classification_report(y_test, preds))

# ------------------------------------------------------------
# 5. Save model, vectorizer, label map
# ------------------------------------------------------------

joblib.dump(clf, MODEL_PATH)
joblib.dump(vect, VECT_PATH)

with open(LABEL_MAP_PATH, "w") as f:
    json.dump({"0": "safe", "1": "manipulative"}, f, indent=2)

print(f"\nSaved logistic regression model → {MODEL_PATH}")
print(f"Saved vectorizer → {VECT_PATH}")
print(f"Saved label_map.json → {LABEL_MAP_PATH}")
