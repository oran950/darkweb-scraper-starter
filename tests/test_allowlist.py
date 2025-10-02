from src.utils.allowlist import Allowlist

def test_allowlist_basic():
    al = Allowlist([r"^http://playground/.*$"])
    assert al.permit("http://playground/index.html")
    assert not al.permit("http://example.com/")
