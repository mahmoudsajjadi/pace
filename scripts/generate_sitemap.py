"""Generate docs/sitemap.xml and docs/sitemap.txt from the canonical docs/ HTML inventory."""
from __future__ import annotations

import pathlib
import re
import subprocess
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

BASE = "https://mahmoudsajjadi.github.io/pace/"
REPO = pathlib.Path(__file__).resolve().parent.parent
DOCS = REPO / "docs"
EXTRA_ASSETS = ["assets/pace_cheatsheet.pdf"]


def git_lastmod(path: pathlib.Path, fallback: str) -> str:
    try:
        res = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", str(path.relative_to(REPO))],
            cwd=REPO,
            capture_output=True,
            text=True,
            timeout=5,
        )
        out = res.stdout.strip()
        if re.match(r"^\d{4}-\d{2}-\d{2}$", out):
            return out
    except Exception:
        pass
    return fallback


def collect_canonical_entries(today: str) -> list[tuple[str, str]]:
    entries: dict[str, str] = {}
    for html_file in sorted(DOCS.rglob("*.html")):
        txt = html_file.read_text(encoding="utf-8", errors="replace")
        if re.search(r'content="[^"]*noindex', txt, re.I):
            continue
        m = re.search(r'<link\s+rel="canonical"\s+href="([^"]+)"', txt, re.I)
        if m:
            entries[m.group(1).strip()] = git_lastmod(html_file, today)
    for asset in EXTRA_ASSETS:
        asset_path = DOCS / asset
        if asset_path.exists():
            entries[BASE + asset] = git_lastmod(asset_path, today)
    return sorted(entries.items(), key=lambda x: x[0])


def main() -> None:
    sitemap_xml = DOCS / "sitemap.xml"
    sitemap_txt = DOCS / "sitemap.txt"
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    entries = collect_canonical_entries(today)
    urlset = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for u, lm in entries:
        url_el = ET.SubElement(urlset, "url")
        ET.SubElement(url_el, "loc").text = u
        ET.SubElement(url_el, "lastmod").text = lm

    tree = ET.ElementTree(urlset)
    ET.indent(tree, space="  ")
    tree.write(sitemap_xml, encoding="utf-8", xml_declaration=True)
    sitemap_txt.write_text("\n".join(u for u, _ in entries) + "\n", encoding="utf-8")
    unique_dates = len({lm for _, lm in entries})
    print(f"Generated {len(entries)} canonical URLs ({unique_dates} distinct lastmod dates)")


if __name__ == "__main__":
    main()
