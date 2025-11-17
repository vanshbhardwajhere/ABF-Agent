from src.tools.pii_detector import mask_pii

def test_mask_email():
    s = "Contact me at john.doe@example.com"
    out = mask_pii(s)
    assert "<PII:" in out
