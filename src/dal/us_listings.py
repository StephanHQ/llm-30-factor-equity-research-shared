"""The exchange a US security is listed on, from Nasdaq Trader's directories.

nasdaqlisted.txt (Nasdaq) and otherlisted.txt (NYSE, NYSE American, NYSE Arca,
Cboe BZX, IEX) list every security on a US exchange with its listing venue --
today's. The screening universes were built from them
(scripts/build_listing_universes.py), and peer discovery reads them to state
a peer's listing (src/dal/peer_discovery.py): the pipeline never guesses an
exchange. A share class is written there with a dot (BF.B), by SEC and Yahoo
with a hyphen (BF-B); the hyphen form is kept. Test issues are left out.
"""
from __future__ import annotations

import logging
from typing import Dict, List, Optional, Tuple

from . import http_breaker

logger = logging.getLogger(__name__)

NASDAQ_LISTED = "https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqlisted.txt"
OTHER_LISTED = "https://www.nasdaqtrader.com/dynamic/SymDir/otherlisted.txt"
OTHER_EXCHANGE_CODE_TO_MIC = {"N": "XNYS", "A": "XASE", "P": "ARCX", "Z": "BATS", "V": "IEXG"}

_DIRECTORY: Optional[Dict[str, str]] = None


def parse_directories(nasdaq_lines: List[str], other_lines: List[str]) -> Tuple[Dict[str, str], str]:
    """{symbol (hyphen share-class form): MIC}, plus the directories' creation stamp."""
    out: Dict[str, str] = {}
    stamp = ""
    for line in nasdaq_lines[1:]:
        if line.startswith("File Creation Time"):
            stamp = line.split(":", 1)[1].split("|")[0].strip()
            continue
        cols = line.split("|")
        if len(cols) > 3 and cols[3] == "N":            # not a test issue
            out[cols[0].replace(".", "-")] = "XNAS"
    for line in other_lines[1:]:
        if line.startswith("File Creation Time"):
            continue
        cols = line.split("|")
        if len(cols) > 6 and cols[6] == "N" and cols[2] in OTHER_EXCHANGE_CODE_TO_MIC:
            out[cols[0].replace(".", "-")] = OTHER_EXCHANGE_CODE_TO_MIC[cols[2]]
    return out, stamp


def fetch_lines(url: str) -> List[str]:
    """One directory's lines; raises when it cannot be read."""
    res = http_breaker.get(url, timeout=30)
    res.raise_for_status()
    return res.text.splitlines()


def us_directory() -> Tuple[Dict[str, str], str]:
    """Both directories, fetched and parsed; ({}, "") when either is unreachable."""
    try:
        return parse_directories(fetch_lines(NASDAQ_LISTED), fetch_lines(OTHER_LISTED))
    except Exception as exc:                               # pragma: no cover - network
        logger.warning("US listing directories unreachable: %r", exc)
        return {}, ""


def us_mic(symbol: str) -> Optional[str]:
    """The MIC a US symbol is listed on today, or None when the directories do
    not list it (or could not be read). Fetched once per process."""
    global _DIRECTORY
    if _DIRECTORY is None:
        directory, _ = us_directory()
        if not directory:
            return None                                    # not kept: the next call retries
        _DIRECTORY = directory
    return _DIRECTORY.get(symbol.upper())
