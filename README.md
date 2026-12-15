# net-robots-parser

Strict `robots.txt` evaluator with wildcard `*` and `$` anchor support, agent-group precedence, longest-match rules, crawl-delay, and sitemaps. Written in Python for networking, protocols, proxies, and parsers, it runs locally and its test suite is fully testable offline.

## Problem

Crawl politeness is specified by longest-match semantics, not first-match. This parser implements groups per user-agent, `*`/`$` patterns, and the allow-wins-tie rule.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Check a URL against a robots file:

```bash
net-robots-parser robots.txt --url /admin/panel --agent MyBot --json
```

3. Or from stdin:

```bash
cat robots.txt | net-robots-parser --url /docs/ --json
```

## Architecture

Patterns compile to anchored regexes (`*` → `.*`, trailing `$` → end anchor). The most specific agent group wins (`*` fallback); among matching rules the longest pattern decides, with Allow winning ties.

## Usage

```python
from net_robots_parser import parse_robots

robots = parse_robots(text)
print(robots.can_fetch("/admin/", "MyBot"))
```

CLI flags: positional `robots` (or `-`), `--url`, `--agent`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
