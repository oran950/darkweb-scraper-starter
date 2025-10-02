# Darkweb Scraper Starter 🕵️‍♀️🧅
A research/OSINT-oriented starter kit for safely and ethically crawling **Tor (.onion)** sites.
**Goals:** robust architecture, legal/ethical defaults, throttled & observable crawling, and modular extractors.

> ⚠️ **Ethics & legality first.** This project is for **research and academic** use.
> You are solely responsible for complying with laws, terms of service, and institutional policies.
> Do **not** target illegal content or services. This template enforces allow-lists and rate limits by default.

---

## ✨ Features
- **Dockerized Tor** (SOCKS5) with health checks & optional identity rotation
- **Allow-list targets** via `configs/targets.yaml` (no scraping outside what you explicitly permit)
- **Throttled crawling** (per-domain rate limits, polite delays, backoff)
- **Pluggable pipeline**: `fetch → parse → normalize → redact → store`
- **Content redaction** (PII heuristics; opt-in configurable)
- **Screenshot capture** (Firefox-based visual evidence collection)
- **Structured outputs** (JSONL/SQLite/OpenSearch-ready)
- **Observability** (rotating logs, metrics stub, run IDs)
- **GitHub Actions** CI: lint, tests, safety checks
- **Synthetic "playground"** target to test locally (no real Tor needed)

## 🧱 Architecture
```
/darkweb-scraper-starter
├─ src/
│  ├─ core/                 # plumbing (fetch, retry, proxy, rate limit)
│  ├─ pipelines/            # parse → normalize → redact → store
│  ├─ targets/              # per-target spiders/config (examples)
│  ├─ utils/                # helpers (pii, text, time, ids)
│  └─ app.py                # CLI entry
├─ configs/
│  ├─ targets.yaml          # allow-list & crawl budgets
│  └─ settings.yaml         # global settings (timeouts, delays ...)
├─ playground/              # synthetic site + fixtures
├─ storage/                 # outputs (jsonl/sqlite) – gitignored
├─ docker/
│  ├─ tor/Dockerfile
│  └─ tor/torrc
├─ .github/workflows/ci.yml
├─ .env.example
├─ docker-compose.yml
├─ pyproject.toml
├─ LICENSE
└─ README.md
```

**Data flow:**  
`Scheduler → Fetcher (Tor proxy) → Parser (BeautifulSoup/selectors) → Normalizer (dedupe/clean) → Redactor (PII) → Sink (JSONL/SQLite)`

---

## 🚀 Quickstart

### 1) Clone & prepare
```bash
git clone https://github.com/yourname/darkweb-scraper-starter.git
cd darkweb-scraper-starter
cp .env.example .env
```

### 2) Option A — Run with Docker (Tor + Screenshots included)
```bash
# Start all services (Tor + Playground + App with screenshots)
docker compose up --build

# Or run manually with screenshots
docker compose run --rm app python -m src.app run --target playground --screenshots
```

### 3) Option B — Local Python (use your own Tor)
- Install Python 3.11+ and Tor locally (SOCKS at 127.0.0.1:9050)
```bash
pip install -e .
# Test with playground (no Tor needed)
python -m src.app run --target playground --no-tor --screenshots
```

### 4) Screenshot Features
```bash
# Enable screenshot capture
python -m src.app run --target playground --screenshots

# Screenshots saved to: storage/screenshots/
# Screenshot paths included in JSONL output
```

**Outputs:** 
- `storage/out/*.jsonl` (data with screenshot_path field)
- `storage/screenshots/*.png` (visual evidence)
- `storage/db.sqlite` (if SQLite enabled)

---

## ⚙️ Configuration

### `.env`
```bash
# Networking
HTTP_TIMEOUT=20
TOR_SOCKS_HOST=tor
TOR_SOCKS_PORT=9050

# Crawl budgets
GLOBAL_MAX_PAGES=200
GLOBAL_MAX_BYTES=50000000

# Redaction
REDACT_PII=true
```

### `configs/settings.yaml`
```yaml
user_agent: "darkweb-scraper-starter/0.1 (+research)"
global_delay_seconds: 3
retry:
  attempts: 3
  backoff_seconds: 2
storage:
  format: jsonl  # jsonl | sqlite
  path: "storage/out"
tor:
  use: true
  host: tor
  port: 9050
redact_pii: true
http_timeout: 20
```

### `configs/targets.yaml`
```yaml
targets:
  - name: playground
    base_url: "http://playground/"
    allowed_patterns:
      - "^http://playground/.*$"
    start_urls:
      - "http://playground/index.html"
    per_target_delay_seconds: 1
    max_pages: 50
    parsers:
      - "simple_forum"
```

---

## 🧪 Playground (safe local target)
The repo ships with a tiny synthetic forum (HTML files) so you can test parsing and pipelines **without Tor**.  
```bash
# Test without screenshots
python -m src.app run --target playground --no-tor

# Test with screenshots (requires Selenium)
python -m src.app run --target playground --no-tor --screenshots
```

---

## 🧩 CLI usage
```bash
# Basic scraping
python -m src.app run --target <name> [--no-tor] [--limit 100] [--export sqlite]

# With screenshot capture
python -m src.app run --target <name> --screenshots

# Utility commands
python -m src.app validate-targets
python -m src.app list-targets
```

---

## 🧪 Tests
```bash
pytest -q
```

---

## 🔍 GitHub Actions CI
- Ruff lint
- PyTest
- Safety vulnerability check

---

## 📜 License
MIT (suitable for templates/tutorials). Replace if your institution requires otherwise.

## 🤝 Contributing
- Keep default guardrails ON in PRs.
- Add/update tests for any parser or sink you change.

## 🗺️ Roadmap
- [ ] Tor ControlPort rotation (opt-in)
- [ ] Robots.txt & politeness adapter (where applicable)
- [ ] OpenSearch sink & dashboards
- [ ] Advanced parser plugins (regex + ML NER)
- [ ] Metrics endpoint + Prometheus exporter
- [ ] Target profiles for workshops
- [ ] Multithreaded fetcher with per-domain buckets
