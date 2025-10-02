import argparse, os, uuid, time, sys
from src.core.runner import Runner
from src.utils.config import load_settings, load_targets

def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd")

    run_p = sub.add_parser("run", help="Run a target crawl")
    run_p.add_argument("--target", required=True, help="Target name in configs/targets.yaml")
    run_p.add_argument("--no-tor", action="store_true")
    run_p.add_argument("--limit", type=int, default=None)
    run_p.add_argument("--export", choices=["jsonl","sqlite"], default=None)
    run_p.add_argument("--screenshots", action="store_true", help="Capture screenshots of scraped pages")

    sub.add_parser("list-targets", help="List configured targets")
    sub.add_parser("validate-targets", help="Validate targets allow-list patterns")

    args = ap.parse_args()

    settings = load_settings("configs/settings.yaml", os.environ)
    targets = load_targets("configs/targets.yaml")
    run_id = f"run_{int(time.time())}_{uuid.uuid4().hex[:6]}"

    if args.cmd == "list-targets":
        for t in targets["targets"]:
            print(f"- {t['name']} (max_pages={t.get('max_pages','?')})")
        sys.exit(0)

    if args.cmd == "validate-targets":
        import re
        ok = True
        for t in targets["targets"]:
            for pat in t.get("allowed_patterns", []):
                try:
                    re.compile(pat)
                except re.error as e:
                    print(f"[ERROR] Invalid regex for target {t['name']}: {pat} :: {e}")
                    ok = False
        print("OK" if ok else "FAILED")
        sys.exit(0 if ok else 2)

    if args.cmd == "run":
        use_tor = not args.no_tor and settings.get("tor", {}).get("use", True)
        Runner(settings, targets, run_id).run(
            target_name=args.target,
            use_tor=use_tor,
            limit=args.limit,
            export=args.export or settings.get("storage", {}).get("format","jsonl"),
            capture_screenshots=args.screenshots,
        )
        sys.exit(0)

    ap.print_help()

if __name__ == "__main__":
    main()
