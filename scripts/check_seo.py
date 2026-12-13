#!/usr/bin/env python3
"""Deterministic SEO, structured-data, internal-link, and metadata validator for PACE docs/."""

from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
SITE_BASE = "https://mahmoudsajjadi.github.io/pace/"

AI_BANNED_RE = re.compile(
    r"\b(chatgpt|claude|gemini|copilot|openai\s+assistant|ai-assisted|written\s+by\s+ai)\b",
    re.IGNORECASE,
)


def expected_canonical(html_path: Path) -> str:
    rel = html_path.relative_to(DOCS).as_posix()
    if rel == "index.html":
        return SITE_BASE
    if rel.endswith("/index.html"):
        return SITE_BASE + rel[: -len("index.html")]
    return SITE_BASE + rel


def check_html_pages(errors: list[str]) -> dict[Path, str]:
    html_files = sorted(DOCS.rglob("*.html"))
    if not html_files:
        errors.append("No HTML files found under docs/.")
        return {}

    titles: dict[str, Path] = {}
    descriptions: dict[str, Path] = {}
    canonicals: dict[Path, str] = {}

    for path in html_files:
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8")

        if not re.search(r'<html\b[^>]*\blang=["\']en["\']', text, re.IGNORECASE):
            errors.append(f"{rel}: missing <html lang=\"en\">.")

        if re.search(r'<meta\b[^>]*name=["\']robots["\'][^>]*noindex', text, re.IGNORECASE):
            errors.append(f"{rel}: unexpected noindex directive.")

        title_m = re.search(r"<title>(.*?)</title>", text, re.S | re.IGNORECASE)
        if not title_m or not title_m.group(1).strip():
            errors.append(f"{rel}: missing or empty <title>.")
        else:
            title = " ".join(title_m.group(1).split())
            if title in titles:
                errors.append(f"{rel}: duplicate <title> also used in {titles[title].relative_to(ROOT).as_posix()}.")
            titles[title] = path

        desc_m = re.search(
            r'<meta\b[^>]*name=["\']description["\'][^>]*content=["\'](.*?)["\']',
            text,
            re.S | re.IGNORECASE,
        )
        if not desc_m or not desc_m.group(1).strip():
            errors.append(f"{rel}: missing or empty <meta name=\"description\">.")
        else:
            desc = " ".join(desc_m.group(1).split())
            if desc in descriptions:
                errors.append(
                    f"{rel}: duplicate meta description also used in {descriptions[desc].relative_to(ROOT).as_posix()}."
                )
            descriptions[desc] = path

        canon_m = re.search(
            r'<link\b[^>]*rel=["\']canonical["\'][^>]*href=["\'](.*?)["\']',
            text,
            re.S | re.IGNORECASE,
        )
        exp_canon = expected_canonical(path)
        if not canon_m:
            errors.append(f"{rel}: missing <link rel=\"canonical\"> (expected {exp_canon}).")
        else:
            actual = canon_m.group(1).strip()
            canonicals[path] = actual
            if actual != exp_canon:
                errors.append(f"{rel}: canonical {actual!r} does not match expected {exp_canon!r}.")

        for og_prop in ("og:title", "og:description", "og:url"):
            if not re.search(rf'property=["\']{re.escape(og_prop)}["\']', text, re.IGNORECASE):
                errors.append(f"{rel}: missing Open Graph tag {og_prop}.")

        ld_blocks = re.findall(
            r'<script\b[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
            text,
            re.S | re.IGNORECASE,
        )
        if not ld_blocks:
            errors.append(f"{rel}: missing JSON-LD structured data block.")
        for idx, block in enumerate(ld_blocks, start=1):
            try:
                json.loads(block)
            except json.JSONDecodeError as exc:
                errors.append(f"{rel}: invalid JSON-LD block #{idx}: {exc}.")

        # Check relative internal href/src links resolve inside docs/
        for attr, target in re.findall(r'\b(href|src)=["\']([^"\']+)["\']', text, re.IGNORECASE):
            target = target.strip()
            if (
                not target
                or target.startswith(("#", "http://", "https://", "mailto:", "javascript:", "data:"))
            ):
                continue
            clean = urlsplit(target).path
            if not clean:
                continue
            resolved = (path.parent / clean).resolve()
            if resolved.is_dir():
                resolved = resolved / "index.html"
            if not resolved.exists():
                errors.append(f"{rel}: broken relative {attr}={target!r} (resolved {resolved}).")

        if "\u2014" in text or "&mdash;" in text:
            errors.append(f"{rel}: contains em dash character or &mdash; entity.")

        m_ai = AI_BANNED_RE.search(text)
        if m_ai:
            errors.append(f"{rel}: contains disallowed AI assistant mention {m_ai.group(0)!r}.")

    return canonicals


