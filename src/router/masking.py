"""The company's identity, masked in what the model is shown (2026-10-07).

WHY
`analyze_ticker(..., anonymize=True)` is the default, so that the model reasons
from the evidence on the analysis date rather than from what it remembers
about a named company. Until 2026-10-07 the flag reached Step 1, metric
discovery and the overall verdict and none of the thirty steps: every step
prompt of a Lockheed run named the company about fifty times. Where masking
did run it replaced the exact full name only ("Lockheed Martin Corporation"),
which leaves "Lockheed Martin" and "Lockheed" in the filing text, and the
overall verdict masked its header while the step conclusions it reads named
the company.

WHAT IS MASKED
- The company's names: the full name, the name without its legal form
  ("Lockheed Martin"), its first word when that word is distinctive
  ("Lockheed"), the name run together as in a web address
  ("lockheedmartin"), and the initials of a name of three words or more
  ("MGI"). German umlauts are matched in both spellings ("Ströer",
  "Stroeer", "Stroer").
- The ticker, as a whole word in capitals ("LMT") and in its listing and
  provider forms ("LMT:XNYS", "SAX.DE").

A one-word name is masked only where it is capitalised as a name, so a
company called Target does not turn "target price" into a mask. A ticker that
is a common word or abbreviation in capitals ("IT", "ALL"), or a number, is
masked only in its listing forms: masking it as a word would rewrite the
filing.

WHAT CANNOT BE MASKED
Products, programmes, segments, executives and the figures themselves
identify a well-known company as surely as its name does. A Lockheed step
prompt mentions the F-35 twenty times; and the masked Step 1 prompt of
2026-10-06, which carried no name, product or programme -- only figures such
as an aerospace company with a USD 147.1bn backlog -- came back writing
"LMT's 48.5% ROIC". Masking removes the explicit cue and makes recalling the
company's later history less likely. It does not make recognition
impossible, and nothing here claims it does.

Everything the model writes comes back in the masked vocabulary. `restore`
puts the names back for the report, and `restore_quote` finds a quoted
passage's own words in the unmasked text, so a citation still leads to the
filing.
"""
from __future__ import annotations

import re
import unicodedata
from typing import Any, List, Optional, Sequence

MASK_NAME = "Target Enterprise"
MASK_TICKER = "TARGET_EQUITY"

# Legal forms stripped from the end of a company name, repeatedly
# ("Ströer SE & Co. KGaA" -> "Ströer", "Alphatec Holdings, Inc." -> "Alphatec").
_LEGAL_FORM = re.compile(
    r"(?:,?\s+(?:corporation|corp\.?|incorporated|inc\.?|company|co\.?|ltd\.?|limited|plc|p\.l\.c\.|"
    r"llc|l\.p\.|lp|ag|se|sa|s\.a\.|n\.v\.|nv|b\.v\.|ab|\(publ\)|asa|oyj|a/s|s\.p\.a\.|spa|gmbh|kgaa|"
    r"&\s*co\.?|group|holdings?|international))+\s*$", re.IGNORECASE)
_LEADING_THE = re.compile(r"^the\s+", re.IGNORECASE)
# First words too common to stand for one company on their own.
_GENERIC_WORDS = frozenset("""
the general american international national united first global new bank royal great southern northern
western eastern central standard public applied advanced digital energy health capital media world
universal pacific atlantic us usa china canadian british european deutsche french japan swiss
""".split())
# Words left out of a name's initials.
_MINOR_WORDS = frozenset("and of the & für und de la le des du der die das".split())
# Capitalised words and abbreviations a ticker or initials can coincide with;
# such a ticker is masked only in its listing forms ("ALL:XNYS").
_COMMON_CAPS = frozenset("""
A AN AI AM AS AT BE BY CEO CFO CO DO EU EPS ESG ETF FX GDP GO HE HR IN IPO IS IT ME MY NO OF ON OR
PE PS SO TO UK UN UP US WE ALL ARE BIG CAN CAR CAT DAY FOR HAS KEY LOW NEW NOW ONE OUT SEE SEC TWO
USA USD WELL EUR GBP CAD CHF JPY CEO COO CTO NYSE FDA DOD DOE EPA FTC IRS ROE ROI ROIC WACC EBIT CAGR
""".split())
_UMLAUTS = (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("Ä", "Ae"), ("Ö", "Oe"), ("Ü", "Ue"), ("ß", "ss"))


