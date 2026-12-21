"""The six case studies Homm scored by hand: the held-out test set (CLAUDE.md,
rule 2). Nothing is calibrated on them and no rubric names them. Otherwise they
are companies like any other (Rule 5): since 2026-10-18 they can be another
company's peer. Listings as the harness analyses them.
"""
HELD_OUT_LISTINGS = ("LMT:XNYS", "CCJ:XNYS", "M8G:XETR", "SAX:XETR", "OTLY:XNAS", "ATEC:XNAS")
HELD_OUT_SYMBOLS = frozenset(listing.split(":")[0] for listing in HELD_OUT_LISTINGS)
