# AGENTS.md

Instructions and ground-truth context for AI coding agents working in this repository.

> **Note:** This file is for coding agents editing the repository (it is not deployed to the live site). Public AI-readable summaries of Prathamesh Deshmukh and his research live in [llms.txt](llms.txt) and [llms-full.txt](llms-full.txt).

## 1. Author & Identity Ground Truth

Use only verified facts from this repo (`llms.txt`, `llms-full.txt`, `pages/research.html`, `_assets/Deshmukh_Prathamesh_CV_2026.pdf`). **Never invent, embellish, or extrapolate facts.**

- **Full Name:** Prathamesh Keshao Deshmukh (published as `Deshmukh, P.` or `Deshmukh, P. K.`; handle: `prathameshnium`).
- **Role:** PhD scholar (in progress, joined May 9, 2022) in experimental condensed matter physics at the **UGC-DAE Consortium for Scientific Research (Mumbai Centre)** under **Dr. Sudip Mukherjee**, registered with **Savitribai Phule Pune University**.
- **Strict title rule:** Do **not** call him "Dr." or describe the PhD as completed.
- **Disambiguation:** Other researchers named Prathamesh Deshmukh exist in unrelated fields. Authoritative IDs: ORCID `0009-0008-3278-0837`, OpenAlex `A5107399061`, Scopus `59544780300`, Web of Science `OFN-9289-2025`.
- **Contact:** Public site email is `prathameshnium[at]duck[dot]com`. Keep `mailto:prathameshnium[at]duck[dot]com` literally obfuscated in HTML — do **not** hydrate or auto-convert it to `@` in JS (intentional anti-spam measure). Never commit phone numbers or addresses.
- **Tone & honesty:** Keep copy direct, factual, and free of marketing hype ("no monkey business"). Distinguish core skills from coursework/training (e.g., COMSOL Multiphysics), and do **not** list DFT as a portfolio skill.

## 2. Repository Architecture

This is a static multi-page academic portfolio built with plain HTML, Tailwind CSS v3, and vanilla JavaScript.

| Path | Role |
| :--- | :--- |
| `index.html`, `404.html` | Root landing page and 404 page |
| `pages/*.html` | Content subpages (`research.html`, `computational-works.html`, `hardware-development.html`, `cv.html`, `presentations.html`, `blog.html`, `gallery.html`, `resources.html`, `sitemap.html`, `search.html`, project pages, lab page) |
| `input.css`, `tailwind.config.js` | Tailwind CSS source; CI compiles this into `_assets/style.css` via `npm run build` |
| `_assets/style.css` | Pre-built minified Tailwind output committed for local preview |
| `_assets/interactive.css` | Standalone CSS loaded directly on every page (survives CI Tailwind rebuilds) |
| `_assets/fonts.css`, `_assets/fonts/` | Self-hosted Inter and Junicode `.woff2` fonts |
| `_assets/vendor/fontawesome/` | Trimmed, self-hosted Font Awesome 6 subset (`icons.css` + `.woff` fonts) built by `tools/build_icons.py` |
| `_assets/js/main.js` | Shared header/footer injection, dropdowns, mobile menu, copy-to-clipboard (code, citations, DOIs, `llms.txt`), scroll active-nav |
| `_assets/js/interactive.js` | Scroll progress bar, back-to-top button, viewport-aware scroll reveal, `[data-filter]` search/tag/sort toolbars, and image lightbox |
| `_assets/js/search.js` | Client-side site search (fetches pages + `_assets/social-search-index.json`, cached in memory) |
| `llms.txt`, `llms-full.txt` | Public LLM-friendly Markdown summary and full publication abstracts/citations |
| `latex_cv/` | Modular LaTeX CV sources (`sections/`, `cv_main.tex` without Kusanagi-AI, `cv_technical.tex` with Kusanagi-AI); not deployed to GitHub Pages |
| `tests/test_site.py` | Zero-dependency Python `unittest` suite verifying HTML landmarks, CSP, links, images, icons, CSS classes, JSON, ground truth, and deploy workflow |
| `.github/workflows/deploy.yml` | GitHub Actions workflow: builds Tailwind CSS, runs `tests/test_site.py`, stages public files into `_site/`, deploys to GitHub Pages |
| `DOMAIN.md` | Deployment URL notes (currently served from GitHub Pages project subpath, custom domain disabled) |

## 3. Critical Engineering Constraints

1. **Shared Chrome Lives in `_assets/js/main.js`:**
   - Every HTML page uses empty `<header id="site-header">` and `<footer id="site-footer">` placeholders populated by `main.js`. Edit nav/footer changes in `main.js` only.
2. **Relative Paths Only (Project Subpath Hosting):**
   - The site is deployed under `/Prathamesh_Deshmukh_Academic_Portfolio/`, not at `/`. Always use relative URLs (`_assets/...` from root pages, `../_assets/...` from `pages/`). Never use root-absolute `/...` links.
3. **Self-Hosted Font Awesome Subset:**
   - Only icons listed in `_assets/vendor/fontawesome/icons.css` exist in the `.woff` files.
   - Before adding any `fa-*` class, verify it exists in `_assets/vendor/fontawesome/icons.css`; otherwise re-run `python tools/build_icons.py <fa-dir>`.
4. **Strict Content-Security-Policy (CSP):**
   - Pages enforce `script-src 'self'` (plus `googletagmanager.com` on `index.html`). Never add inline `<script>` execution or inline event handlers (`onclick`, `onerror`, etc.). JSON-LD `<script type="application/ld+json">` is allowed.
5. **CSS Without Local Node/Tailwind:**
   - GitHub Actions runs `npm run build` (`tailwindcss -i ./input.css -o ./_assets/style.css --minify`) on push to `main`.
   - If editing locally without Node installed, put custom component styles in `_assets/interactive.css` (and keep `input.css` in sync) so styles work both locally and after CI rebuilds.
6. **Deploy Staging Whitelist:**
   - `.github/workflows/deploy.yml` explicitly copies files into `_site/`. If you add a new root-level public file, add it to the `Stage site files` step in `deploy.yml`.

## 4. Keep Files Synchronized

- **Adding/updating a publication:** Update `pages/research.html` (card + JSON-LD), `index.html` (publication count and Selected Publications if applicable), `llms.txt`, `llms-full.txt`, `pages/sitemap.html`, and `sitemap.xml` `lastmod`.
- **Adding/removing a page:** Update `pages/sitemap.html`, `sitemap.xml`, `_assets/js/search.js` (`PAGES` array), `_assets/js/main.js` (nav if applicable), and `llms.txt`.
- **Verification before finishing:** Run `python -m unittest discover -s tests -v` to check links, Font Awesome icons, headings, CSP compliance, image heights, CSS parity, JSON validity, and author ground-truth rules.
