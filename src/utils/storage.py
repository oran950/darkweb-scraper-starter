import os, json, sqlite3
from datetime import datetime

class JsonlSink:
    def __init__(self, out_dir: str):
        self.out_dir = out_dir
        os.makedirs(out_dir, exist_ok=True)
        ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        self.path = os.path.join(out_dir, f"records_{ts}.jsonl")
        self.f = open(self.path, "w", encoding="utf-8")

    def write(self, record: dict):
        self.f.write(json.dumps(record, ensure_ascii=False) + "\n")

    def close(self):
        self.f.close()

class SqliteSink:
    def __init__(self, db_path: str):
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.conn = sqlite3.connect(db_path)
        cur = self.conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT,
                title TEXT,
                text TEXT
            )
        """)
        self.conn.commit()

    def write(self, record: dict):
        cur = self.conn.cursor()
        cur.execute("INSERT INTO records(url, title, text) VALUES(?,?,?)",
                    (record.get("url"), record.get("title"), record.get("text")))
        self.conn.commit()

    def close(self):
        self.conn.close()
