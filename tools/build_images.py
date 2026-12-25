"""Build the display-size images in _assets/img/ from their full-size originals.

Pages show these small WebP files; the lightbox links still open the full-size
originals on GitHub. Sizes are about twice the displayed size, so they stay
sharp on high-density screens. SVG icons are copied unchanged.

To add an image, add a line to SOURCES (the number is the width in pixels, or
None to copy the file as it is), credit the source in _assets/img/CREDITS.txt and in
a comment next to the <img>, then run:

    pip install pillow
    python tools/build_images.py            # only files that do not exist yet
    python tools/build_images.py --all      # rebuild everything
"""

from __future__ import annotations

import io
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

OUT = Path(__file__).resolve().parent.parent / "_assets" / "img"
RAW = "https://raw.githubusercontent.com/"
STATIC = RAW + "prathameshnium/static-files/main/"
PICA = RAW + "prathameshnium/PICA-Python-Instrument-Control-and-Automation/main/pica/assets/"
DEVICON = RAW + "devicons/devicon/master/icons/"

SOURCES: dict[str, tuple[str, int | None]] = {
    "pica-logo.webp": (STATIC + "projects/pica/logo/pica-logo-nbg.png", 256),
    "kusanagi-logo.webp": (STATIC + "projects/kusanagi-ai/logo/Kusanagi-AI.png", 256),
    "ugc-dae-csr-logo.png": (PICA + "LOGO/UGC_DAE_CSR_NBG.png", None),
    "ollama.webp": (STATIC + "icons/ollama.png", 128),
    "one-tail.webp": (STATIC + "projects/kusanagi-ai/One_Tail_Screenshot.jpg", 1200),
    "orochimaru.webp": (STATIC + "projects/kusanagi-ai/Orochimaru_Screenshot.jpg", 1200),
    "gallery-one-tail.webp": (STATIC + "projects/kusanagi-ai/One_Tail_Screenshot.jpg", 800),
    "gallery-pica-launcher.webp": (STATIC + "projects/pica/PICA_Laucher_V4.png", 800),
    "gallery-profile-avatar.webp": (STATIC + "profile/Profile_avatar_1.png", 460),
    "icon-python.svg": (DEVICON + "python/python-original.svg", None),
    "icon-numpy.svg": (DEVICON + "numpy/numpy-original.svg", None),
    "icon-pandas.svg": (DEVICON + "pandas/pandas-original.svg", None),
    "icon-jupyter.svg": (DEVICON + "jupyter/jupyter-original-wordmark.svg", None),
    "icon-latex.svg": (DEVICON + "latex/latex-original.svg", None),
    "icon-matplotlib.svg": (DEVICON + "matplotlib/matplotlib-original.svg", None),
    "icon-scipy.svg": ("https://upload.wikimedia.org/wikipedia/commons/b/b2/SCIPY_2.svg", None),
    "icon-git.svg": ("https://www.vectorlogo.zone/logos/git-scm/git-scm-icon.svg", None),
}
# PICA screenshots, shown at 256 x 160 with object-fit: cover.
for _name in (
    "00_PICA_Launcher", "01_GPIB_Scanner", "02_Plotter_Utility", "K6517B_IV", "K6221_RT_Control",
    "Keysight_CV", "K2400_2182_IV", "K2400_2182_RT_Control", "K2400_2182_RT_Sensing",
    "K2400_IV_Sweep", "K2400_RT_Control", "K2400_RT_Sensing", "K6221_IV_Sweep", "K6221_RT_Sensing",
    "K6517B_RT_Control", "K6517B_RT_Sensing", "Lakeshore_Temp_Control", "Lakeshore_Temp_Monitor",
    "Pyroelectric_Current",
):
    SOURCES[f"pica-{_name}.webp"] = (f"{PICA}Images/screenshots/{_name}.png", 576)


def build(item: tuple[str, tuple[str, int | None]]) -> str:
    name, (url, width) = item
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        data = response.read()
    if width is None:
        head = data[:300].lstrip()
        if not (b"<svg" in head if name.endswith(".svg") else head.startswith(b"\x89PNG")):
            raise ValueError(f"{url} did not return the expected image type")
        (OUT / name).write_bytes(data)
    else:
        image = Image.open(io.BytesIO(data))
        transparent = "A" in image.getbands() or "transparency" in image.info
        image = image.convert("RGBA" if transparent else "RGB")
        if image.width > width:
            image = image.resize((width, round(image.height * width / image.width)), Image.LANCZOS)
        image.save(OUT / name, "WEBP", quality=82, method=6)
    return f"{name}: {len(data)} -> {(OUT / name).stat().st_size} bytes"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rebuild = "--all" in sys.argv[1:]
    todo = [item for item in SOURCES.items() if rebuild or not (OUT / item[0]).exists()]
    with ThreadPoolExecutor(6) as pool:
        for line in pool.map(build, todo):
            print(line)
    print(f"{len(todo)} built, {sum(p.stat().st_size for p in OUT.iterdir()) / 1024:.0f} KB total in {OUT.name}/")


if __name__ == "__main__":
    main()
