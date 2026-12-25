"""Automated verification suite for Prathamesh Deshmukh's Academic Portfolio.

Runs with the Python standard library only (zero third-party dependencies):
    python -m unittest discover -s tests -v
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML_FILES = [ROOT / "index.html", ROOT / "404.html"] + sorted((ROOT / "pages").glob("*.html"))
JS_FILES = sorted((ROOT / "_assets" / "js").glob("*.js"))
STYLE_CSS = (ROOT / "_assets" / "style.css").read_text(encoding="utf-8")
INTERACTIVE_CSS = (ROOT / "_assets" / "interactive.css").read_text(encoding="utf-8")
FA_CSS = (ROOT / "_assets" / "vendor" / "fontawesome" / "icons.css").read_text(encoding="utf-8")
ALL_CSS = STYLE_CSS + "\n" + INTERACTIVE_CSS + "\n" + FA_CSS

# Standard HTML / JS hook classes that are selectors or state markers rather than CSS utility rules.
DYNAMIC_OR_HOOK_CLASSES = {
    "nav-dropdown",
    "mobile-accordion-button",
    "dropdown-menu",
    "social-icon",
    "stat-link",
    "site-brand",
    "group",
    "js-reveal",
    "is-visible",
    "copied",
    "active",
    "equipment-list",
}


def class_defined_in_css(cls: str) -> bool:
    if cls in DYNAMIC_OR_HOOK_CLASSES:
        return True
    escaped = re.sub(r"([:/.\[\]])", r"\\\1", cls)
    needle = "." + escaped
    idx = 0
    while True:
        idx = ALL_CSS.find(needle, idx)
        if idx == -1:
            return False
        end = idx + len(needle)
        if end == len(ALL_CSS) or ALL_CSS[end] not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_":
            return True
        idx = end


def strip_html_comments(html: str) -> str:
    return re.sub(r"<!--.*?-->", "", html, flags=re.S)


class TestHtmlStructureAndAccessibility(unittest.TestCase):
    def test_expected_html_pages_exist(self) -> None:
        self.assertGreaterEqual(len(HTML_FILES), 16, "Expected root pages + pages/*.html")

    def test_single_h1_and_landmarks_on_every_page(self) -> None:
        for path in HTML_FILES:
            with self.subTest(page=path.relative_to(ROOT).as_posix()):
                html = strip_html_comments(path.read_text(encoding="utf-8"))
                h1_matches = re.findall(r"<h1\b", html, flags=re.I)
                self.assertEqual(len(h1_matches), 1, f"{path.name} must contain exactly one <h1>")
                self.assertRegex(html, r'<main\b[^>]*id="main-content"', f"{path.name} missing <main id=\"main-content\">")
                self.assertRegex(html, r'<header\b[^>]*id="site-header"', f"{path.name} missing <header id=\"site-header\">")
                self.assertRegex(html, r'<footer\b[^>]*id="site-footer"', f"{path.name} missing <footer id=\"site-footer\">")

    def test_shared_assets_and_font_preloads_present(self) -> None:
        for path in HTML_FILES:
            with self.subTest(page=path.relative_to(ROOT).as_posix()):
                html = path.read_text(encoding="utf-8")
                self.assertNotIn('id="preloader"', html, f"{path.name} still has blocking #preloader")
                self.assertIn("_assets/interactive.css", html, f"{path.name} missing interactive.css")
                self.assertIn("_assets/js/main.js", html, f"{path.name} missing main.js")
                self.assertIn("_assets/js/interactive.js", html, f"{path.name} missing interactive.js")
                self.assertIn('rel="preload"', html, f"{path.name} missing LCP font preload")

    def test_all_images_have_explicit_height(self) -> None:
        missing: list[str] = []
        for path in HTML_FILES:
            html = strip_html_comments(path.read_text(encoding="utf-8"))
            for match in re.finditer(r"<img\b[^>]*>", html, flags=re.I):
                tag = match.group(0)
                if not re.search(r'\bheight\s*=\s*"?\d+', tag, flags=re.I):
                    missing.append(f"{path.relative_to(ROOT).as_posix()}: {tag[:100]}")
        self.assertEqual(missing, [], f"Images missing explicit height attribute: {missing}")


class TestSecurityAndCsp(unittest.TestCase):
    def test_no_inline_event_handlers_or_executable_inline_scripts(self) -> None:
        for path in HTML_FILES:
            with self.subTest(page=path.relative_to(ROOT).as_posix()):
                html = strip_html_comments(path.read_text(encoding="utf-8"))
                handlers = re.findall(r"\son[a-z]+\s*=", html, flags=re.I)
                self.assertEqual(handlers, [], f"{path.name} contains inline event handlers: {handlers}")

                for m in re.finditer(r"<script\b([^>]*)>(.*?)</script>", html, flags=re.I | re.S):
                    attrs, body = m.group(1), m.group(2).strip()
                    if re.search(r'type\s*=\s*"application/ld\+json"', attrs, flags=re.I):
                        # Validate JSON-LD payload syntax too.
                        json.loads(body)
                        continue
                    self.assertEqual(body, "", f"{path.name} contains inline executable <script>")

    def test_obfuscated_anti_spam_email_preserved(self) -> None:
        index_html = (ROOT / "index.html").read_text(encoding="utf-8")
        main_js = (ROOT / "_assets" / "js" / "main.js").read_text(encoding="utf-8")
        self.assertIn("mailto:prathameshnium[at]duck[dot]com", index_html)
        self.assertNotIn("setupEmailLinks", main_js, "Email link must stay obfuscated against scrapers")

    def test_no_duplicate_pages_security_txt(self) -> None:
        self.assertTrue((ROOT / "security.txt").exists(), "Root security.txt must exist")
        self.assertFalse((ROOT / "pages" / "security.txt").exists(), "Duplicate pages/security.txt should stay deleted")


class TestLinksIconsAndCss(unittest.TestCase):
    def test_local_links_resolve_and_avoid_root_absolute_paths(self) -> None:
        broken: list[str] = []
        root_abs: list[str] = []

        for path in HTML_FILES:
            html = strip_html_comments(path.read_text(encoding="utf-8"))
            for m in re.finditer(r'(?:href|src)="([^"]+)"', html):
                url = m.group(1).strip()
                if not url or url.startswith(("http://", "https://", "mailto:", "tel:", "#", "data:", "javascript:")):
                    continue
                if url.startswith("/"):
                    root_abs.append(f"{path.relative_to(ROOT).as_posix()} -> {url}")
                    continue
                clean = url.split("#", 1)[0].split("?", 1)[0]
                if not clean:
                    continue
                target = (path.parent / clean).resolve()
                if not target.exists():
                    broken.append(f"{path.relative_to(ROOT).as_posix()} -> {url}")

        self.assertEqual(root_abs, [], f"Root-absolute links break GitHub Pages subpath hosting: {root_abs}")
        self.assertEqual(broken, [], f"Broken local links: {broken}")

    def test_all_fontawesome_icons_exist_in_subset(self) -> None:
        missing: list[str] = []
        for path in HTML_FILES + JS_FILES:
            text = path.read_text(encoding="utf-8")
            for icon in sorted(set(re.findall(r"\bfa-[a-z0-9-]+\b", text))):
                if f".{icon}::before" not in FA_CSS:
                    missing.append(f"{path.relative_to(ROOT).as_posix()}: {icon}")
        self.assertEqual(missing, [], f"Icons missing from _assets/vendor/fontawesome/icons.css: {missing}")

    def test_fontawesome_uses_font_display_swap(self) -> None:
        self.assertNotIn("font-display:block", FA_CSS)
        self.assertNotIn("font-display: block", FA_CSS)
        self.assertGreaterEqual(FA_CSS.count("font-display:swap"), 3)

    def test_all_html_classes_exist_in_committed_stylesheets(self) -> None:
        missing_by_page: dict[str, list[str]] = {}
        for path in HTML_FILES:
            html = strip_html_comments(path.read_text(encoding="utf-8"))
            classes = {
                cls
                for m in re.finditer(r'class="([^"]+)"', html)
                for cls in m.group(1).split()
            }
            missing = sorted(cls for cls in classes if not class_defined_in_css(cls))
            if missing:
                missing_by_page[path.relative_to(ROOT).as_posix()] = missing
        self.assertEqual(missing_by_page, {}, f"Classes missing from style.css/interactive.css: {missing_by_page}")

    def test_decorative_fontawesome_icons_have_aria_hidden(self) -> None:
        missing: list[str] = []
        for path in HTML_FILES:
            html = strip_html_comments(path.read_text(encoding="utf-8"))
            for m in re.finditer(r"<i\b[^>]*\bfa-[^>]*>", html, flags=re.I):
                if "aria-hidden" not in m.group(0).lower():
                    missing.append(f"{path.relative_to(ROOT).as_posix()}: {m.group(0)}")
        self.assertEqual(missing, [], f"FontAwesome <i> icons missing aria-hidden='true': {missing}")


class TestDataFilesGroundTruthAndWorkflow(unittest.TestCase):
    def test_json_files_are_valid(self) -> None:
        for rel in ["package.json", "site.webmanifest", "_assets/social-search-index.json", "_assets/search-index.json"]:
            with self.subTest(file=rel):
                data = json.loads((ROOT / rel).read_text(encoding="utf-8"))
                self.assertIsNotNone(data)

    def test_search_index_pages_all_exist(self) -> None:
        search_js = (ROOT / "_assets" / "js" / "search.js").read_text(encoding="utf-8")
        match = re.search(r"const\s+PAGES\s*=\s*\[(.*?)\];", search_js, flags=re.S)
        self.assertIsNotNone(match, "PAGES array not found in _assets/js/search.js")
        urls = re.findall(r"'([^']+\.html)'", match.group(1))
        self.assertGreaterEqual(len(urls), 10)
        resolved = set()
        for url in urls:
            target = (ROOT / "pages" / url).resolve()
            resolved.add(target)
            with self.subTest(url=url):
                self.assertTrue(target.exists(), f"search.js references missing page: {url}")

        # Ensure every indexable HTML page (all except 404.html and search.html) is in PAGES.
        expected = {
            p.resolve()
            for p in HTML_FILES
            if p.name not in {"404.html", "search.html"}
        }
        self.assertEqual(expected - resolved, set(), "Pages missing from _assets/js/search.js PAGES array")

    def test_public_cvs_banner_and_llms_files_exist(self) -> None:
        for rel in [
            "_assets/Deshmukh_Prathamesh_CV_2026.pdf",
            "_assets/Deshmukh_Prathamesh_CV_Technical_2026.pdf",
            "_assets/banner.png",
            "llms.txt",
            "llms-full.txt",
        ]:
            path = ROOT / rel
            self.assertTrue(path.exists() and path.stat().st_size > 0, f"Missing or empty required file: {rel}")

    def test_author_ground_truth_guardrails(self) -> None:
        for path in HTML_FILES + [ROOT / "llms.txt", ROOT / "llms-full.txt", ROOT / "README.md"]:
            text = path.read_text(encoding="utf-8")
            self.assertIsNone(
                re.search(r"\bDr\.\s+Prathamesh\b", text, flags=re.I),
                f"{path.relative_to(ROOT).as_posix()} must not call Prathamesh 'Dr.'",
            )
        for rel in ["index.html", "pages/cv.html"]:
            text = (ROOT / rel).read_text(encoding="utf-8")
            self.assertNotIn(">DFT<", text, f"{rel} should not list DFT as a portfolio skill")

    def test_deploy_workflow_requirements(self) -> None:
        wf = (ROOT / ".github" / "workflows" / "deploy.yml").read_text(encoding="utf-8")
        self.assertIn("name: github-pages", wf, "deploy.yml must declare the github-pages environment")
        self.assertIn("llms.txt", wf)
        self.assertIn("llms-full.txt", wf)
        self.assertIn(".well-known/security.txt", wf)
        self.assertIn("include-hidden-files: true", wf, "upload-pages-artifact must include .well-known/security.txt")
        self.assertIn("actions/deploy-pages@v5", wf)
        self.assertIn("tools/inline_css.py _site", wf)
        self.assertLess(
            wf.index("unittest discover -s tests"),
            wf.index("actions/deploy-pages@v5"),
            "Tests must run before the first deploy step",
        )


class TestPerformanceGuards(unittest.TestCase):
    def test_inline_css_step_keeps_pages_and_urls_intact(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp) / "_site"
            shutil.copytree(ROOT / "_assets", site / "_assets")
            shutil.copytree(ROOT / "pages", site / "pages")
            for name in ("index.html", "404.html"):
                shutil.copy(ROOT / name, site / name)
            subprocess.run(
                [sys.executable, str(ROOT / "tools" / "inline_css.py"), str(site)],
                check=True, capture_output=True,
            )
            for source in HTML_FILES:
                rel = source.relative_to(ROOT)
                with self.subTest(page=rel.as_posix()):
                    built = (site / rel).read_text(encoding="utf-8")
                    self.assertNotIn('rel="stylesheet"', built)
                    self.assertEqual(built.count("<style data-inlined-css="), 1)
                    body = source.read_text(encoding="utf-8").split("</head>", 1)[1]
                    self.assertEqual(built.split("</head>", 1)[1], body, "Page body must not change")
                    style = re.search(r"<style data-inlined-css=[^>]*>(.*?)</style>", built, flags=re.S).group(1)
                    urls = [u for u in re.findall(r"url\([\"']?([^\"')]+)", style) if not u.startswith("data:")]
                    self.assertGreaterEqual(len(urls), 13)
                    for url in urls:
                        self.assertTrue(((site / rel).parent / url).resolve().is_file(), f"{rel}: missing {url}")

    def test_page_images_are_self_hosted(self) -> None:
        # Live status badges are the only images that may come from another host.
        badges = ("https://img.shields.io/", "https://zenodo.org/badge/")
        remote: list[str] = []
        for path in HTML_FILES:
            html = strip_html_comments(path.read_text(encoding="utf-8"))
            for src in re.findall(r'<img\b[^>]*?\ssrc="(https?://[^"]+)"', html):
                if not src.startswith(badges) and "/badge.svg" not in src:
                    remote.append(f"{path.name}: {src}")
        self.assertEqual(remote, [], f"Add these to tools/build_images.py instead: {remote}")


if __name__ == "__main__":
    unittest.main()
