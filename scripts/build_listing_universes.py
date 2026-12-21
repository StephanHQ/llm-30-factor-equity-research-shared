"""Rewrite the screening universes as explicit SYMBOL:MIC listings.

User decision 2026-09-27: the pipeline is told where a security trades and
never guesses it. The universes in src/screening/universes.py used to be
Yahoo-style symbols, whose exchange the code inferred (an unsuffixed ticker
"was" a US listing). This script states the exchange for every entry once,
from sources, and writes the result back as literal lists:

- A Yahoo suffix names exactly one venue, so a suffixed symbol maps through the
  exchange table in src/dal/listings.py (".DE" -> XETR, ".TO" -> XTSE, ...).
- An unsuffixed (US) symbol takes its primary listing exchange from Nasdaq
  Trader's public symbol directories -- nasdaqlisted.txt (Nasdaq) and
  otherlisted.txt (NYSE, NYSE American, NYSE Arca, Cboe BZX, IEX) -- which
  list every security on a US exchange with its listing venue. Share classes
  are written there with a dot (BF.B) and by SEC and Yahoo with a hyphen
  (BF-B); the hyphen form is kept.
- A symbol the directory does not list (delisted, renamed or acquired since)
  has no stated exchange, so it is NOT guessed: it is left out of the lists and
  recorded in UNRESOLVED_WITHOUT_LISTING with the reason.

Usage:
    PYTHONPATH=. python scripts/build_listing_universes.py [--write]
Without --write it only reports what it would do.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import importlib.util
import pathlib
import sys

from src.dal.listings import EXCHANGES
from src.dal.us_listings import NASDAQ_LISTED, OTHER_LISTED, us_directory

UNIVERSES = pathlib.Path("src/screening/universes.py")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()

    spec = importlib.util.spec_from_file_location("universes_src", UNIVERSES)
    assert spec is not None and spec.loader is not None, f"cannot load {UNIVERSES}"
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    source = UNIVERSES.read_text()
    # Only lists defined as literals are rewritten; an alias (RUSSELL = REAL_US)
    # follows its target. Dicts of lists (HOMM_SPECIALIZED_TICKERS) are
    # rewritten value by value.
    lists = {k: v for k, v in vars(mod).items()
             if isinstance(v, list) and v and all(isinstance(x, str) for x in v) and k.isupper()
             and f"{k}: List[str] = [" in source}
    dicts = {k: v for k, v in vars(mod).items()
             if isinstance(v, dict) and v and k.isupper()
             and all(isinstance(x, list) for x in v.values()) and f"{k}: Dict[str, List[str]] = {{" in source}

    suffix_to_mic = {e.yahoo_suffix: e.mic for e in EXCHANGES.values() if e.yahoo_suffix}
    directory, stamp = us_directory()
    if not directory:
        raise SystemExit("Nasdaq Trader's symbol directories could not be read; nothing was changed.")
    unresolved: dict[str, str] = {}

    def to_listing(sym: str) -> str | None:
        if ":" in sym:
            return sym                                   # already a listing
        if "." in sym:
            root, suffix = sym.rsplit(".", 1)
            mic = suffix_to_mic.get("." + suffix)
            if mic is None:
                unresolved[sym] = f"Yahoo suffix .{suffix} is not in the exchange table"
                return None
            return f"{root}:{mic}"
        mic = directory.get(sym)
        if mic is None:
            unresolved[sym] = "not listed in the Nasdaq Trader directory (delisted, renamed or acquired)"
            return None
        return f"{sym}:{mic}"

    converted = {k: [x for x in (to_listing(s) for s in v) if x] for k, v in lists.items()}
    converted_dicts = {k: {g: [x for x in (to_listing(s) for s in members) if x] for g, members in v.items()}
                       for k, v in dicts.items()}
    for k, v in lists.items():
        print(f"{k}: {len(v)} -> {len(converted[k])}")
    for k, v in dicts.items():
        print(f"{k}: {sum(map(len, v.values()))} -> {sum(map(len, converted_dicts[k].values()))} (in {len(v)} groups)")
    print(f"unresolved: {len(unresolved)}")
    if not args.write:
        for s, why in sorted(unresolved.items())[:40]:
            print(f"  {s}: {why}")
        return 0

    text = source
    for k, v in converted.items():
        start = text.index(f"{k}: List[str] = [")
        end = text.index("]", start + len(f"{k}: List[str] = [")) + 1   # past the ']' of List[str]
        text = text[:start] + f"{k}: List[str] = {v!r}" + text[end:]
    for k, v in converted_dicts.items():
        start = text.index(f"{k}: Dict[str, List[str]] = {{")
        end = text.index("\n", start)
        text = text[:start] + f"{k}: Dict[str, List[str]] = {v!r}" + text[end:]
    header = (
        f"# LISTINGS (2026-09-27): every entry is SYMBOL:MIC. US exchanges from Nasdaq Trader's\n"
        f"# symbol directories ({NASDAQ_LISTED}, {OTHER_LISTED}; file creation time {stamp});\n"
        f"# other venues from the Yahoo suffix via src/dal/listings.py. Regenerate with\n"
        f"# scripts/build_listing_universes.py. Symbols with no stated exchange are NOT guessed:\n"
        f"# they are left out and listed in UNRESOLVED_WITHOUT_LISTING.\n"
    )
    text = text.replace("\n", "\n" + header, 1) if not text.startswith("#") else header + text
    text += ("\n\n# Symbols the sources above could not place on an exchange (retrieved "
             f"{_dt.date.today().isoformat()}). Excluded from every universe rather than guessed.\n"
             f"UNRESOLVED_WITHOUT_LISTING: Dict[str, str] = {dict(sorted(unresolved.items()))!r}\n")
    UNIVERSES.write_text(text)
    print(f"wrote {UNIVERSES}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
