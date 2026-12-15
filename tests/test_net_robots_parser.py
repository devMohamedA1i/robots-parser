import json

from net_robots_parser import parse_robots
from net_robots_parser.cli import main

ROBOTS = """
User-agent: *
Disallow: /admin/
Allow: /admin/public$
Crawl-delay: 2

User-agent: NewsBot
Disallow: /

Sitemap: https://example.com/sitemap.xml
"""


def test_specific_agent_wins():
    robots = parse_robots(ROBOTS)
    assert robots.can_fetch("/admin/panel", "*") is False
    assert robots.can_fetch("/admin/public", "*") is True
    assert robots.can_fetch("/anything", "NewsBot") is False
    assert robots.crawl_delay("*") == 2
    assert robots.sitemaps == ["https://example.com/sitemap.xml"]


def test_wildcards():
    robots = parse_robots("User-agent: *\nDisallow: /*.pdf$\n")
    assert robots.can_fetch("/doc.pdf", "*") is False
    assert robots.can_fetch("/doc.pdfx", "*") is True


def test_cli(tmp_path, capsys):
    robots_file = tmp_path / "robots.txt"
    robots_file.write_text(ROBOTS)
    assert main([str(robots_file), "--url", "/admin/panel", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["allowed"] is False
