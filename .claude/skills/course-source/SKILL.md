---
name: course-source
description: Find and quote the passage in freehomes/*.pdf that a scoring rule has to trace back to - which PDF is which chapter, how to search 45 German PDFs, and what a citation must carry. Use when changing a scoring rule, checking whether the engine implements what Homm actually taught, quoting his text, or deciding whether a threshold is course-cited or engineering judgment.
---

# Citing the course

A fix that cannot be traced to Homm's own text is a shortcut
(`.agents/rules/01-architectural-principles.md`, Rule 1). This is how to find
the text, and it is usually not by opening a PDF.

## Look in the step file first

`scripts/link_homm_case_pages.py` has already written, into the docstring of
every `src/workflows/*/step_*.py`, a `[homm-links: …]` block naming:

- **his method for this step** — the exact page of `course-pdf-34.pdf` the
  step's questions and bands were quoted from;
- **his theory for this step** — two or three chapter sections, *most relevant
  first*. This mapping is **this repo's reading, not Homm's** — he teaches by
  subject, not by step. Argue with it in that script's `THEORY_FOR_STEP`;
- **his six worked examples** — the page in each case-study PDF where he works
  the step.

All 180 (case, step) pages are verified at generation: the heading found on the
chosen page must share half its words with the step's `title_de`, and the script
refuses to write anything if one pair fails. Re-run it after editing a title.

So: open the step file before grepping anything.

## Which PDF is what

Verified 2026-09-15 by reading the running header out of all 45 files. Four
unrelated series share one directory, and the numbering restarts in each:

| files | series | what it is |
|---|---|---|
| 1–19 | `NN HOMM. …` | the **basics** course — Aktien, Anleihen, Fundamentanalyse (11), Technische Analyse (12), Makro/Mikro (13), Leerverkauf (14), Börsenzyklen (16), Börsenpsychologie (17), Risk & Money Management (18) |
| 20–22 | `1..3` | short-selling mini-series: instruments, identifying candidates (21), risks (22) |
| 26–34 | `01..09 HOMM.` | **Total Return Investing — the method course.** 27 Grundlagen, 28 Volkswirtschaftliche Analyse, 29 Branchenanalyse, 30 Unternehmensanalyse, 31 Leerverkauf, 32 Investmentkategorien, 33 Portfoliomanagement |
| **34** | `09` | **FLORIAN HOMM-SCORING-MODELL** — the 30-factor method itself, 31 pages. 162 of the repo's citations point here |
| 35–41 | `10..16` | 35 is the case-study introduction; **36 OTLY, 37 LMT, 38 CCJ, 39 SAX, 40 ATEC, 41 M8G** |
| 43–49 | — | health/pandemic books. **Nothing to do with the method** — do not cite them |

Section numbering in `course-pdf-34.pdf`: **4.1.N → Factors 1–10, 4.2.N →
Factors 11–20, 4.3.N → Points 21–30**. In the case studies it is 3.x macro,
4.x micro, 5.x verification — the same step lands on a different *page* in each
case (Point 30 is p.54 in Lockheed, p.44 in Oatly), which is why the links are
generated rather than remembered.

Absent or unreadable: **23 is corrupt** (10 pages, no extractable text: the
short-selling series' chapter 4, past short cases), and **24, 25, 42, 48** do
not exist. A gap in the numbering is not a missing file. **32 has lost its pages
34-37**: the end of 4.3 Betting on Zero, all of **4.4 Valuation and 4.5
Short-Kategorien im Überblick** (the short counterpart of the long table on
p.30), and the chart on p.33. The four short categories, each with when to short
and when to cover, are readable in **21 pp.3-5** ("Die vier Kategorien der
Leerverkäufe"). Both files are broken at the source: the course platform
(app.free-homes.de) serves them byte-identical, and its own viewer fails on 23
(checked 2026-11-01). Of the platform's PDFs not here, one was saved, a reading
list, now `freehomes/top100-sources-2026-07-27.pdf`; the others (emigration and
biotech studies, a country report, his books) are not the method.

`freehomes/` and `reports/` are **gitignored**. The PDFs are on this machine
only — a fresh clone cannot follow any of these citations.

## Reading them

```bash
python scripts/extract_homm_case_text.py        # the six case PDFs -> reports/homm_case_text/ (text + figure pages)
pdftotext -layout freehomes/course-pdf-34.pdf reports/homm_case_text/METHOD.txt
grep -n -i "Wertschöpfer" reports/homm_case_text/*.txt
```

`reports/homm_case_text/` already holds `METHOD.txt` and `CHAPTER-27..33.txt`
next to the six case files — extract once, then grep text, rather than reopening
PDFs. `pdftotext` needs poppler (`brew install poppler`); `pdfgrep` is not
installed here.

**Two things about this extraction will cost you a search.** The PDFs are
two-column, so `-layout` interleaves the columns onto shared lines: document
order is not reading order, and a later section's heading can appear on an
earlier *line* than an earlier one's. And the typesetting breaks words mid-token
— real examples from these extractions: `Bran chen`, `Er folg`,
`FLORIAN HOMM-SCORING-MODELL` spliced into the middle of a sentence. **Search
short stems** (`Wertschöpf`, `neutrale Punktzahl`), never whole compound words,
and read the surrounding page rather than the matched line.

## What a citation has to carry

The file, the section or page, and **Homm's own words, translated into
English**. The code is English throughout (user decision 2026-10-09), and a
PDF is named by its bare file name -- `course-pdf-34.pdf`, never a path. The
German original of the method stays in `src/router/data/homm_method_spec.json`,
which is what the model reads. The step docstrings are the house format:

```
HOMM'S QUESTION (course-pdf-34.pdf, section 4.1.6)
  What are the real core success factors of the industry, the sector or the
  local economy?
```

Translate the sentence, not its gist: keep his hedges, his order and his
emphasis, so a reader holding the PDF open at that page can match it clause
for clause. A paraphrase with a page number is not a citation — a wrong one has
survived review before precisely because nobody could check it without the
quote. Give the page whenever you quote: the German search terms are no longer
in the code to find the passage by.

**When the course gives no number, say so in the code.** The established
convention is to label the constant an `ENGINEERING JUDGMENT CALL, not itself
course-cited`. Homm states bands and directions far more often than thresholds;
inventing one silently and inventing one loudly are very different acts.

## Three traps

- **Rule-shopping** (Rule 5, 2026-10-18). Searching his theory for the passage
  that yields a case's answer finds real rules, and a slice of them. Take the
  rule at its full scope (his whole phase table, not the one line), in the
  theory's own words. Check that the case's phrasing is not doing the work: the
  pair-trade passage (course-pdf-31 p.9) gives the short "zwei Funktionen". It
  does not say "a qualitatively worse company", which is the case's phrase. And
  his "sicherer Hafen" (course-pdf-27) means government bonds, so "commodities
  as a haven" is a case judgment, not a rule.
- **The case studies are the held-out test set.** Reading them to recover a
  *rule* is correct and is how several factor corrections were found. Putting a
  case's score or conclusion, or its company as a calibration anchor, into
  anything the model reads is the one forbidden move — see `step-rubric`.
- **`homm_6_case_studies_scoring-v3.xlsx` is not the course.** It holds scores
  only, and disagrees with the PDFs on 29 of 120 of them. The engine grades
  nothing (2026-10-15); read his analysis in the PDFs.
