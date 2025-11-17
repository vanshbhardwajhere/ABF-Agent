# abf-agent/src/tools/pii_detector.py

"""
Advanced PII detector and masker using regex patterns.
Safely masks:
- emails
- phone numbers
- IP addresses
- credit card numbers
- URLs
- usernames (@something)
"""

import re
import hashlib

def _mask(value: str):
    h = hashlib.sha256(value.encode("utf-8")).hexdigest()[:10]
    return f"<PII:{h}>"

# Patterns
EMAIL = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE = re.compile(r"\+?\d[\d\s\-]{7,}\d")
IP = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
CREDIT = re.compile(r"\b(?:\d[ -]*?){13,16}\b")
USERNAME = re.compile(r"@\w+")
URL = re.compile(r"(https?://[^\s]+)")

def mask_pii(text: str):
    # Order matters (longest first)
    text = EMAIL.sub(lambda m: _mask(m.group(0)), text)
    text = URL.sub(lambda m: _mask(m.group(0)), text)
    text = PHONE.sub(lambda m: _mask(m.group(0)), text)
    text = IP.sub(lambda m: _mask(m.group(0)), text)
    text = CREDIT.sub(lambda m: _mask(m.group(0)), text)
    text = USERNAME.sub(lambda m: _mask(m.group(0)), text)
    return text
