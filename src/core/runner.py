from src.core.fetch import Fetcher
from src.pipelines.pipeline import Pipeline
from src.utils.allowlist import Allowlist
from src.utils.logging import get_logger

class Runner:
    def __init__(self, settings, targets, run_id):
        self.settings = settings
        self.targets = {t["name"]: t for t in targets["targets"]}
        self.run_id = run_id
        self.log = get_logger(run_id)

    def run(self, target_name, use_tor, limit, export, capture_screenshots=False):
        if target_name not in self.targets:
            raise KeyError(f"Unknown target: {target_name}")

        target = self.targets[target_name]
        allow = Allowlist(target.get("allowed_patterns", []))
        fetcher = Fetcher(self.settings, use_tor=use_tor, allowlist=allow, capture_screenshots=capture_screenshots)
        pipeline = Pipeline(self.settings, export=export)

        pages_seen = 0
        queue = list(target.get("start_urls", []))
        seen = set()

        while queue and (limit is None or pages_seen < limit):
            url = queue.pop(0)
            if url in seen:
                continue
            seen.add(url)

            html, links, screenshot_path = fetcher.get(url, delay=target.get("per_target_delay_seconds", 1))
            if not html:
                continue

            record = pipeline.parse_and_process(html, url, target.get("parsers", []))
            if record:
                # Add screenshot path to record if available
                if screenshot_path:
                    record["screenshot_path"] = screenshot_path
                pipeline.store(record)

            for link in links:
                if allow.permit(link):
                    queue.append(link)

            pages_seen += 1

        pipeline.close()
        fetcher.close()
        self.log.info(f"Completed target={target_name} pages={pages_seen}")
