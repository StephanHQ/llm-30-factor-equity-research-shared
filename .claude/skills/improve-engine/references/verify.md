# Verifying an idea before it is proposed

Four checks, cheapest first. Each ends in a status for the plan table. None of
them needs the user's go; none of them runs the model.

## 1. Homm's text

Where to look (course-source has the full map):

| Kind | PDF | Use |
|---|---|---|
| His method, step by step | course-pdf-34.pdf (4.1.N = Factors 1-10, 4.2.N = Factors 11-20, 4.3.N = Points 21-30) | the rule a step must apply |
| His theory | the basics course 1-19 (11 Fundamentanalyse: DCF, ratios, guidance; 13 Makro/Mikro; 16 Boersenzyklen) and the method course 27-33 (28 economy, 29 industry, 30 company, 32 investment categories) | the reasoning and definitions behind a rule |
| The six case studies | 36 OTLY, 37 LMT, 38 CCJ, 39 SAX, 40 ATEC, 41 M8G (sections 3.x / 4.x / 5.x) | **test set** -- what to compare against, never a source of rules |
| Not the course | 43-49 (health books) | never cite |

The step file's `[homm-links]` docstring block already names, per step, the
method page, the theory sections most relevant to it, and the page of each case
where he works the step -- open it before searching.

- The runtime text of a step is `src/router/data/homm_method_spec.json`
  (`analyst_questions_de`, `context_de`). Read the step's questions first: they
  say what the step must answer, and therefore which inputs and sources matter.
- Search the PDFs in reading order: `pdftotext -f N -l M file.pdf -`. The
  `reports/homm_case_text/*.txt` extractions are two-column interleaved.
- A table or chart in a PDF is an image: render it
  (`pdftoppm -f N -l N -r 300 -png file.pdf out`) and crop it before reading
  numbers off it. The six cases' figure pages are already rendered at 150 dpi
  (`reports/homm_case_text/<CASE>_pages/`, indexed in `<CASE>_figures.json`).
- Quote the German and give a translation; cite file and page.

Status: **cited** (quote + page) / **case only** (drop, or engineering judgment
with a reason that holds for every company) / **none** (engineering judgment).

## 2. The code

- Where things live: data readers in `src/dal/`, steps in
  `src/workflows/{macro,micro,verification}/step_NN_*.py` with shared helpers in
  `_step_kit.py`, valuation models in `src/analytics/`, prompts and dossier in
  `src/router/` and `src/dal/dossier.py`, the pipeline in `src/pipeline.py`.
- Confirm the gap at file:line -- not from memory, and not from a docstring
  (docstrings have been stale: the pipeline said no segment table existed after
  `src/dal/sec_segments.py` had been built).
- Look for something built but not wired, and for an existing switch.
- If the idea feeds a number to a step: where is it gated on provenance, and
  what does the step see when it is UNAVAILABLE? (fabrication-audit)

Status: **gap at file:line** / **already there** (then the idea is wiring, or
nothing).

## 3. A source

A source earns its place by answering one of Homm's questions **for any
company**. Probe it with a throwaway script in the scratchpad before writing a
reader:

1. **Free and machine-readable.** A paid source (Bloomberg, Gurufocus,
   Statista, analyst consensus) is out; name it in the coverage section instead.
