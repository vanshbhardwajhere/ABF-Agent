#!/usr/bin/env bash
python -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
# download small spaCy model if not present
python - <<PY
import importlib,sys,subprocess
try:
    import spacy
    spacy.load("en_core_web_sm")
except:
    subprocess.run([sys.executable, "-m", "spacy", "download", "en_core_web_sm"])
PY
echo "Setup complete. Activate with: source venv/bin/activate"
