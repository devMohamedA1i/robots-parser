"""CLI for net-robots-parser."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import parse_robots


def build_parser():
    p = argparse.ArgumentParser(
        prog="net-robots-parser", description="Evaluate robots.txt crawl policies."
    )
    p.add_argument("robots", nargs="?", default="-", type=Path)
    p.add_argument("--url", default=None, help="check this URL/path")
    p.add_argument("--agent", default="*")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        text = (
            sys.stdin.read() if str(args.robots) == "-" else args.robots.read_text(encoding="utf-8")
        )
        robots = parse_robots(text)
        result = {
            "sitemaps": robots.sitemaps,
            "crawl_delay": robots.crawl_delay(args.agent),
            "rules": robots.rules_for(args.agent),
        }
        if args.url:
            result["url"] = args.url
            result["allowed"] = robots.can_fetch(args.url, args.agent)
        print(json.dumps(result, indent=2) if args.json else result)
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
