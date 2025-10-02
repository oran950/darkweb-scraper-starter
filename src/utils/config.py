import yaml

def load_settings(path: str, env) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    # Overlay minimal env (optional)
    if "HTTP_TIMEOUT" in env:
        cfg["http_timeout"] = int(env["HTTP_TIMEOUT"])
    if "REDACT_PII" in env:
        cfg["redact_pii"] = (env["REDACT_PII"].lower() == "true")
    return cfg

def load_targets(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)
