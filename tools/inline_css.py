"""Inline the shared stylesheets into every page of a staged site copy.

Run by .github/workflows/deploy.yml on _site/ after staging. The four render-blocking
stylesheet requests become one <style> block, so the first paint does not wait for
them. Source pages in the repository keep their normal <link> tags.

    python tools/inline_css.py _site

Uses the standard library only. Exits with an error, before writing anything, if a
page does not have the expected stylesheet links.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

SHEETS = [
    "_assets/fonts.css",
    "_assets/vendor/fontawesome/icons.css",
    "_assets/style.css",
    "_assets/interactive.css",
]
LINK = re.compile(r'<link rel="stylesheet" href="((?:\.\./)?)(_assets/[^"]+\.css)">')


def compact(css: str) -> str:
    """Drop comments (except /*! licences) and collapse whitespace. Nothing else changes."""
    css = re.sub(r"/\*(?!!).*?\*/", "", css, flags=re.S)
    return re.sub(r"\s+", " ", css).strip()


def bundle(site: Path, prefix: str) -> str:
    parts = []
    for sheet in SHEETS:
        folder = prefix + sheet.rsplit("/", 1)[0] + "/"
        css = compact((site / sheet).read_text(encoding="utf-8"))
        # url() is relative to the stylesheet, but to the page once it is inlined.
        css = re.sub(
            r"url\(\s*(['\"]?)(?!data:|https?:|/|#)([^'\")]+)\1\s*\)",
            lambda m: f'url("{folder}{m.group(2)}")',
            css,
        )
        parts.append(css)
    css = "\n".join(parts)
    if "</style" in css.lower():
        raise ValueError("stylesheet text would close the <style> element")
    return f'<style data-inlined-css="{" ".join(SHEETS)}">{css}</style>'


def inline(site: Path, page: Path) -> str:
    html = page.read_text(encoding="utf-8")
    links = LINK.findall(html)
    if [sheet for _, sheet in links] != SHEETS or html.count('rel="stylesheet"') != len(SHEETS):
        raise ValueError(f"{page}: expected exactly these stylesheets in order: {SHEETS}")
    style = bundle(site, links[0][0])
    replacements = iter([style, "", "", ""])
    return LINK.sub(lambda _: next(replacements), html)


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    site = Path(sys.argv[1])
    pages = [*sorted(site.glob("*.html")), *sorted(site.glob("pages/*.html"))]
    if not pages:
        sys.exit(f"No pages found in {site}")
    results = [(page, inline(site, page)) for page in pages]
    for page, html in results:
        page.write_text(html, encoding="utf-8", newline="")
    print(f"Inlined CSS into {len(results)} pages")


if __name__ == "__main__":
    main()
