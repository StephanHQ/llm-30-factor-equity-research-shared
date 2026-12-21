"""Explicit listings: a security is a SYMBOL on an exchange named by its MIC.

Why this exists (user decision, 2026-09-27): the pipeline used to GUESS where a
ticker trades. An unsuffixed ticker was taken to be a US listing, a Yahoo
suffix was read as a country, "European" was inferred from a suffix set, and
SEC coverage from whether a symbol happened to match SEC's ticker map. Every
one of those is a guess about identity, and a wrong guess silently changes the
country's macro series, the currency of the price, and whose filings are read.

Now the caller states the listing as ``SYMBOL:MIC`` -- the symbol as the
exchange quotes it, and the exchange's ISO 10383 Market Identifier Code -- and
everything the pipeline used to infer is READ from the exchange's row below.
A bare symbol, an unknown MIC or a malformed string is rejected: that is an
input error, and there is nothing honest to guess.

SOURCES for the table (reference data, not measurements):
- MIC, operating venue and country: ISO 10383 Market Identifier Codes,
  maintained by SWIFT for ISO (https://www.iso20022.org/market-identifier-codes).
- Trading currency: the currency the venue quotes ordinary shares in. London
  equities are quoted in pence (GBX), not pounds, and Yahoo reports them so.
- Yahoo symbol suffix: Yahoo Finance's documented exchange suffixes
  ("Exchanges and data providers on Yahoo Finance").
- SEC coverage: companies listed on a US national securities exchange file with
  the SEC, including foreign private issuers (20-F / 40-F filers such as a
  Nasdaq-listed Swedish ADR or an NYSE-listed Canadian issuer). A listing
  elsewhere is not SEC-covered, even if its root symbol matches a US ticker.
- Symbol changes (SYMBOL_CHANGES): the issuer's own announcement of the new
  symbol and its first trading day, quoted in each row.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


@dataclass(frozen=True)
class Exchange:
    mic: str
    name: str
    country: str        # ISO 3166-1 alpha-2
    currency: str       # ISO 4217 code the venue quotes ordinary shares in (GBX = pence)
    yahoo_suffix: str   # "" for US venues
    sec_covered: bool


def _x(mic, name, country, currency, yahoo_suffix, sec_covered=False) -> Exchange:
    return Exchange(mic, name, country, currency, yahoo_suffix, sec_covered)


EXCHANGES: Dict[str, Exchange] = {e.mic: e for e in (
    # United States -- one Yahoo symbol space, SEC-covered.
    _x("XNYS", "New York Stock Exchange", "US", "USD", "", True),
    _x("XNAS", "Nasdaq", "US", "USD", "", True),
    _x("XASE", "NYSE American", "US", "USD", "", True),
    _x("ARCX", "NYSE Arca", "US", "USD", "", True),
    _x("BATS", "Cboe BZX Exchange", "US", "USD", "", True),
    # Canada
    _x("XTSE", "Toronto Stock Exchange", "CA", "CAD", ".TO"),
    _x("XTSX", "TSX Venture Exchange", "CA", "CAD", ".V"),
    # Germany
    _x("XETR", "Xetra", "DE", "EUR", ".DE"),
    _x("XFRA", "Frankfurt Stock Exchange", "DE", "EUR", ".F"),
    _x("XMUN", "Boerse Muenchen", "DE", "EUR", ".MU"),
    _x("XBER", "Boerse Berlin", "DE", "EUR", ".BE"),
    _x("XHAM", "Boerse Hamburg", "DE", "EUR", ".HM"),
    _x("XSTU", "Boerse Stuttgart", "DE", "EUR", ".SG"),
    _x("XDUS", "Boerse Duesseldorf", "DE", "EUR", ".DU"),
    # Rest of Europe
    _x("XLON", "London Stock Exchange", "GB", "GBX", ".L"),
    _x("XPAR", "Euronext Paris", "FR", "EUR", ".PA"),
    _x("XAMS", "Euronext Amsterdam", "NL", "EUR", ".AS"),
    _x("XBRU", "Euronext Brussels", "BE", "EUR", ".BR"),
    _x("XLIS", "Euronext Lisbon", "PT", "EUR", ".LS"),
    _x("XMIL", "Borsa Italiana", "IT", "EUR", ".MI"),
    _x("XMAD", "Bolsa de Madrid", "ES", "EUR", ".MC"),
    _x("XWBO", "Wiener Boerse", "AT", "EUR", ".VI"),
    _x("XSWX", "SIX Swiss Exchange", "CH", "CHF", ".SW"),
    _x("XSTO", "Nasdaq Stockholm", "SE", "SEK", ".ST"),
    _x("XOSL", "Oslo Bors", "NO", "NOK", ".OL"),
    _x("XCSE", "Nasdaq Copenhagen", "DK", "DKK", ".CO"),
    _x("XHEL", "Nasdaq Helsinki", "FI", "EUR", ".HE"),
    # Asia-Pacific and elsewhere
    _x("XTKS", "Tokyo Stock Exchange", "JP", "JPY", ".T"),
    _x("XHKG", "Hong Kong Exchanges", "HK", "HKD", ".HK"),
    _x("XASX", "Australian Securities Exchange", "AU", "AUD", ".AX"),
    _x("XSES", "Singapore Exchange", "SG", "SGD", ".SI"),
    _x("XKRX", "Korea Exchange", "KR", "KRW", ".KS"),
    _x("XNSE", "National Stock Exchange of India", "IN", "INR", ".NS"),
    _x("BVMF", "B3", "BR", "BRL", ".SA"),
)}


# The index a listing's beta is measured against (2026-11-13, behind
# HOMM_BETA_BASIS): "Am sinnvollsten ist es, wenn Sie das Beta einer Aktie auf
# einen Index beziehen, in dem die Aktie tatsächlich gelistet ist. Zum Beispiel
# ermitteln Sie das Beta der Siemens-Aktie zum DAX" (course-pdf-16 p.14). Each
# listing country's broadest index with a price history at Yahoo: an
# all-share index where one is there (FTSE All-Share, SPI, OMX Stockholm All-
# Share, S&P/TSX Composite); the DAX for Germany, his example (no German
# all-share index is at Yahoo); the S&P 500 for the US (SPY, the market whose
# premium the CAPM uses). A country without one has no home-index beta.
HOME_INDEX_BY_COUNTRY: Dict[str, tuple] = {
    "US": ("SPY", "S&P 500"), "CA": ("^GSPTSE", "S&P/TSX Composite"), "DE": ("^GDAXI", "DAX"),
    "GB": ("^FTAS", "FTSE All-Share"), "FR": ("^FCHI", "CAC 40"), "NL": ("^AEX", "AEX"), "BE": ("^BFX", "BEL 20"),
    "PT": ("PSI20.LS", "PSI 20"), "IT": ("FTSEMIB.MI", "FTSE MIB"), "ES": ("^IBEX", "IBEX 35"),
    "AT": ("^ATX", "ATX"), "CH": ("^SSHI", "Swiss Performance Index"), "SE": ("^OMXSPI", "OMX Stockholm All-Share"),
    "DK": ("^OMXC25", "OMX Copenhagen 25"), "FI": ("^OMXH25", "OMX Helsinki 25"), "JP": ("^N225", "Nikkei 225"),
    "HK": ("^HSI", "Hang Seng"), "AU": ("^AXJO", "S&P/ASX 200"), "SG": ("^STI", "Straits Times"),
    "KR": ("^KS11", "KOSPI"), "IN": ("^NSEI", "NIFTY 50"), "BR": ("^BVSP", "Bovespa"),
}

# Countries whose listings are benchmarked against the STOXX Europe 600 sector
# ETFs rather than the US SPDRs. What decides the benchmark is where the SHARES
# trade, not where the company is registered: a Swedish company listed on Nasdaq
# (OTLY:XNAS) stays on the US benchmarks.
EUROPEAN_COUNTRIES = frozenset({"DE", "FR", "NL", "BE", "PT", "IT", "ES", "AT", "CH",
                                "SE", "NO", "DK", "FI", "GB"})


class ListingError(ValueError):
    """The listing string is not a valid SYMBOL:MIC for a known exchange."""


@dataclass(frozen=True)
class SymbolChange:
    """The exchange began quoting a listing under a new symbol.

    A data provider then files the whole price history under the new symbol and
    answers the old one with "Quote not found", so the provider symbols follow
    the change. The stated listing keeps the symbol the company traded under at
    the analysis date, and that symbol names it only before `effective`: after
    the change an exchange may give the old symbol to another company.
    """
    new_symbol: str
    effective: str   # ISO date of the first trading day under the new symbol
    source: str
    # The issuer's name before the change, where the change's own source states a
    # change of name that day (2026-11-25): the company's name for an analysis
    # dated before it (src/dal/dated_identity.py). None where the name stayed.
    former_name: Optional[str] = None


# Listings whose exchange symbol has since changed, keyed by the listing as it
# was. One row per change, each with the document that states it.
SYMBOL_CHANGES: Dict[str, SymbolChange] = {
    # blockescence plc, Homm's M8G case at 2018-06-09, traded on Xetra as BCK
    # until it became Media and Games Invest plc in June 2019. The release gives
    # no first trading day under M8G; its date stands for it (the company's own
    # release of 2019-07-05 already names M8G), so a date between them may still
    # have quoted BCK. Added 2026-10-25 with the case's move to its own date.
    "BCK:XETR": SymbolChange(
        new_symbol="M8G", effective="2019-06-17", former_name="blockescence plc",
        source="Media and Games Invest plc, \"Media and Games Invest - Corporate name change completed\", "
               "Valletta, Malta, 17 June 2019: \"In the wake of the change of name, the stock exchange symbol "
               "will be changed from BCK to M8G.\""),
    # Media and Games Invest (renamed Verve Group SE on 2024-06-13) traded on
    # Xetra as M8G from 2019-06-17, when blockescence plc became Media and Games
    # Invest plc and "the stock exchange symbol will be changed from BCK to M8G",
    # until its uplisting to the Regulated Market. Yahoo holds the whole history,
    # from 2012-10-15, under VRV.DE (checked 2026-10-12: EUR 5.605 on 2021-09-17;
    # M8G.DE answers "Quote not found").
    "M8G:XETR": SymbolChange(
        new_symbol="VRV", effective="2025-05-12",
        source="Verve Group SE, regulatory news, Stockholm, 2025-05-12: \"With today's launch of "
               "trading on the Regulated Market of the Frankfurt Stock Exchange ... The shares will now "
               "be traded under the new ticker symbol 'VRV.'\""),
}


@dataclass(frozen=True)
class Listing:
    symbol: str
    mic: str

    @property
    def exchange(self) -> Exchange:
        return EXCHANGES[self.mic]

    @property
    def id(self) -> str:
        """The canonical identifier, e.g. "LMT:XNYS"."""
        return f"{self.symbol}:{self.mic}"

    @property
    def country(self) -> str:
        return self.exchange.country

    @property
    def currency(self) -> str:
        return self.exchange.currency

    @property
    def is_european(self) -> bool:
        return self.exchange.country in EUROPEAN_COUNTRIES

    @property
    def current_symbol(self) -> str:
        """The symbol the exchange quotes this listing under today: the stated
        one, or its replacement after every symbol change since (SYMBOL_CHANGES,
        followed through: BCK -> M8G -> VRV)."""
        symbol, seen = self.symbol, set()
        while symbol not in seen:
            seen.add(symbol)
            change = SYMBOL_CHANGES.get(f"{symbol}:{self.mic}")
            if change is None:
                break
            symbol = change.new_symbol
        return symbol

    @property
    def yahoo_symbol(self) -> str:
        return f"{self.current_symbol}{self.exchange.yahoo_suffix}"

    @property
    def sec_symbol(self) -> Optional[str]:
        """The symbol to look up at SEC, or None for a listing SEC does not cover.
        SEC's ticker map is today's, so a changed symbol is looked up as it is now."""
        return self.current_symbol if self.exchange.sec_covered else None

    def __str__(self) -> str:
        return self.id


def parse_listing(value: "str | Listing") -> Listing:
    """``"LMT:XNYS"`` -> Listing("LMT", "XNYS"). Rejects anything else.

    No suffix is interpreted, no default exchange is assumed, and the symbol is
    only upper-cased and stripped -- it is otherwise taken exactly as given.
    """
    if isinstance(value, Listing):
        return value
    if not isinstance(value, str) or value.count(":") != 1:
        raise ListingError(
            f"{value!r} is not a listing. Give SYMBOL:MIC, e.g. 'LMT:XNYS' or 'SAX:XETR' "
            f"(ISO 10383 MIC; known: {', '.join(sorted(EXCHANGES))}).")
    symbol, mic = (part.strip().upper() for part in value.split(":"))
    if not symbol:
        raise ListingError(f"{value!r} has no symbol before the ':'.")
    if "." in symbol:
        raise ListingError(
            f"{value!r}: give the symbol without a data-provider suffix (e.g. 'SAX:XETR', not "
            f"'SAX.DE:XETR'); a share class is written with a hyphen, as SEC and Yahoo do "
            f"('BRK-B:XNYS').")
    if mic not in EXCHANGES:
        raise ListingError(f"{value!r}: unknown exchange MIC {mic!r}. Known: {', '.join(sorted(EXCHANGES))}.")
    return Listing(symbol, mic)


def check_symbol_date(listing: Listing, analysis_date: str) -> None:
    """Refuse a listing named by a symbol it did not trade under on the analysis
    date (ISO dates compare as strings): one its exchange had replaced by then,
    or one it was given only later (2026-10-25: M8G:XETR at 2018-06-09 named a
    symbol the exchange gave the company a year later). Before a change the old
    symbol names the company and its prices are read under the newest one."""
    change = SYMBOL_CHANGES.get(listing.id)
    if change is not None and analysis_date >= change.effective:
        raise ListingError(
            f"{listing.id} has traded as {change.new_symbol}:{listing.mic} since {change.effective}; "
            f"name it {change.new_symbol}:{listing.mic} for an analysis dated on or after that day.")
    for old_id, earlier in SYMBOL_CHANGES.items():
        old = parse_listing(old_id)
        if old.mic == listing.mic and earlier.new_symbol == listing.symbol and analysis_date < earlier.effective:
            raise ListingError(
                f"{listing.id} traded as {old_id} until {earlier.effective}; name it {old_id} for an "
                f"analysis dated before that day.")


def same_security_symbols(provider_symbol: str) -> frozenset:
    """Every provider symbol one security has been filed under ("VRV.DE" ->
    {"VRV.DE", "M8G.DE"}), so a document resolved under the old symbol is
    found under the new one: the company and its reports did not change."""
    names = {provider_symbol.upper()}
    grew = True
    while grew:
        grew = False
        for old_id, change in SYMBOL_CHANGES.items():
            old = parse_listing(old_id)
            pair = {f"{old.symbol}{old.exchange.yahoo_suffix}", f"{change.new_symbol}{old.exchange.yahoo_suffix}"}
            if names & pair and not pair <= names:
                names |= pair
                grew = True
    return frozenset(names)


def symbol_history(symbol: str) -> List[Tuple[str, Optional[SymbolChange]]]:
    """Every exchange symbol of the listing behind `symbol` -- a provider symbol
    ("VRV.DE", "LMT") or a stated listing ("BCK:XETR") -- oldest first, each with
    the change that ended it (None for the symbol it trades under now):
    "VRV.DE" -> [("BCK", BCK->M8G), ("M8G", M8G->VRV), ("VRV", None)]. One entry
    for a listing whose symbol never changed (SYMBOL_CHANGES)."""
    if ":" in symbol:
        root, mic = symbol.split(":", 1)
        mics = {mic.upper()}
    else:
        root, mics = symbol, {m for m, x in EXCHANGES.items() if not x.yahoo_suffix}
        for m, x in EXCHANGES.items():
            if x.yahoo_suffix and symbol.upper().endswith(x.yahoo_suffix.upper()):
                root = symbol[: -len(x.yahoo_suffix)]
                mics = {mm for mm, xx in EXCHANGES.items() if xx.yahoo_suffix == x.yahoo_suffix}
                break
    root = root.upper()

    def change_of(sym: str) -> Optional[Tuple[str, SymbolChange]]:
        for mic in sorted(mics):
            ch = SYMBOL_CHANGES.get(f"{sym}:{mic}")
            if ch is not None:
                return mic, ch
        return None

    # Forward to the symbol it trades under now, then back to the first.
    seen = {root}
    while (step := change_of(root)) is not None and step[1].new_symbol not in seen:
        root = step[1].new_symbol
        seen.add(root)
    history: List[Tuple[str, Optional[SymbolChange]]] = [(root, None)]
    while True:
        earlier = [(k.split(":")[0], ch) for k, ch in SYMBOL_CHANGES.items()
                   if ch.new_symbol == history[0][0] and k.split(":")[1] in mics
                   and k.split(":")[0] not in {h[0] for h in history}]
        if not earlier:
            return history
        history.insert(0, earlier[0])


def symbol_on_date(symbol: str, as_of_date: str) -> str:
    """The exchange symbol the listing behind `symbol` traded under on the date."""
    for sym, ended in symbol_history(symbol):
        if ended is None or as_of_date < ended.effective:
            return sym
    return symbol_history(symbol)[-1][0]


def yahoo_symbol_of(value: str) -> str:
    """The Yahoo symbol for a stated listing ("SAX:XETR" -> "SAX.DE").

    For the provider boundary only (price history). A value without a ':' is
    already a provider symbol produced by the data layer from a stated listing,
    and is returned unchanged -- nothing is inferred from it.
    """
    return parse_listing(value).yahoo_symbol if ":" in value else value


def sec_symbol_of(value: str) -> "Optional[str]":
    """The SEC symbol for a stated listing, or None when SEC does not cover it."""
    return parse_listing(value).sec_symbol if ":" in value else value
