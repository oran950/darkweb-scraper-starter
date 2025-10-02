from src.utils.redact import redact_pii

def test_redact_pii():
    d = {"text": "Email alice@example.com phone +1-212-555-1234"}
    out = redact_pii(d.copy())
    assert "[REDACTED_EMAIL]" in out["text"]
    assert "[REDACTED_PHONE]" in out["text"]
