"""How much of each filing section the dossier loses to SECTION_CAPS.

SOURCING_PLAN.md, Phase 0: "Measure the full length of Items 1, 1A, 7 and 15
against the caps for the SEC-covered cases." For each case in
tests/data/homm_case_studies.json that SEC covers, this reads the filing
the dossier reads at the case's own date (SECTextFetcher.latest_filing) and
parses it three times: with today's caps, whole, and with one-character caps.

A section that ends at the next heading shrinks under the tiny caps: it is
BOUNDED, and its whole length against the cap is what the dossier loses. A
section found by content (a foreign annual report's region, a prospectus
window) does not shrink: it is a WINDOW of fixed length from where it starts,
with no end to measure against. A section the parse did not find is ABSENT.

Needs AI_STOCK_ANALYST_SEC_CONTACT in .env and network access to SEC EDGAR.

    PYTHONPATH=. .venv/bin/python scripts/measure_filing_truncation.py [--json PATH]
"""
import argparse
import json
from pathlib import Path
from typing import Any, Dict, List

import src.config_env  # noqa: F401  -- loads .env (the SEC contact)
from src.dal.listings import parse_listing
from src.dal.sec_text_fetcher import SECTION_CAPS, SECTextFetcher

ROOT = Path(__file__).resolve().parent.parent
CASES_FILE = ROOT / "tests" / "data" / "homm_case_studies.json"
SECTIONS = (("item_1", "item_1_business"), ("item_1a", "item_1a_risk_factors"),
            ("item_7", "item_7_mda"), ("item_15", "item_15_material_contracts"))


def measure(fetcher: SECTextFetcher, symbol: str, as_of_date: str) -> Dict[str, Any]:
    filing = fetcher.latest_filing(symbol, as_of_date)
    if not filing:
        return {"filing": None, "sections": []}
    text = filing["text"]
    capped = fetcher._parse_sec_items(text, symbol)
    whole = fetcher._parse_sec_items(text, symbol, caps={})
    probe = fetcher._parse_sec_items(text, symbol, caps={key: 1 for key, _ in SECTIONS})
    rows: List[Dict[str, Any]] = []
    for key, field in SECTIONS:
        c, w, p = (getattr(x, field) or "" for x in (capped, whole, probe))
        if not w:
            status = "ABSENT"
        elif len(p) < len(w):
            status = "BOUNDED"
        else:
            status = "WINDOW"
        rows.append({"section": key, "status": status, "whole_chars": len(w), "kept_chars": len(c),
                     "cap": SECTION_CAPS[key] if status == "BOUNDED" else None,
                     "kept_pct": round(100.0 * len(c) / len(w), 1) if w else None})
    return {"filing": {k: filing[k] for k in ("form", "filed", "accession")}, "document_chars": len(text),
            "sections": rows}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", type=Path, default=None, help="also write the measurement here")
    args = ap.parse_args()

    cases = json.loads(CASES_FILE.read_text())["cases"]
    fetcher = SECTextFetcher()
    out: Dict[str, Any] = {}
    print("| case | filing | section | status | whole | kept | kept % |")
    print("|---|---|---|---|---|---|---|")
    for key, meta in cases.items():
        symbol = parse_listing(meta["listing"]).sec_symbol
        if symbol is None:
            continue
        result = measure(fetcher, symbol, meta["as_of_date"])
        out[key] = {"listing": meta["listing"], "as_of_date": meta["as_of_date"], **result}
        f = result["filing"]
        label = f"{f['form']} filed {f['filed']}" if f else "no filing on or before the date"
        for r in result["sections"] or [{"section": "-", "status": "-", "whole_chars": "-",
                                          "kept_chars": "-", "kept_pct": None}]:
            pct = "" if r["kept_pct"] is None else f"{r['kept_pct']:.0f}%"
            print(f"| {key} @ {meta['as_of_date']} | {label} | {r['section']} | {r['status']} "
                  f"| {r['whole_chars']} | {r['kept_chars']} | {pct} |")
    if args.json:
        args.json.write_text(json.dumps(out, indent=1))
        print(f"\nwritten: {args.json}")


if __name__ == "__main__":
    main()
