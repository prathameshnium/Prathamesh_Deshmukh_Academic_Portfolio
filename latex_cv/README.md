# Modular LaTeX CV Sources

This folder stores modular LaTeX sources for building role-specific CV variants from a single source of truth (`sections/`). It is **not** deployed to GitHub Pages (`.github/workflows/deploy.yml` only stages web files and `_assets/`).

> **Privacy reminder:** Because this repository is public, keep only public CV files here (omit phone numbers, street addresses, and private referee contact details).

## Variants

| File | Focus | Includes Kusanagi-AI? | Output |
| :--- | :--- | :---: | :--- |
| `cv_main.tex` | General public academic CV (physics + publications + PICA/ITMS + Lean 4) | No | `_assets/Deshmukh_Prathamesh_CV_2026.pdf` |
| `cv_technical.tex` | Instrumentation, lab automation & scientific software focus | Yes | `_assets/Deshmukh_Prathamesh_CV_Technical_2026.pdf` |

The previous September 2025 PDF is preserved as a backup/reference at `latex_cv/archive/Deshmukh_Prathamesh_CV_2025-09_backup.pdf`.

## Adding a New Variant (e.g., `cv_physics.tex`)

Create a new `.tex` file in `latex_cv/` that `\input{sections/preamble}` and includes whichever shared files from `sections/` you need, ordered and weighted for that target role. Updating `sections/publications.tex` or `sections/education.tex` automatically updates every variant.

## Compiling Locally (MiKTeX / TeX Live)

Run from the `latex_cv/` directory:

```powershell
mkdir build -Force
pdflatex -interaction=nonstopmode -output-directory=build cv_main.tex
pdflatex -interaction=nonstopmode -output-directory=build cv_main.tex
Copy-Item build\cv_main.pdf ..\_assets\Deshmukh_Prathamesh_CV_2026.pdf
```

For the technical CV:

```powershell
pdflatex -interaction=nonstopmode -output-directory=build cv_technical.tex
pdflatex -interaction=nonstopmode -output-directory=build cv_technical.tex
```