def check_sitemap(canonicals: dict[Path, str], errors: list[str]) -> None:
    sitemap_path = DOCS / "sitemap.xml"
    if not sitemap_path.exists():
        errors.append("docs/sitemap.xml is missing.")
        return

    try:
        tree = ET.parse(sitemap_path)
    except ET.ParseError as exc:
        errors.append(f"docs/sitemap.xml: invalid XML: {exc}.")
        return

    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = {el.text.strip() for el in tree.getroot().findall("sm:url/sm:loc", ns) if el.text}
    for path, canon in canonicals.items():
        if canon not in locs:
            errors.append(
                f"docs/sitemap.xml: missing canonical URL {canon} for {path.relative_to(ROOT).as_posix()}."
            )

    for loc in sorted(locs):
        if not loc.startswith(SITE_BASE):
            errors.append(f"docs/sitemap.xml: URL outside site base: {loc}.")
            continue
        rel = loc[len(SITE_BASE) :]
        target = DOCS / "index.html" if rel == "" else (DOCS / rel / "index.html" if rel.endswith("/") else DOCS / rel)
        if not target.exists():
            errors.append(f"docs/sitemap.xml: listed URL does not map to an existing file: {loc}.")


def check_metadata_consistency(errors: list[str]) -> None:
    meta_path = ROOT / "project-metadata.json"
    if not meta_path.exists():
        errors.append("project-metadata.json is missing at repository root.")
        return

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    version = meta.get("version", "")
    arxiv_id = meta.get("paper", {}).get("arxiv_id", "")
    paper_doi = meta.get("paper", {}).get("doi", "")

    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    if f'version = "{version}"' not in pyproject:
        errors.append(f"pyproject.toml version does not match project-metadata.json ({version}).")

    cff = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    if f'version: "{version}"' not in cff:
        errors.append(f"CITATION.cff version does not match project-metadata.json ({version}).")
    if paper_doi and paper_doi not in cff:
        errors.append(f"CITATION.cff missing paper DOI {paper_doi}.")

    index_html = (DOCS / "index.html").read_text(encoding="utf-8")
    if arxiv_id and arxiv_id not in index_html:
        errors.append(f"docs/index.html missing arXiv ID {arxiv_id}.")

    root_llms = ROOT / "llms.txt"
    docs_llms = DOCS / "llms.txt"
    if not root_llms.exists() or not docs_llms.exists():
        errors.append("Both llms.txt and docs/llms.txt must exist.")
    elif root_llms.read_text(encoding="utf-8") != docs_llms.read_text(encoding="utf-8"):
        errors.append("Root llms.txt and docs/llms.txt are out of sync.")


def main() -> int:
    errors: list[str] = []
    canonicals = check_html_pages(errors)
    check_sitemap(canonicals, errors)
    check_metadata_consistency(errors)

    if errors:
        print(f"SEO/metadata validation FAILED ({len(errors)} issue(s)):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"SEO/metadata validation PASSED ({len(canonicals)} HTML pages, sitemap, and metadata verified).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
