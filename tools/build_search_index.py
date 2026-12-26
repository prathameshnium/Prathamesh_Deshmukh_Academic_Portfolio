"""Generate a compact pre-built search index (_assets/search-index.json).

Replaces 15 runtime HTML fetches + DOMParser passes on pages/search.html
with a single JSON request. Uses Python's standard library only.
"""

from __future__ import annotations

import json
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "_assets" / "search-index.json"
SOCIAL_PATH = ROOT / "_assets" / "social-search-index.json"

# Relative to /pages/, matching _assets/js/search.js PAGES array.
PAGES = [
    "../index.html",
    "blog.html",
    "computational-works.html",
    "cv.html",
    "cv-academic.html",
    "cv-technical.html",
    "gallery.html",
    "hardware-development.html",
    "presentations.html",
    "project-pica.html",
    "Project_Kusanagi-AI.html",
    "Project_TupperTransformer.html",
    "research.html",
    "resources.html",
    "sitemap.html",
    "Sudip_Mukherjee_Materials_Physics_Lab.html",
]


class TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.in_body = False
        self.in_title = False
        self.skip_depth = 0
        self.title_parts: list[str] = []
        self.body_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        if t == "body":
            self.in_body = True
        elif t == "title":
            self.in_title = True
        elif t in {"script", "style", "noscript"}:
            self.skip_depth += 1

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "body":
            self.in_body = False
        elif t == "title":
            self.in_title = False
        elif t in {"script", "style", "noscript"} and self.skip_depth > 0:
            self.skip_depth -= 1

    def handle_data(self, data: str) -> None:
        if self.skip_depth > 0:
            return
        if self.in_title:
            self.title_parts.append(data)
        elif self.in_body:
            self.body_parts.append(data)


def extract_page(rel_from_pages: str) -> dict[str, str]:
    file_path = (ROOT / "pages" / rel_from_pages).resolve()
    parser = TextExtractor()
    parser.feed(file_path.read_text(encoding="utf-8"))
    title = re.sub(r"\s+", " ", "".join(parser.title_parts)).strip() or rel_from_pages
    content = re.sub(r"\s+", " ", "".join(parser.body_parts)).strip()
    return {
        "path": rel_from_pages,
        "title": title,
        "content": content,
    }


def main() -> None:
    entries: list[dict[str, str]] = []
    if SOCIAL_PATH.exists():
        social = json.loads(SOCIAL_PATH.read_text(encoding="utf-8"))
        for item in social:
            entries.append(
                {
                    "url": item["url"],
                    "title": item["title"],
                    "content": item["content"],
                }
            )
    for rel in PAGES:
        entries.append(extract_page(rel))

    OUT_PATH.write_text(
        json.dumps(entries, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    print(f"Wrote {len(entries)} search entries ({OUT_PATH.stat().st_size / 1024:.1f} KB) to {OUT_PATH.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
