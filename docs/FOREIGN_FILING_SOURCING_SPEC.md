# Sourcing filings for companies SEC does not cover

Status: **built**, as `src/dal/foreign_filing_fetcher.py` (2026-09-08 onward;
tests in `tests/test_foreign_filings.py`). Written 2026-09-08 after the
transfer audit; kept below as written. Where the build departed from it, the
module docstring is the record:

- The recommended source failed for Ströer: `ir.stroeer.com` is a JavaScript
  single-page app with no PDF links in its HTML, the Bundesanzeiger's search
  needs session tokens, and Wayback's nearest snapshot to 2019-05-28 is from
  2021-12. The fetcher tries five sources in order -- a local corpus, the ESEF
  register (filings.xbrl.org), a document it resolved before (pinned), a crawl
  of the issuer's own site, web search -- and stops only on an annual report.
- The `IR_ARCHIVES` table below was never built. Entries typed in for the two
  cases instead (Ströer's LEI, each one's domains, a registered PDF for MGI)
  were replaced on 2026-10-07 by lookups -- the LEI from GLEIF, the domains
  from the issuer's own website -- for any European company.
- Every candidate PDF is opened before use (enough text, names the company,
  reads like an annual report).
- Provenance tags: `IR_ARCHIVE_DATED`, `LOCAL_FILING_CORPUS`,
  `ESEF_FILINGS_XBRL_ORG`, `WEB_SEARCH_DISCOVERED_DATED`; no Bundesanzeiger tag,
  since that source was not built.

Its successor for the wider question -- more dated evidence for every step --
is `SOURCING_PLAN.md`.

## The gap

Two of the six calibration cases have no SEC presence at all:

| Ticker | CIK | Filing text today |
|---|---|---|
| `SAX.DE` (Ströer) | none | none |
| `M8G.DE` (Media & Games Invest) | none | none |

`get_cik_for_ticker` returns `None` for both, so `SECTextFetcher` never runs and
every step that reads Item 1 / Item 1A / Item 7 gets nothing. That is a third of
the calibration set, and it is the same third that scores worst on grounding.

This is **not** the same problem as Oatly's, which looked identical and was not.
Oatly has a CIK and files with SEC; it simply had no *annual report* on its
analysis date, and the fix was to follow its IPO prospectus instead (done,
`sec_text_fetcher.py`). Cameco is a 40-F filer and returns 15,106 characters.
"Foreign filer" was never the axis. The axis is whether SEC holds anything at
all, and for these two it does not.

## What the steps actually need

Not "filings" in the abstract. Specifically, the material Item 1 / 1A / 7 supply
for a US filer, because that is what the rubrics now direct the model at:

- **business description and value-chain position** — steps 3 (intermediation),
  6 (industry success factors), 13 (Porter's five forces)
- **market size, share and headroom** — step 2, where Homm cites figures rather
  than any series
- **risk factors** — step 27, whose counter-case is meant to come from the
  company's own list of what could go wrong
- **management discussion, pending events, timing** — steps 16, 19, 24

For a German AG this is the *Geschäftsbericht* (annual report): Lagebericht,
Risikobericht, Prognosebericht. Same material, different container.

## Sources, ranked

### 1. Company IR archive — recommended

Verified for Ströer: <https://ir.stroeer.com/investor-relations/financial-reports>
carries annual reports back to **2010**, and **each PDF is listed with an
explicit publication date** ("published 23-03-2026"). That date is the whole
ballgame — it is what makes point-in-time gating possible without guessing.

- Authoritative (the company's own audited report)
- Dated at the index, so `published <= as_of_date` is enforceable
- Stable enough to cache by URL
- No API, so it needs an index parse per company

### 2. Bundesanzeiger — authoritative fallback

<https://www.bundesanzeiger.de> is the German federal gazette; publication of
annual financial statements there is a legal obligation, so coverage is complete
where an IR site may be selective or reorganised. No public API, and it defends
against scraping. Worth using only when the IR archive fails.

### 3. Wayback Machine — for reconstructing an index as it stood

`http://archive.org/wayback/available?url=...&timestamp=YYYYMMDD` returns the
nearest snapshot to a date. Useful when an IR page has been reorganised and the
document that existed at the analysis date is no longer linked. Point-in-time by
construction, which is rare and valuable.

### 4. Web search — discovery only, never content

Legitimate to *locate* a dated document. Never to quote. See the constraints.

## Non-negotiable constraints

These are not style preferences; violating any one of them would damage the
property this codebase exists to have.

**1. Publication date ≤ as_of_date, enforced in code.**
A live web fetch returns today's web. For a 2019 analysis that is look-ahead
contamination, and this repository has already shipped that exact bug once —
the discovery service fetched the latest FRED observation for every historical
dossier and labelled it "(Point-in-Time)". A document whose publication date
cannot be established is **unusable**, not "probably fine".

**2. Its own provenance tag.**
Add `IR_ARCHIVE_DATED` / `BUNDESANZEIGER_DATED`. Never reuse `SEC_EDGAR_XBRL`.
Every consumer that gates on provenance must treat an unknown tag as
`UNAVAILABLE` rather than as real.

**3. Quote-verifiable and cached.**
`IntegrityValidator` hashes each quoted sentence against a document store, so
the fetched document must be stored, not streamed and discarded. This also buys
reproducibility: case-study scores were made deterministic once already, and a
source that returns different text on each run would undo that.

## Proposed shape

```
src/dal/foreign_filing_fetcher.py

    IR_ARCHIVES = {                      # hand-maintained, small, explicit
        "SAX.DE": "https://ir.stroeer.com/investor-relations/financial-reports",
        "M8G.DE": "...",
    }

    fetch_structured_filing_sections(ticker, as_of_date) -> SECFilingSections | None
        # 1. parse the archive index -> [(title, published_date, pdf_url)]
        # 2. drop everything published after as_of_date
        # 3. take the latest remaining annual report
        # 4. pdftotext it (already a dependency, used for the course PDFs)
        # 5. map Lagebericht -> item_1, Risikobericht -> item_1a,
        #    Prognose/Wirtschaftsbericht -> item_7, labelled for what they are
        # 6. cache by (ticker, document url)
```

Returning the existing `SECFilingSections` shape means `dossier.py` needs one
dispatch line and no step changes at all — the rubrics already ask for this
material and already say "say so plainly if the filing does not support a view",
which is the correct behaviour when this returns `None`.

Label the sections the way the prospectus path does: `[GERMAN ANNUAL REPORT
(Lagebericht), NOT an SEC Item 1]`. Nothing may claim to be an SEC Item it is
not.

## Explicitly out of scope

**ETF fund flows.** Step 3's flow term reads an ETFDB inflow table in Homm's own
work. No wired source carries fund flows, and they cannot be derived — neither
ETF AUM history nor ETF shares-outstanding history is available from anything
here, and a paid feed is a different decision from this one. That term stays a
labelled return proxy.

## Tests this needs

- an index parse that yields (title, date, url) triples for a known page
- a document published *after* `as_of_date` is excluded — the load-bearing test
- no archive / no document on or before the date returns `None`, and the step
  then degrades the way it already does for a filer with no sections
- provenance on the returned sections is the new tag, never an SEC one
- Ströer at 2019-05-28 returns the FY2018 report, not FY2019 or later
