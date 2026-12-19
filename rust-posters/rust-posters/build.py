#!/usr/bin/env python3
"""
Build the Rust poster series (72 x 48 in) as SVG, PDF and PNG.

    python3 build.py                     # all sheets, all formats, PNG at 150 dpi
    python3 build.py --only 1,4,9        # selected sheets
    python3 build.py --formats svg,pdf   # skip PNG
    python3 build.py --dpi 300           # print-resolution PNG (21600 x 14400 px)

Requirements: Python 3.9+, `pip install -r requirements.txt`, and
`rsvg-convert` from librsvg (apt install librsvg2-bin / brew install librsvg).
The bundled fonts in ./fonts are registered automatically for the conversion
step via a private fontconfig file; install them system-wide as well if you
want to open/edit the SVGs in Inkscape, Illustrator or a browser.
"""
from __future__ import annotations

import argparse
import importlib
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from engine.layout import render_poster  # noqa: E402
from content import SERIES_MODULES, META  # noqa: E402


def fontconfig_file(build_dir: Path) -> Path:
    fonts = (ROOT / "fonts").resolve()
    conf = build_dir / "fonts.conf"
    conf.write_text(f"""<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
  <include ignore_missing="yes">/etc/fonts/fonts.conf</include>
  <include ignore_missing="yes">/opt/homebrew/etc/fonts/fonts.conf</include>
  <include ignore_missing="yes">/usr/local/etc/fonts/fonts.conf</include>
  <dir>{fonts}</dir>
  <cachedir>{(build_dir / '.fontcache').resolve()}</cachedir>
</fontconfig>
""")
    return conf


def convert(svg: Path, out: Path, fmt: str, dpi: int, env):
    if fmt == "pdf":
        cmd = ["rsvg-convert", "-f", "pdf", "-o", str(out), str(svg)]
    else:
        cmd = ["rsvg-convert", "-f", "png", "--dpi-x", str(dpi), "--dpi-y", str(dpi),
               "-b", "#f7f3ee", "-o", str(out), str(svg)]
    subprocess.run(cmd, check=True, env=env)


def tag_pdf(path: Path, title: str, meta):
    """Record the CC0 dedication in the PDF document info."""
    from pypdf import PdfReader, PdfWriter
    r = PdfReader(str(path))
    w = PdfWriter(clone_from=r)
    w.add_metadata({
        "/Title": title,
        "/Subject": meta["series"],
        "/Keywords": "Rust; standard library; poster; CC0; public domain",
        "/Rights": meta["license"]["text"],
        "/License": meta["license"]["url"],
    })
    w.write(str(path))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", help="comma-separated sheet numbers, e.g. 1,2,15")
    ap.add_argument("--formats", default="svg,pdf,png")
    ap.add_argument("--dpi", type=int, default=150)
    ap.add_argument("--out", default=str(ROOT / "out"))
    ap.add_argument("--no-combined", action="store_true", help="skip the combined all-sheets PDF")
    a = ap.parse_args()

    formats = {f.strip() for f in a.formats.split(",")}
    out = Path(a.out)
    for f in ("svg", "pdf", "png"):
        (out / f).mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env["FONTCONFIG_FILE"] = str(fontconfig_file(out))

    if ({"pdf", "png"} & formats) and not shutil.which("rsvg-convert"):
        sys.exit("rsvg-convert not found: install librsvg (apt install librsvg2-bin / brew install librsvg)")

    posters = []
    for m in SERIES_MODULES:
        try:
            posters.append(importlib.import_module(f"content.{m}").POSTER)
        except ModuleNotFoundError as e:
            if e.name != f"content.{m}":
                raise
            print(f"(skipping missing content module {m})")
    series = [(p.number, p.short, p.group) for p in posters]
    only = {int(x) for x in a.only.split(",")} if a.only else None

    for p in posters:
        if only and p.number not in only:
            continue
        t0 = time.time()
        stem = f"rust-poster-{p.number:02d}-{p.slug}"
        svg_text, S = render_poster(p, series, META)
        svg = out / "svg" / f"{stem}.svg"
        svg.write_text(svg_text, encoding="utf-8")
        if "pdf" in formats:
            convert(svg, out / "pdf" / f"{stem}.pdf", "pdf", a.dpi, env)
            tag_pdf(out / "pdf" / f"{stem}.pdf", f"Sheet {p.number:02d}: {p.title}", META)
        if "png" in formats:
            convert(svg, out / "png" / f"{stem}.png", "png", a.dpi, env)
        print(f"sheet {p.number:02d} {p.title!r}: scale {S:.3f}, {time.time() - t0:.1f}s")

    if "pdf" in formats and not a.no_combined and not only:
        from pypdf import PdfWriter
        w = PdfWriter()
        for pdf in sorted((out / "pdf").glob("rust-poster-*.pdf")):
            w.append(str(pdf))
        w.write(str(out / "rust-posters-all-sheets.pdf"))
        tag_pdf(out / "rust-posters-all-sheets.pdf", META["series"] + " (all sheets)", META)
        print("combined PDF written")


if __name__ == "__main__":
    main()
