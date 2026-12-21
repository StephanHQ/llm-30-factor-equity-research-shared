"""scripts/compare_step_reasoning.py sets Homm's own section beside the engine's.
Until 2026-10-19 it took the first line that opened a section, which in 114 of
the 180 (case, section) pairs was the table of contents: "his section" was a
heading and a page number. The case texts are not in the repository (reports/
is ignored), so the layout is reproduced here."""

import importlib.util
import json
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location(
    "compare_step_reasoning", Path(__file__).resolve().parent.parent / "scripts" / "compare_step_reasoning.py")
assert _SPEC is not None and _SPEC.loader is not None
csr = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(csr)

_TEXT = """\
Inhaltsverzeichnis
   3.1. Wie ist das aktuelle Marktumfeld und
        gibt es der Branche Rücken- oder Gegenwind?. ..8          3.8. Wie ist der aktuelle Trend
   3.2. Wie ist die Demografie des relevanten Marktes? . .......9
   4.1. Wie ist die Bewertung des Unternehmens? ...........31
HOMM. CASE STUDY EXAMPLE CORP
   3.1. Wie ist das aktuelle Marktumfeld und gibt es der Branche Rücken- oder Gegenwind?
   Die Branche profitiert vom Aufschwung, die Zinsen sind niedrig.
   Ich vergebe hier eine Punktzahl von 7.
   3.2. Wie ist die Demografie des relevanten Marktes?
   Die Bevölkerung altert.
   Some text in the left column                     3.10. Wie ist die ESG-Lage?
   more left column text                            Die ESG-Lage ist gut.
   4.1. Wie ist die Bewertung des Unternehmens?
   Günstig.
"""


def test_the_section_is_read_from_the_body_not_from_the_contents():
    text = csr.section_text(_TEXT.splitlines(), "EXAMPLE", "3.1")
    assert "profitiert vom Aufschwung" in text
    assert "..8" not in text and "3.2." not in text


def test_his_score_is_redacted_and_his_argument_kept():
    text = csr.section_text(_TEXT.splitlines(), "EXAMPLE", "3.1")
    assert "Punktzahl von [redacted]" in text and "7" not in text


def test_a_heading_beside_the_other_column_is_found_and_the_next_part_ends_it():
    text = csr.section_text(_TEXT.splitlines(), "EXAMPLE", "3.10")
    assert "Die ESG-Lage ist gut." in text and "Günstig." not in text


def test_a_section_the_text_lacks_says_so():
    assert csr.section_text(_TEXT.splitlines(), "EXAMPLE", "3.5").startswith("[section 3.5 not found")


# His figures (2026-11-01): about 390 of his charts and tables are images that
# the text keeps only as captions. pdftotext ends every page with a form feed.
_PAGES = [
    "Inhaltsverzeichnis\n   3.1. Wie ist das aktuelle Marktumfeld? ........8\n"
    "   3.2. Wie ist die Demografie? ........9\n",
    "HOMM. CASE STUDY EXAMPLE CORP\n   3.1. Wie ist das aktuelle Marktumfeld?\n"
    "   Die Branche profitiert vom Aufschwung.\n   Abbildung: Das BIP der USA\n",
    "   Die Zinsen sind niedrig.\n   3.2. Wie ist die Demografie?\n   Die Bevölkerung altert.\n",
    "   Tabelle: Altersstruktur\n   4.1. Wie ist die Bewertung?\n   Günstig.\n",
]
_PAGED = "\f".join(_PAGES) + "\f"
_INDEX = {"pdf": "course-pdf-99.pdf", "dpi": 150, "pages": {
    "1": {"image": "EX_pages/p001.jpg", "images": 1, "captions": []},
    "2": {"image": "EX_pages/p002.jpg", "images": 1, "captions": ["Abbildung: Das BIP der USA"]},
    "4": {"image": "EX_pages/p004.jpg", "images": 0, "captions": ["Tabelle: Altersstruktur"]},
}}


def test_every_line_knows_its_page():
    pages = csr.line_pages("a\nb\n\fc\n\fd")
    assert pages == [1, 1, 1, 2, 2, 3]
    assert len(csr.line_pages(_PAGED)) == len(_PAGED.splitlines())


def test_the_figures_listed_are_the_sections_own():
    block = csr.figures_block(_PAGED, _INDEX, "EX", "3.1")
    assert "pages 2-3 of course-pdf-99.pdf" in block
    assert "EX_pages/p002.jpg" in block and "Abbildung: Das BIP der USA" in block
    assert "p001" not in block and "p004" not in block


def test_a_page_the_next_part_starts_on_belongs_to_the_section_before_it_too():
    block = csr.figures_block(_PAGED, _INDEX, "EX", "3.2")
    assert "pages 3-4" in block and "EX_pages/p004.jpg" in block and "Tabelle: Altersstruktur" in block


def test_a_section_without_figures_says_none():
    index = {**_INDEX, "pages": {"2": _INDEX["pages"]["2"]}}
    assert csr.figures_block(_PAGED, index, "EX", "3.2").strip() == "none on pages 3-4 of course-pdf-99.pdf"
    assert csr.figures_block(_PAGED, index, "EX", "4.1").strip() == "none on page 4 of course-pdf-99.pdf"


def test_the_figures_are_read_from_the_extraction_and_their_absence_says_how_to_make_them(tmp_path, monkeypatch):
    monkeypatch.setattr(csr, "CASE_TEXT", tmp_path)
    assert "run scripts/extract_homm_case_text.py" in csr.homm_figures("EX", "3.1")
    (tmp_path / "EX.txt").write_text(_PAGED)
    (tmp_path / "EX_figures.json").write_text(json.dumps(_INDEX))
    assert str(tmp_path / "EX_pages" / "p002.jpg") in csr.homm_figures("EX", "3.1")
