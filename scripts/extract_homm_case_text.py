#!/usr/bin/env python3
"""Extract Homm's six case-study PDFs to text, for auditing the engine against him.

The case studies are the only record of how Homm REASONED through each step of
each case. The engine is compared with that argument by its content (user
decision 2026-10-15); `tests/data/homm_case_studies.json` names the cases and
their PDFs.

His figures are not text. About 390 of his charts and tables in the six cases
are images, nearly all in Factors 1-15 (Factor 1 about 100, Factor 4 about 50,
Factor 15 about 33 -- Lockheed's whole DCF model is one image), and pdftotext
keeps only their captions. So every page that carries a figure is also rendered,
and `<CASE>_figures.json` indexes them by page: scripts/compare_step_reasoning.py
lists the ones inside the section it compares (added 2026-11-01).

Deterministic (pdftotext -layout, pdftoppm), so the output can be regenerated
rather than committed. Run: python scripts/extract_homm_case_text.py
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PDF_DIR = ROOT / "freehomes"
OUT_DIR = ROOT / "reports" / "homm_case_text"

# Verified 2026-09-02 by reading the "HOMM. CASE STUDY <name>" running header
# out of each extracted file -- the filenames themselves carry no case name.
CASE_PDFS = {
    "LMT": "course-pdf-37.pdf",   # CASE STUDY LOCKHEED MARTIN
    "CCJ": "course-pdf-38.pdf",   # CASE STUDY CAMECO
    "OTLY": "course-pdf-36.pdf",  # CASE STUDY OATLY AB
    "SAX": "course-pdf-39.pdf",   # CASE STUDY STROEER
    "ATEC": "course-pdf-40.pdf",  # CASE STUDY ALPHATEC
    "M8G": "course-pdf-41.pdf",   # CASE STUDY M8G / Media and Games Invest
}

# 150 dpi renders a page about 1750 px wide: Lockheed's DCF table (p.39) reads
# figure by figure at 224 KB. Smaller images are logos and icons.
DPI = 150
MIN_IMAGE_PX = 200
# "Abbildung: ..." / "Tabelle: ...", cut where the two-column layout's gap begins.
_CAPTION = re.compile(r"\b(Abbildung|Tabelle|Grafik)\s*:\s*(.+?)(?=\s{3,}|$)")


def image_counts(listing: str) -> dict:
    """Images of at least MIN_IMAGE_PX square per page, from `pdfimages -list`."""
    counts = {}
    for row in listing.splitlines()[2:]:
        f = row.split()
        if len(f) > 4 and f[2] == "image" and int(f[3]) >= MIN_IMAGE_PX and int(f[4]) >= MIN_IMAGE_PX:
            counts[int(f[0])] = counts.get(int(f[0]), 0) + 1
    return counts


def captions(page_text: str) -> list:
    return [f"{m.group(1)}: {m.group(2).strip()}"
            for line in page_text.splitlines() for m in _CAPTION.finditer(line)]


def figure_pages(text: str, counts: dict) -> dict:
    """The pages carrying a figure: a large image, or a caption without one (a
    vector chart or a typeset table). pdftotext ends every page with a form feed,
    which is also how compare_step_reasoning.py finds a section's pages."""
    pages = {}
    for n, page in enumerate(text.split("\f"), start=1):
        caps = captions(page)
        if counts.get(n) or caps:
            pages[n] = {"images": counts.get(n, 0), "captions": caps}
    return pages


def render_figures(case: str, src: Path, text: str) -> int:
    listing = subprocess.run(["pdfimages", "-list", str(src)],
                             capture_output=True, text=True, check=True).stdout
    pages = figure_pages(text, image_counts(listing))
    out = OUT_DIR / f"{case}_pages"
    out.mkdir(exist_ok=True)
    for old in out.glob("p*.jpg"):
        old.unlink()
    for n in pages:
        subprocess.run(["pdftoppm", "-f", str(n), "-l", str(n), "-singlefile", "-r", str(DPI), "-jpeg",
                        str(src), str(out / f"p{n:03d}")], check=True)
    index = {"pdf": src.name, "dpi": DPI,
             "pages": {str(n): {"image": f"{out.name}/p{n:03d}.jpg", **fig} for n, fig in pages.items()}}
    (OUT_DIR / f"{case}_figures.json").write_text(json.dumps(index, ensure_ascii=False, indent=1))
    return len(pages)


def main() -> int:
    for tool in ("pdftotext", "pdfimages", "pdftoppm"):
        if not shutil.which(tool):
            print(f"{tool} not found (brew install poppler)", file=sys.stderr)
            return 1
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for case, pdf in CASE_PDFS.items():
        src = PDF_DIR / pdf
        if not src.exists():
            print(f"  MISSING {case}: {src}", file=sys.stderr)
            continue
        dst = OUT_DIR / f"{case}.txt"
        subprocess.run(["pdftotext", "-layout", str(src), str(dst)], check=True)
        text = dst.read_text(errors="replace")
        figures = render_figures(case, src, text)
        print(f"  {case:<5} {pdf:<18} {len(text):>8,} chars  {text.count(chr(10)):>6,} lines  "
              f"{figures:>3} figure pages")
    print(f"\nwrote {OUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
