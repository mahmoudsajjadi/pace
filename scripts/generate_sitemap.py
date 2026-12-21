"""Generate docs/sitemap.xml and docs/sitemap.txt from the canonical docs/ HTML inventory."""
from __future__ import annotations

import pathlib
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

BASE = "https://mahmoudsajjadi.github.io/pace/"
DOCS = pathlib.Path(__file__).resolve().parent.parent / "docs"
EXTRA_ASSETS = ["assets/pace_cheatsheet.pdf"]


def existing_lastmods(sitemap_path: pathlib.Path) -> dict[str, str]:
    if not sitemap_path.exists():
        return {}
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    tree = ET.parse(sitemap_path)
    out: dict[str, str] = {}
    for url_el in tree.getroot().findall("sm:url", ns):
        loc = url_el.findtext("sm:loc", default="", namespaces=ns).strip()
        lm = url_el.findtext("sm:lastmod", default="", namespaces=ns).strip()
        if loc and lm:
            out[loc] = lm
    return out


def collect_canonical_urls() -> list[str]:
    urls: set[str] = set()
    for html_file in sorted(DOCS.rglob("*.html")):
        txt = html_file.read_text(encoding="utf-8", errors="replace")
        if re.search(r'content="[^"]*noindex', txt, re.I):
            continue
        m = re.search(r'<link\s+rel="canonical"\s+href="([^"]+)"', txt, re.I)
        if m:
            urls.add(m.group(1).strip())
    for asset in EXTRA_ASSETS:
        if (DOCS / asset).exists():
            urls.add(BASE + asset)
    return sorted(urls)


def main() -> None:
    sitemap_xml = DOCS / "sitemap.xml"
    sitemap_txt = DOCS / "sitemap.txt"
    old_lm = existing_lastmods(sitemap_xml)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    urls = collect_canonical_urls()
    urlset = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for u in urls:
        url_el = ET.SubElement(urlset, "url")
        ET.SubElement(url_el, "loc").text = u
        ET.SubElement(url_el, "lastmod").text = old_lm.get(u, today)

    tree = ET.ElementTree(urlset)
    ET.indent(tree, space="  ")
    tree.write(sitemap_xml, encoding="utf-8", xml_declaration=True)
    sitemap_txt.write_text("\n".join(urls) + "\n", encoding="utf-8")
    print(f"Generated {len(urls)} canonical URLs in sitemap.xml and sitemap.txt")


if __name__ == "__main__":
    main()
