"""robots.txt parsing and crawl-policy evaluation."""

from __future__ import annotations

import contextlib
import re
from urllib.parse import urlparse


def _pattern_regex(pattern):
    anchored = pattern.endswith("$")
    body = pattern[:-1] if anchored else pattern
    regex = ""
    for ch in body:
        regex += ".*" if ch == "*" else re.escape(ch)
    if anchored:
        regex += "$"
    return re.compile("^" + regex)


class RobotsRules:
    def __init__(self, text=""):
        self.groups = []
        self.sitemaps = []
        current = None
        for raw in str(text).splitlines():
            line = raw.split("#", 1)[0].strip()
            if not line:
                continue
            key, _, value = line.partition(":")
            key = key.strip().lower()
            value = value.strip()
            if key == "user-agent":
                if (
                    current is None
                    or current.get("rules")
                    or current.get("crawl_delay") is not None
                ):
                    current = {"agents": [], "rules": [], "crawl_delay": None}
                    self.groups.append(current)
                current["agents"].append(value.lower())
            elif key == "sitemap":
                self.sitemaps.append(value)
            elif current is None:
                continue
            elif key == "allow" and value:
                current["rules"].append(("allow", value))
            elif key == "disallow" and value:
                current["rules"].append(("disallow", value))
            elif key == "crawl-delay":
                with contextlib.suppress(ValueError):
                    current["crawl_delay"] = float(value)
        for group in self.groups:
            group["compiled"] = [
                (kind, pattern, _pattern_regex(pattern)) for kind, pattern in group["rules"]
            ]

    def _group_for(self, agent):
        agent = agent.lower()
        for group in self.groups:
            if agent in group["agents"]:
                return group
        for group in self.groups:
            if "*" in group["agents"]:
                return group
        return None

    def can_fetch(self, url_or_path, agent="*"):
        parsed = urlparse(str(url_or_path))
        path = parsed.path or "/"
        if parsed.query:
            path += "?" + parsed.query
        group = self._group_for(agent)
        if group is None:
            return True
        best_len = -1
        allowed = True
        for kind, pattern, regex in group["compiled"]:
            if regex.match(path):
                length = len(pattern)
                if length > best_len or (length == best_len and kind == "allow"):
                    best_len = length
                    allowed = kind == "allow"
        return allowed

    def crawl_delay(self, agent="*"):
        group = self._group_for(agent)
        return group.get("crawl_delay") if group else None

    def rules_for(self, agent="*"):
        group = self._group_for(agent)
        if group is None:
            return []
        return [{"type": kind, "pattern": pattern} for kind, pattern in group["rules"]]


def parse_robots(text):
    return RobotsRules(text)
