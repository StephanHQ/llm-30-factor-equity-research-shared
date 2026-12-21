"""scripts/extract_homm_case_text.py also renders the pages carrying Homm's
figures (2026-11-01): about 390 of his charts and tables in the six cases are
images that pdftotext keeps only as captions. The PDFs are not in the repository
(freehomes/ is ignored), so the tools' output is reproduced here."""

import importlib.util
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location(
    "extract_homm_case_text", Path(__file__).resolve().parent.parent / "scripts" / "extract_homm_case_text.py")
assert _SPEC is not None and _SPEC.loader is not None
ext = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(ext)

_LISTING = """\
page   num  type   width height color comp bpc  enc interp  object ID x-ppi y-ppi size ratio
--------------------------------------------------------------------------------------------
   1     0 image    2481  1754  rgb     3   8  jpeg   no        12  0   300   300  412K 3.2%
   1     1 smask    2481  1754  gray    1   8  image  no        12  0   300   300 4096B 0.1%
   2     2 image      64    64  rgb     3   8  image  no        20  0    72    72 1024B 8.3%
   3     3 image    2500  1739  rgb     3   8  jpeg   no        31  0   200   200  700K 5.4%
   3     4 image     760   912  rgb     3   8  jpeg   no        32  0   150   150  120K 5.7%
"""


def test_large_images_are_counted_per_page_and_masks_and_icons_are_not():
    assert ext.image_counts(_LISTING) == {1: 1, 3: 2}


def test_a_caption_ends_where_the_other_column_begins():
    line = "   Abbildung: Die Buffet-Ratio des S&P 500 in %          Abbildung: Das Shiller-KGV"
    assert ext.captions(line) == ["Abbildung: Die Buffet-Ratio des S&P 500 in %", "Abbildung: Das Shiller-KGV"]
    assert ext.captions("Tabelle: Das DCF-Modell von Lockheed Martin\nQuelle: Eigene Berechnung") == [
        "Tabelle: Das DCF-Modell von Lockheed Martin"]


def test_a_figure_page_has_a_large_image_or_a_caption_and_pages_count_by_form_feed():
    text = "Titel\f3.1. Text ohne Bild\fText\n   Tabelle: Altersstruktur\f"
    assert ext.figure_pages(text, {1: 1}) == {
        1: {"images": 1, "captions": []},
        3: {"images": 0, "captions": ["Tabelle: Altersstruktur"]},
    }
