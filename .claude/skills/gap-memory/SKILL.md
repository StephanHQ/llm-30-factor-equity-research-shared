---
name: gap-memory
description: The find-fix-review-record ritual used for every gap in this repo, and the conventions for writing or updating the open_*/project_*/ref_*/rule_* memory files and the MEMORY.md index. Use when a bug or gap has been found or fixed, when a memory entry needs updating from Open to Resolved, or when recording something learned that the code does not already say.
---

# Recording a gap

The memory files in this project follow one shape. Matching it keeps the
index readable and keeps past findings trustworthy.

## The ritual

1. **Measure the defect first.** A named number on a real ticker at a real date
   — "CCJ uranium showed 69.23 where the truth at 2019-12-01 is 25.63". A gap
   described only in the abstract cannot be verified closed later.
2. **Fix it**, honestly degrading rather than substituting (see
   `fabrication-audit`).
3. **Review your own fix adversarially before reporting it.** This step is not
   optional here: nearly every recorded fix that got a review turned up more
   real bugs, and several were introduced *by the fix itself*. Re-read the diff
   hunting for new fallback constants, ungated consumers, and overclaimed test
   coverage.
4. **Run the offline tier** (see `test-suite`). It must have 0 failures.
5. **Write the memory**, then add its index line.

## File conventions

Memory lives in the folder Claude Code names at the start of a session,
`~/.claude/projects/<folder the session was opened in>/memory/`. It differs by
computer and by start folder, so take the path from there. One file, one fact.

The entries recorded up to 2026-11-26 are on the SSD, in
`claude_sessions/repo/memory/` beside the repo. Search them before you record a
gap: it may be known already.

Prefixes in use:

| prefix | for |
|---|---|
| `open_<topic>_gap.md` | a defect, whether still open or since resolved |
| `project_<topic>.md` | direction, state, constraints not derivable from the code |
| `ref_<topic>.md` | a pointer to something external or a completed audit |
| `rule_<topic>.md` | a standing rule the user has approved |

Frontmatter:

```markdown
---
name: open-some-topic-gap
description: one line, used to decide relevance during recall
metadata:
  type: project        # user | feedback | project | reference
---
```

Body carries the measured evidence, then **Why:** and **How to apply:** for
`feedback` and `project` types. Link related memories with `[[their-name]]` —
liberally; a link to a memory that does not exist yet marks work worth doing.

**A resolved gap keeps its filename.** Do not rename `open_*` to `resolved_*` —
inbound `[[open-...]]` links would break. Mark the resolution in the body and in
the index line instead.

## The index line

`MEMORY.md` is loaded into context every session, so it is an index and never a
store. One line per memory:

```
- [Open: sector-ETF returns uncached gap](open_sector_etf_returns_uncached_gap.md) — same cache-poisoning bug class as the LMT fix, confirmed to still contribute real LMT score variance; deliberately deferred
```

Status prefixes in the title: `Open:`, `Resolved:`, `Partially resolved:`,
`Narrowed:`, `CRITICAL:`, `FINDING:`, `Ref:`, `Feedback:`, `Project:`, `RULE:`.
The hook after the em dash carries the date and the one fact that decides
whether to open the file.

## Honesty conventions that make this archive worth keeping

- **Say what was measured, and when.** Convert relative dates to absolute.
- **Say what you did not do.** "fixed for its 1 new caller only, 7 pre-existing
  callers deliberately not re-audited" is what makes a Resolved entry safe to
  trust.
- **Record corrections in place.** When a later finding overturns an earlier
  one, edit the entry — several here carry an explicit `Correction YYYY-MM-DD:`
  paragraph. Do not leave a superseded claim standing.
- **Scope notes earn their own file.** A gap found while fixing something else,
  but out of that fix's scope, becomes a new `open_*` entry rather than a
  footnote that gets lost.
- **Record findings case-agnostically** (Rule 5). Name the case a finding was
  measured on, and state the rule it bears on. A case's conclusion is never
  recorded as a rule or as a target for a later fix.
- **Do not record what the repo already says.** Code structure, git history, and
  anything in `CLAUDE.md` do not belong here. This archive is for what was
  non-obvious, what was measured, and what was decided.

Before writing, check whether an entry already covers it and update that one
instead. Delete entries that turn out to be wrong.
