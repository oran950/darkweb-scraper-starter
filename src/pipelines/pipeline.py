from bs4 import BeautifulSoup
from src.utils.redact import redact_pii
from src.utils.storage import JsonlSink, SqliteSink

class Pipeline:
    def __init__(self, settings, export="jsonl"):
        self.settings = settings
        if export == "sqlite":
            self.sink = SqliteSink("storage/db.sqlite")
        else:
            self.sink = JsonlSink(settings.get("storage", {}).get("path", "storage/out"))

    def parse_and_process(self, html, url, parsers):
        soup = BeautifulSoup(html, "html.parser")
        title = soup.title.text.strip() if soup.title else None
        text = soup.get_text(" ", strip=True)[:10000]
        data = {"url": url, "title": title, "text": text}
        if self.settings.get("redact_pii", True):
            data = redact_pii(data)
        return data

    def store(self, record):
        self.sink.write(record)

    def close(self):
        self.sink.close()
