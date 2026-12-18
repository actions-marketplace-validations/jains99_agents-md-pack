#!/usr/bin/env python3
"""Tell IndexNow (Bing, Yandex, Seznam, Naver, Yep, Internet Archive, Amazonbot) that pages changed.

Usage:
    python3 scripts/indexnow.py --before <sha> --after <sha>
    python3 scripts/indexnow.py --force-path docs/leaderboard.html

Only docs/index.html and docs/leaderboard.html are announced. The key file lives at
docs/<key>.txt, which Pages serves under /agents-md-pack/, so keyLocation names that full URL.
A 200 or 202 means the endpoint received the request; it does not mean the page was crawled.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOST = "jains99.github.io"
SITE = f"https://{HOST}/agents-md-pack/"
URLS = {
    "docs/index.html": SITE,
    "docs/leaderboard.html": f"{SITE}leaderboard.html",
}
ENDPOINT = "https://api.indexnow.org/indexnow"


def key_and_location(path: Path) -> tuple[str, str]:
    key = path.read_text(encoding="utf-8").strip()
    return key, f"{SITE}{path.name}"


def changed_paths(before: str, after: str) -> list[str]:
    if not before or set(before) == {"0"}:
        return []
    out = subprocess.run(["git", "diff", "--name-only", before, after], cwd=ROOT,
                         capture_output=True, text=True, check=False)
    return [p.strip() for p in out.stdout.splitlines() if p.strip()]


def main() -> int:
    ap = argparse.ArgumentParser(description="Submit changed Pages URLs to IndexNow.")
    ap.add_argument("--before", default="")
    ap.add_argument("--after", default="HEAD")
    ap.add_argument("--force-path", action="append", default=[], help="docs/... path to announce even if the diff does not show it")
    ap.add_argument("--key-file", default="", help="default: the single docs/<32-hex>.txt file")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check-key", metavar="URL", help="also fetch the key file and confirm it serves the key, then exit")
    args = ap.parse_args()

    key_file = Path(args.key_file) if args.key_file else None
    if key_file is None:
        candidates = [p for p in (ROOT / "docs").glob("*.txt") if p.stem == p.read_text(encoding="utf-8").strip() and len(p.stem) in range(8, 129)]
        if len(candidates) != 1:
            print(f"expected one key file under docs/, found {len(candidates)}", file=sys.stderr)
            return 1
        key_file = candidates[0]
    key, location = key_and_location(key_file)

    if args.check_key:
        body = urllib.request.urlopen(args.check_key, timeout=30).read().decode("utf-8").strip()
        ok = body == key
        print(f"key file {args.check_key}: {'serves the key' if ok else 'DOES NOT MATCH'}")
        return 0 if ok else 1

    paths = args.force_path or changed_paths(args.before, args.after)
    urls = [URLS[p] for p in paths if p in URLS]
    if not urls:
        print("no changed pages to announce")
        return 0
    payload = {"host": HOST, "key": key, "keyLocation": location, "urlList": sorted(set(urls))}
    if args.dry_run:
        print("would POST", json.dumps(payload))
        return 0
    req = urllib.request.Request(ENDPOINT, data=json.dumps(payload).encode("utf-8"), method="POST",
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            print(f"IndexNow {resp.status}: submitted {', '.join(payload['urlList'])}")
            return 0 if resp.status in (200, 202) else 1
    except urllib.error.HTTPError as exc:
        print(f"IndexNow {exc.code}: {exc.read().decode('utf-8', 'replace')[:300]}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