2. **Dated.** Every value must be knowable on the analysis date: a vintage
   (FRED via ALFRED), a filing date (SEC), a publication date (an annual
   release -- SIPRI's 2016-20 arms-transfer data came out 2021-03-15, after
   Lockheed's date). Where only today's revised file exists, the reader must say
   so (as `fred_series_basis` does).
3. **The date filter works.** Ask for two dates back to back and a second
   apart, and compare. EDGAR's `browse-edgar` answered a repeated query for one
   series from the previous date's list, 7 of 12 times back to back, 12 of 12
   right a second apart (2026-10-15); the fix was to read the whole list and
   apply the date in code.
4. **Coverage.** Fetch it for the six case dates and for two or three non-case
   companies in other industries. A source that only covers the cases'
   industries repeats the bias the project removed with its hand-made tables.
   A source for one jurisdiction comes with the equivalents for the case set's
   other jurisdictions (US Form 4, Canada's SEDI, the EU registers under MAR
   Art. 19), or it waits until they can come together.
5. **Selected by a rule.** Industry code (SIC/NAICS), the filing's content, the
   company's own disclosures -- never a list written for the cases.
6. **Failure is honest.** A failed, empty or misdirected read is UNAVAILABLE with
   its reason and is never written to a cache as if it were an answer.
7. **Rate and contact.** SEC requests go through `sec_headers()` and the shared
   rate limiter; keys live in `.env` only.

Status: **ok** (with the probe's numbers) / **failed** (why) / **n.a.**

## 4. A model (DCF, segment valuation, CFROI, a ratio)

- Reproduce the numbers by hand from the inputs before judging anything. For
  the engine: `report_data.json` in a run bundle holds the DCF's inputs and
  outputs. For Homm: render his tables and recompute them in Python.
- Classify what you find, and say which: a **calculation error** (his equity-DCF
  terminal value of $114,205,111 reproduces only at the 6% WACC, not his stated
  10% cost of equity); a **skipped step** (enterprise value divided by shares,
  no net debt); an **input that matches no filing** (his -$3.9bn working-capital
  change); a **judgment call** (target multiples, growth paths); a **label
  slip**. Only the first is an "error" without qualification.
- Check the model against his theory, not his case: course-pdf-11 pp.7-10 (DCF:
  explicit forecast 3-5 years, terminal growth at inflation capped by GDP or
  market growth, subtract the market value of debt, leases in the notes) and
  the step's section in course-pdf-34 (Factor 15: segment valuation when one
  division is a large share of value or especially promising, on past M&A deals
  or cash-flow analysis).

## 5. Case-agnostic audit (Rule 5)

`.agents/rules/01-architectural-principles.md`, Rule 5, states nine checks. Run
them on every idea before it goes into a plan, and on the diff before a commit.
Status: **yes** (the reason) / **only if ...** (the condition it must be built
under) / **no** (withdrawn, said so in the plan).

| Check | Ask | Worked example (2026-10-18 audit) |
|---|---|---|
| 1 Source of the rule | Is it in his method or theory, at a page I can quote? | Currency for Factor 6: method-cited ("Währung" among the factors to check, course-pdf-34 S4.1.6 p.13). "Commodities as a haven": case only. His "sicherer Hafen" (course-pdf-27) refers to government bonds. |
| 2 Full scope | Am I building the whole rule, or the slice one case needs? | Sector rotation: his whole phase table (course-pdf-29 S5), not the late-phase line one case needs |
| 3 Wording | Does any model-facing text carry a case's phrase, company, figure, date or conclusion? | "Short the qualitatively worse company" is a case's phrase; the theory's is the pair short's two functions (course-pdf-31 p.9) |
| 4 Numbers | Is a threshold, window or band read off a case's answer? | A holding window of "about a year": no. Give the step the thesis's dated catalysts. |
| 5 Selection and parity | Is it chosen from the company's own data by a rule? Does a one-case source come with its equivalents? | A reactor database for the uranium case: withdrawn. SEDI alone: only with the German and Swedish registers. |
| 6 Motive | Would I build this if no case had deviated? | Making a normalization fire whose docstring reasons from one company: withdrawn |
| 7 Design anchor | Does a comment or docstring justify the rule by a case? | Record where a change was measured, never why by a case |
| 8 Measurement | Will it be measured on every case it applies to, plus companies outside the set? | Before any default changes |
| 9 Plan | Does the plan row say "Case-agnostic?" and why? | Withdrawn items are listed as withdrawn |

