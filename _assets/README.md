# Assets for Prathamesh Deshmukh's Academic Portfolio

Static assets served by the **Academic Portfolio Website** ([live site](https://prathameshnium.github.io/Prathamesh_Deshmukh_Academic_Portfolio/)). Note that `_assets/README.md` is excluded during CI staging and is not published to GitHub Pages.

- **Repository:** [prathameshnium/Prathamesh_Deshmukh_Academic_Portfolio](https://github.com/prathameshnium/Prathamesh_Deshmukh_Academic_Portfolio)

<p align="left">
  <a href="https://prathameshnium.github.io/Prathamesh_Deshmukh_Academic_Portfolio/" target="_blank">
    <img src="https://img.shields.io/website?label=Live_Site&style=flat-square&up_message=online&down_message=offline&url=https%3A%2F%2Fprathameshnium.github.io%2FPrathamesh_Deshmukh_Academic_Portfolio%2F" alt="Website Status"/>
  </a>
  <a href="https://github.com/prathameshnium/Prathamesh_Deshmukh_Academic_Portfolio/actions/workflows/deploy.yml" target="_blank">
    <img src="https://img.shields.io/github/actions/workflow/status/prathameshnium/Prathamesh_Deshmukh_Academic_Portfolio/deploy.yml?branch=main&style=flat-square&logo=githubactions&logoColor=white&label=Deploy" alt="Build and Deploy Status"/>
  </a>
</p>

## Directory Layout

- `style.css` — Minified Tailwind CSS v3 output built from `input.css` via `npm run build`.
- `interactive.css` — Standalone custom UI & interactive styles loaded on every page (preserved across CI Tailwind rebuilds).
- `fonts.css` & `fonts/` — Self-hosted Inter and Junicode `.woff2` font files, with small `*-core` subsets built by `tools/build_fonts.py`.
- `img/` — Display-size images built from the full-size originals by `tools/build_images.py`.
- `js/` — Vanilla JavaScript modules:
  - `main.js` — Shared header/footer injection, dropdowns, mobile menu, copy-to-clipboard (`llms.txt`, citations, DOIs, code), active navigation.
  - `interactive.js` — Scroll progress bar, back-to-top button, viewport-aware scroll reveal, `[data-filter]` search/tag/sort toolbars, lightbox, hover link prefetching.
  - `search.js` — Client-side site search across HTML pages and `social-search-index.json`.
  - `analytics.js` — Idle-deferred Google Analytics loader (`index.html` only).
- `vendor/fontawesome/` — Trimmed, self-hosted Font Awesome 6 subset (`icons.css` + `.woff` fonts) built by `tools/build_icons.py`.
- `Deshmukh_Prathamesh_CV_2026.pdf` & `Deshmukh_Prathamesh_CV_Technical_2026.pdf` — Compiled Academic and Technical CVs (LaTeX sources in `latex_cv/`).
- `banner.png` & `Prathamesh_Photo~3.jpeg` — Open Graph banner (`1200×630`) and profile portrait.
- `social-search-index.json` — External academic/social profile index consumed by `js/search.js`.

## License

See the repository [`LICENSE`](../LICENSE) file.
