"""The report PDF must not drop a character pdflatex cannot set.

Past report logs held "Unicode character - (U+2212) not set up for use with
LaTeX" 34 times, the approximately-equal sign 11 times and sigma 8 times
(2026-10-16): pdflatex runs in nonstopmode, drops the character and carries
on, so the PDF printed "-3.2%" as "3.2%". src/exporters/pdf_exporter.
sanitize_latex now maps them, and any other math symbol, other symbol or
Greek letter to its Unicode name.
"""
import shutil
import subprocess

import pytest

from src.exporters.pdf_exporter import sanitize_latex


def test_the_characters_that_broke_the_pdf_are_mapped():
    assert sanitize_latex("−3.2% ≈ σ") == r"$-$3.2\% $\approx$ $\sigma$"
    assert sanitize_latex("ρ = 0.87") == r"$\rho$ = 0.87"


def test_an_unmapped_symbol_is_written_by_name_and_accented_names_are_kept():
    assert sanitize_latex("✓ done") == "[check mark] done"
    assert sanitize_latex("Müller, Łódź") == "Müller, Łódź"


def test_the_old_replacements_still_apply():
    assert sanitize_latex("a & b_c ≤ d") == r"a \& b\_c $\le$ d"


@pytest.mark.skipif(shutil.which("pdflatex") is None, reason="pdflatex is not installed")
def test_the_sanitized_characters_compile(tmp_path):
    body = sanitize_latex("Spot fell −3.2% (≈ one σ), ρ = 0.87, ✓, × 2, Müller.")
    doc = "\n".join([r"\documentclass{article}", r"\usepackage[utf8]{inputenc}", r"\usepackage{amsmath}",
                     r"\begin{document}", body, r"\end{document}"])
    (tmp_path / "t.tex").write_text(doc, encoding="utf-8")
    run = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "t.tex"],
                         cwd=tmp_path, capture_output=True, text=True, timeout=120)
    log = (tmp_path / "t.log").read_text(errors="replace")
    assert "not set up for use with LaTeX" not in log
    assert run.returncode == 0, log[-2000:]
