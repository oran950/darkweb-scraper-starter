import types
from src.core.fetch import Fetcher
from src.utils.allowlist import Allowlist

class DummyResp:
    status_code = 200
    text = "<html><head><title>T</title></head><body><a href='/a.html'>A</a></body></html>"

class DummySession:
    def __init__(self):
        self.headers = {}
    def get(self, url, timeout=10, proxies=None):
        return DummyResp()

def test_fetcher_allows_links(monkeypatch):
    settings = {"user_agent":"x","http_timeout":1,"global_delay_seconds":0}
    f = Fetcher(settings, use_tor=False, allowlist=Allowlist([r"^http://playground/.*$"]))
    # monkeypatch the requests session
    f.session = DummySession()
    html, links = f.get("http://playground/index.html", delay=0)
    assert "title" in html.lower()
    assert links and links[0].endswith("/a.html")