def _spellings(name: str) -> List[str]:
    """The name with umlauts written out, written in, and dropped."""
    out = {name}
    for a, b in _UMLAUTS:
        out |= {n.replace(a, b) for n in out}
    out.add("".join(c for c in unicodedata.normalize("NFKD", name) if not unicodedata.combining(c)))
    return sorted(out)


def _core(name: str) -> str:
    core = _LEADING_THE.sub("", name.strip())
    while True:
        stripped = _LEGAL_FORM.sub("", core).strip(" ,")
        if stripped == core or not stripped:
            return core
        core = stripped


class Mask:
    """The masking of one company: `apply` to what the model is shown,
    `restore` / `restore_quote` / `restore_all` to what it wrote."""

    def __init__(self, company_name: Optional[str], ticker: Optional[str],
                 former_names: Sequence[str] = (), as_of_date: Optional[str] = None):
        """`former_names`: the names the company filed under before its
        present one (SEC's formerNames, GLEIF's previous legal names). A
        historical filing uses the name of its day, and a provider gives
        today's: Media and Games Invest SE has been Verve Group SE since 2024.

        Every symbol the listing has traded under is masked (listings.
        symbol_history), and with `as_of_date` the restored symbol is the one
        it traded under on that date (2026-11-25): a 2018 analysis wrote back
        the symbol the provider files its prices under today."""
        self.company_name = (company_name or "").strip()
        self.ticker = (ticker or "").strip()
        self.core = _core(self.company_name) if self.company_name else ""

        loose: set = set()   # matched in any case: names of two words or more
        exact: set = set()   # matched as written, capitalised or in capitals: one-word names, initials
        for name in [self.company_name, *(n.strip() for n in former_names)]:
            if not name:
                continue
            core = _core(name)
            for n in {name, core}:
                for s in _spellings(n):
                    if len(s.split()) > 1:
                        loose.add(s)
                    else:
                        exact.update({s, s.upper(), s.capitalize()})
            words = core.split()
            first = words[0] if words else ""
            if (len(words) > 1 and len(first) >= 4 and first.replace("-", "").isalpha()
                    and first.lower() not in _GENERIC_WORDS):
                for s in _spellings(first):
                    exact.update({s, s.upper(), s.capitalize()})
            if len(words) > 1 and len(re.sub(r"[^\w]", "", core)) >= 6:
                loose.update(re.sub(r"[^\w]", "", s) for s in _spellings(core))
            initials = "".join(w[0] for w in words if w.lower() not in _MINOR_WORDS and w[:1].isalpha())
            if len(words) >= 3 and len(initials) >= 3 and initials.upper() not in _COMMON_CAPS:
                exact.add(initials.upper())
        # Longest first, so "Lockheed Martin Corporation" is taken whole rather
        # than as "Lockheed" followed by the rest.
        alts = ([(s, True) for s in loose] + [(s, False) for s in exact])
        alts.sort(key=lambda a: len(a[0]), reverse=True)
        # A one-word name in any case where it is a web address ("cameco.com").
        domains = sorted({s.lower() for s in exact if len(s) >= 4 and not s.isupper()}, key=len, reverse=True)
        self._name_alt = "|".join(
            [(f"(?i:{re.escape(s)})" if ci else re.escape(s)) for s, ci in alts]
            + [rf"(?i:{re.escape(s)})(?=\.[a-z]{{2,6}}(?!\w))" for s in domains])

        root = re.split(r"[.:]", self.ticker)[0].upper() if self.ticker else ""
        roots = [root] if root else []
        if self.ticker:
            try:
                from ..dal.listings import symbol_history, symbol_on_date
                roots += [sym for sym, _ in symbol_history(self.ticker) if sym != root]
                if as_of_date:
                    root = symbol_on_date(self.ticker, as_of_date)
            except Exception:  # an unparseable ticker keeps its own root
                pass
        self.root = root
        forms = []
        for r in sorted(set(roots), key=len, reverse=True):
            forms.append(re.escape(r) + r"[.:][A-Z]{1,5}")
            if len(r) >= 2 and r not in _COMMON_CAPS and re.search(r"[A-Z]", r):
                forms.append(re.escape(r))
        self._ticker_alt = "|".join(forms)
        self._name_rx = re.compile(rf"(?<!\w)(?:{self._name_alt})(?!\w)") if self._name_alt else None
        self._ticker_rx = re.compile(rf"(?<!\w)(?:{self._ticker_alt})(?!\w)") if self._ticker_alt else None

    # -- what the model is shown ------------------------------------------
    def apply(self, text: Optional[str]) -> str:
        if not text:
            return text or ""
        out = self._name_rx.sub(MASK_NAME, text) if self._name_rx else text
        return self._ticker_rx.sub(MASK_TICKER, out) if self._ticker_rx else out

    # -- what the model wrote ---------------------------------------------
    @property
    def display_name(self) -> str:
        # No name of the date (src/dal/dated_identity.py): the symbol of the date.
        return self.core or self.company_name or self.root or MASK_NAME

    def restore(self, text: Optional[str]) -> str:
        """The model's words with the company's name and ticker put back."""
        if not text:
            return text or ""
        out = re.sub(re.escape(MASK_NAME), lambda _m: self.display_name, text, flags=re.IGNORECASE)
        return re.sub(rf"(?<!\w){MASK_TICKER}(?!\w)", lambda _m: self.root or MASK_TICKER, out)

    def restore_quote(self, quote: Optional[str], original: str) -> str:
        """A passage the model copied from the masked text, as the unmasked
        text has it, so a reader can find it in the filing. Elided spans
        ("... ") are found one by one. A span that cannot be found comes back
        with the names put back, not as a quotation of something else."""
        if not quote:
            return quote or ""
        spans = re.split(r"(\s*(?:\.\.\.|…)\s*)", quote)
        return "".join(self._restore_span(s, original) if i % 2 == 0 else s for i, s in enumerate(spans))

    def _restore_span(self, span: str, original: str) -> str:
        if MASK_NAME.lower() not in span.lower() and MASK_TICKER not in span:
            return span
        pattern = []
        for i, part in enumerate(re.split(rf"((?i:{re.escape(MASK_NAME)})|{MASK_TICKER})", span)):
            if i % 2:
                alt = self._ticker_alt if part == MASK_TICKER else self._name_alt
                pattern.append(f"(?:{alt})" if alt else re.escape(part))
            elif part:
                pattern.append(r"\s+".join(re.escape(w) for w in re.split(r"\s+", part)))
        m = re.search("".join(pattern), original)
        return re.sub(r"\s+", " ", m.group(0)) if m else self.restore(span)

    def apply_all(self, value: Any) -> Any:
        """Every string in a JSON-like answer, masked -- for an answer read
        back to the model, which may have written the name itself."""
        if isinstance(value, str):
            return self.apply(value)
        if isinstance(value, list):
            return [self.apply_all(v) for v in value]
        if isinstance(value, dict):
            return {k: self.apply_all(v) for k, v in value.items()}
        return value

    def restore_all(self, value: Any) -> Any:
        """Every string in a JSON-like answer, restored."""
        if isinstance(value, str):
            return self.restore(value)
        if isinstance(value, list):
            return [self.restore_all(v) for v in value]
        if isinstance(value, dict):
            return {k: self.restore_all(v) for k, v in value.items()}
        return value
