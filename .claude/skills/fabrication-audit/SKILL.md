---
name: fabrication-audit
description: Trace a metric from its source to the analysis that consumes it, checking for fabricated values, ungated provenance, units errors, and look-ahead bias. Use when adding or changing a data path, when a step's analysis looks suspiciously confident, when a number cannot be reproduced from a filing, or when auditing whether a degraded value is honestly labelled.
---

# Auditing a metric for fabrication

This project's central invariant: **no fabricated number may reach an analysis.**
When a real value cannot be obtained, the code degrades honestly — it never
substitutes a plausible constant. Roughly a third of all recorded fixes in this
repo are this one bug class, which is why it is worth a systematic trace rather
than a glance.

## The trace

Work **forwards from the source, then forwards from the field to every
consumer**. Auditing only the producer is what has repeatedly let bugs survive:
provenance was computed correctly and then nobody checked it.

### 1. Where does the value come from when everything works?

Find the real fetch. Note the units the source actually publishes — this is a
recurring failure point:

- A FRED series may be a **level in millions of euros** where its US sibling is
  a **percent change**. German real GDP once published `767921.6` into
  `gdp_growth_rate`.
- The Beneish M-score has been read in the wrong units before, in a scored path.
- Percent vs fraction has bitten `dividend_yield` across two subsystems.

If you cannot state the source's units from its documentation or a live sample,
fetch one and look.

Also check how the source is chosen. It must be selected by a rule from the
company's own data (its filing, industry code, jurisdiction, currency), never by
a list written for the cases or a source for one case's industry (Rule 5,
check 5).

### 2. What happens when it fails?

This is where fabrication lives. Look for:

- **Literal constants standing in for measurements** — `assets * 0.5` for
  total liabilities, `price * 1e8` for shares outstanding, a hardcoded `2.60`
  D/E, hardcoded commodity costs, absolute-dollar fallback thresholds.
- **A fabricated value stamped with a real-looking integrity hash.** A SHA-256
  over the engine's own generated string proves nothing about a filing.
- **Zero standing in for absent.** `0.0` debt and `None` debt are different
  facts; both have been collapsed, producing confident nonsense downstream
  (a `roic_pct` of 75.7 computed under an `UNAVAILABLE` tag).
- **Whole-record fallbacks.** A branch that builds an entire market record from
  literal constants for any ticker that lands there.
- **Partial vs whole degrade.** Prefer degrading the one field that failed; a
  whole-object bailout discards real data that was successfully fetched.

### 3. Is the degrade labelled?

Every metric should carry a `*_provenance: str` field beside it, defaulting to
`"UNAVAILABLE"`, with the real-source values spelled out in a comment
(`"SEC_EDGAR_XBRL" | "YFINANCE_FALLBACK" | "COURSE_CASE_STUDY_FIXTURE" |
"UNAVAILABLE"`). See `src/dal/models.py` for the established pattern. Fixture
data must be labelled as fixture, never as live.

### 4. Does every consumer check it? — the step most often skipped

```bash
grep -rn "the_field_name" --include="*.py" src scripts tests | grep -v provenance
```

For each hit, confirm the reader gates on provenance before scoring. A field
whose provenance is computed but never read is **not fixed**. Known live
examples of exactly this: `forward_pe_provenance` (computed everywhere, checked
by no consumer), `qualitative_ip_data_provenance` (patent/clinical-trial counts
read raw in three modules), `forward_eps_growth_3yr` (feeding a real scored
factor with no gate).

Derived properties are consumers too, and are easy to miss — a
`@property eps_growth_3y_pct` that reads a raw field inherits its fabrication.

### 5. Look-ahead

A point-in-time engine's second failure mode. Check that:

- The series is filtered by `as_of_date` **before** any aggregation. A merged
  annual series that is filtered afterwards has already leaked.
- Monthly FRED observations are dated the 1st but hold **that month's average**,
  so `<= as_of_date` leaks up to a month of future data. Only the
  commodity-spot resolver currently guards this.
- Cached values are keyed by date. A cache that returns the latest observation
  for a historical query is a look-ahead bug wearing a cache's clothes — the
  discovery service labels such values "(Point-in-Time)" while returning a 2026
  number for a 2019 query.
- A "forward" estimate at a historical date is almost always unavailable. A
  trailing proxy is acceptable **only if labelled as one**
  (`TRAILING_PROXY_NOT_FORWARD_CONSENSUS`), never as consensus.

## Proving the fix

Tests here hit live providers **by design** — that is what catches this bug
class, and mocks cannot. So:

1. Demonstrate the wrong value on a real ticker at a real date, with the number.
2. Fix it.
3. Show the same call now returning the real value, or an honest `UNAVAILABLE`.
4. Add a test that pins the gate, not just the value.
5. Run the fast suite (see the `test-suite` skill).

Then **review your own fix adversarially** before reporting it done. Every
recorded fix of this class that was reviewed found additional real bugs — two or
three is typical, and several were fabrications introduced *by the fix itself*.
Re-read the diff asking: did I add a new fallback constant? Did I leave a
consumer ungated? Did I claim test coverage I did not write?

Record the outcome with the `gap-memory` skill.
