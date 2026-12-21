"""
Comprehensive Company & Macro Context Dossier.
Consolidates all macro series, market valuation multiples, financial statements,
archetype profile, discovered catalysts, and auxiliary researched metrics into a unified,
unconstrained information structure for 30-factor evaluation.
"""

import logging
from datetime import date
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from .models import TickerMarketData, MacroEconomicData, FinancialStatementData
from .fx import money
from .fundamentals_history import median_span, share_basis_note
from .macro_regime import macro_line_labels
from ..schemas.archetype import CompanyArchetypeProfile, thesis_direction_label
from ..schemas.screening import BENEISH_MANIPULATION_THRESHOLD
from .sec_text_fetcher import (FILING_TEXT_BEGIN, FILING_TEXT_END, QuotableDocument, SECFilingSections,
                               SECTextFetcher)

logger = logging.getLogger(__name__)


# A value reaches the model only if it was measured. Where the data model carries
# a provenance field for it, that field is authoritative; otherwise None means
# unavailable. This file used to print every field as it stood -- pydantic
# defaults and fetch-failure constants included -- so an unmeasured current ratio
# read "1.50", a missing short interest "1.2%", and every section heading steered
# the model toward one case study's decisive fact.
_NOT_MEASURED = {None, "", "UNAVAILABLE", "COURSE_CASE_STUDY_FIXTURE", "STALE_CARRIED_FORWARD"}  # a fixture tag is not a measurement (same set as src/workflows/_step_kit.NOT_MEASURED)
UNAVAILABLE = "UNAVAILABLE"
# The step model's context window: claude-opus-5-5 under claude CLI 2.1.296
# reports 1,000,000 (modelUsage.contextWindow, read 2026-10-14). Characters
# per token is an ESTIMATE for English filing text, used only to warn.
MODEL_CONTEXT_TOKENS = 1_000_000
_CHARS_PER_TOKEN = 4.0


def company_filing(market: TickerMarketData, analysis_date: Optional[str],
                   sec_text_fetcher: Optional[SECTextFetcher] = None) -> Optional[SECFilingSections]:
    """The company's filing as the dossier prints it: its latest annual report
    filed on or before the date (SEC, else its own report outside SEC), with the
    year's current reports. Read by the dossier, and before Step 1 when Step 1 is
    shown it (HOMM_STEP1_EVIDENCE, 2026-11-25) -- one read handed to both."""
    fetcher = sec_text_fetcher or SECTextFetcher()
    # `analysis_date` MUST reach the filing fetch. Without it the fetcher
    # returns the company's latest 10-K regardless of the as-of date, which
    # for a 2021 analysis of Lockheed meant reading the FY2025 filing --
    # look-ahead handed directly to the reasoning layer.
    sec_sections = fetcher.fetch_structured_filing_sections(
        market.ticker, as_of_date=analysis_date
    )
    # A company SEC does not cover gets nothing from the fetcher above --
    # Stroeer and Media & Games Invest have no CIK at all, so every step
    # that reads Item 1/1A/7 saw a stub for them. Their own annual reports
    # are the equivalent source, gated on the same as-of date.
    # The SEC path returns empty sections labelled UNAVAILABLE when it has
    # nothing real, and a parse that caught only a table-of-contents line
    # is short, so substance is the test. A real Item 1 runs to thousands
    # of characters.
    _sec_len = len((sec_sections.item_1_business or "")) if sec_sections else 0
    if _sec_len < 2000:
        try:
            from .foreign_filing_fetcher import fetch_structured_filing_sections as _foreign
            # The provider's name, as before 2026-11-25: the finder resolves
            # the issuer from today's profile (name and website together) and
            # dates the report itself; the name of the date is the analysis's.
            foreign = _foreign(market.ticker, as_of_date=analysis_date,
                               company_name=market.company_name_provider or market.company_name,
                               website=getattr(market, "website", None),
                               listing_country=market.listing_country)
            if foreign is not None:
                sec_sections = foreign
        except Exception as exc:
            # An unreachable archive is a gap: the sections stay as the SEC
            # path left them, which prints as UNAVAILABLE below.
            logger.warning("%s: foreign-filing fetch failed; filing sections stay UNAVAILABLE: %r",
                           market.ticker, exc)
    # Every 8-K / 6-K of the year up to the date (SOURCING_PLAN.md Phase 2),
    # read here because this is the analysis: discovery and the helpers that
    # read a filing's sections run over many companies and do not need them.
    if sec_sections is not None:
        asof = analysis_date or date.today().isoformat()
        try:
            reports, prov, note, start = fetcher.current_reports(
                market.ticker, asof, annual_period_end=sec_sections.period_end,
                annual_filed=sec_sections.filed_date)
        except Exception as exc:
            reports, prov, note, start = [], "UNAVAILABLE", f"the fetch failed: {exc!r}", None
            logger.warning("%s: current reports UNAVAILABLE: %r", market.ticker, exc)
        sec_sections.current_reports, sec_sections.current_reports_provenance = reports, prov
        sec_sections.current_reports_note, sec_sections.current_reports_from = note, start
        # Nothing is cut (user decision 2026-10-12), so a filing and a year of
        # reports past the model's window fail every step; say so up front.
        chars = len(sec_sections.document_text(asof))
        if chars / _CHARS_PER_TOKEN > 0.9 * MODEL_CONTEXT_TOKENS:
            logger.warning("%s: the filing and its current reports run to %s characters, about %s tokens -- "
                           "near or past the model's %s-token window; the steps may fail", market.ticker,
                           f"{chars:,}", f"{int(chars / _CHARS_PER_TOKEN):,}", f"{MODEL_CONTEXT_TOKENS:,}")
    return sec_sections


def filing_former_names(market: TickerMarketData, sections: Optional[SECFilingSections]) -> List[str]:
    """Every name the registry the filing came from records for the issuer,
    present and former (SECFilingSections.issuer_names), and today's name where
    the company's name of the date differs (src/dal/dated_identity.py): masked
    like the company's own name."""
    return list(dict.fromkeys(
        n for n in [*(sections.issuer_names if sections else []), market.company_name_provider]
        if n and n != market.company_name))


def _measured(obj: Any, field: str, *provenance: str) -> Any:
    """`obj.field` if it was measured, else None. Every named provenance field
    must say it was; one the object does not carry counts as NOT measured (the
    same rule as src/workflows/_step_kit.measured -- it used to be skipped,
    which let a value through on a misspelled or not-yet-added provenance
    field). Zero-valued multiples count as absent only where the caller says so."""
    val = getattr(obj, field, None)
    if val is None:
        return None
    for p in provenance:
        if getattr(obj, p, None) in _NOT_MEASURED:
            return None
    return val


def _fmt(val: Any, spec: str = "", prefix: str = "", suffix: str = "", scale: float = 1.0) -> str:
    if val is None:
        return UNAVAILABLE
    try:
        return f"{prefix}{(val * scale if scale != 1.0 else val):{spec}}{suffix}"
    except (TypeError, ValueError):
        return f"{prefix}{val}{suffix}"


def _fred_basis_line(basis: Dict[str, str]) -> str:
    """Where the macro figures above were read from: as FRED had published them
    on the analysis date (ALFRED), or -- named -- today's file. "" when none
    was read."""
    if not basis:
        return ""
    groups: Dict[str, List[str]] = {}
    for sid, where in basis.items():
        groups.setdefault(where, []).append(sid)
    alfred_n = len(groups.pop("as published on the date (ALFRED)", []))
    parts = [f"{alfred_n} of {len(basis)} as published on the analysis date (ALFRED)"] if alfred_n else []
    parts += [f"{where}: {', '.join(sids)}" for where, sids in sorted(groups.items())]
    return f"- FRED series read: {'; '.join(parts)}\n"


def _note(text: Optional[str]) -> str:
    """` (text)` after a printed value, or nothing."""
    return f" ({text})" if text else ""


def _money(val: Any, currency: Optional[str]) -> str:
    if val is None:
        return UNAVAILABLE
    return money(val, currency, ".2f" if abs(val) >= 1e9 else ".1f", "auto")


def _price(val: Any, currency: Optional[str]) -> str:
    return money(val, currency, ".2f", unavailable=UNAVAILABLE)


def _nonzero(val: Any) -> Any:
    """For prices and multiples, where 0 is not a possible measurement and has
    been how "absent" was stored. Not used for amounts or counts, where a real
    zero (no backlog, no add-backs) is a measurement like any other."""
    return val if val else None


def _text(val: Optional[str]) -> str:
    """A label or a passage as given, or UNAVAILABLE when there is none."""
    return val if val else UNAVAILABLE


def _raw(item: "DiscoveredMetricItem") -> str:
    """A discovered metric's value with its unit, or UNAVAILABLE."""
    return UNAVAILABLE if item.raw_value is None else f"{item.raw_value}{item.unit}"


class DiscoveredMetricItem(BaseModel):
    """Auxiliary metric ideated, discovered, or derived by the AI."""
    metric_id: str
    metric_name: str
    # MACRO, INDUSTRY, FINANCIAL, PROXY. Required: an item whose producer did
    # not classify it used to be labelled MACRO by default.
    category: str
    raw_value: Any
    unit: str = ""
    source_name: str
    source_url: Optional[str] = None
    exact_citation_quote: str
    derivation_notes: Optional[str] = None


class CompanyContextDossier(BaseModel):
    """
    Comprehensive unconstrained data dossier for a company and its macro environment.
    """
    ticker: str
    # None when the identity lookup did not resolve them. They used to be
    # typed `str` and fed the "General" / ticker-string sentinels that the
    # market record carried on a failed lookup.
    company_name: Optional[str]
    sector: Optional[str]
    industry: Optional[str]
    analysis_date: str

    market: TickerMarketData
    macro: MacroEconomicData
    financials: FinancialStatementData
    archetype: Optional[CompanyArchetypeProfile] = None

    discovered_auxiliary_metrics: List[DiscoveredMetricItem] = Field(default_factory=list)
    raw_sec_text_snippet: Optional[str] = None
    sec_filing_sections: Optional[SECFilingSections] = None
    # Whether the model is shown the company's name and ticker
    # (src/router/masking.py). The pipeline sets it for an anonymised run and
    # every step reads it from here (src/workflows/_step_kit.synthesize_step),
    # so it reaches all thirty without each step passing it on.
    anonymize: bool = False
    # Names the company filed under before its present one, masked with it:
    # a historical filing uses the name of its day.
    former_names: List[str] = Field(default_factory=list)

    @classmethod
    def build_from_dal(
        cls,
        market: TickerMarketData,
        financials: FinancialStatementData,
        macro: MacroEconomicData,
        archetype: Optional[CompanyArchetypeProfile] = None,
        discovered_metrics: Optional[List[DiscoveredMetricItem]] = None,
        analysis_date: Optional[str] = None,
        sec_text_fetcher: Optional[SECTextFetcher] = None,
        anonymize: bool = False,
        filing_read: bool = False,
        sec_filing_sections: Optional[SECFilingSections] = None,
    ) -> "CompanyContextDossier":
        """Factory constructor from DAL models. `filing_read`: the filing was
        read before Step 1 (company_filing) and `sec_filing_sections` is what it
        found, None included -- it is not read again."""
        sec_sections = (sec_filing_sections if filing_read
                        else company_filing(market, analysis_date, sec_text_fetcher))
        return cls(
            ticker=market.ticker,
            company_name=market.company_name,
            # Only a sector/industry the identity lookup actually resolved.
            sector=_measured(market, "sector", "sector_industry_provenance"),
            industry=_measured(market, "industry", "sector_industry_provenance"),
            # An undated run is an analysis as of today.
            analysis_date=analysis_date or date.today().isoformat(),
            market=market,
            macro=macro,
            financials=financials,
            archetype=archetype,
            discovered_auxiliary_metrics=discovered_metrics or [],
            sec_filing_sections=sec_sections,
            raw_sec_text_snippet=(sec_sections.full_text or None) if sec_sections else None,
            anonymize=anonymize,
            former_names=filing_former_names(market, sec_sections),
        )

    def quotable_documents(self) -> List[QuotableDocument]:
        """The verbatim document text this dossier prints -- the filing's
        sections -- each with the document it is from. A step's quote counts
        as a citation only when it is found in one of these (llm_router)."""
        return self.sec_filing_sections.quotable_documents() if self.sec_filing_sections else []

    def _measured_values(self) -> Dict[str, Any]:
        """Every value either formatter prints, None where it was not measured."""
        m, mk, f = self.macro, self.market, self.financials
        FP = "fundamentals_data_provenance"
        MP = "market_data_provenance"
        v = {
            # Prices and market values are in the listing's trading currency;
            # statement amounts in the snapshot's amounts_currency (the same
            # once data_fetcher has converted them).
            "px_ccy": getattr(mk, "trading_currency", None),
            # The economy the macro snapshot was read for (data_fetcher's
            # macro_country): the listing's.
            "country": getattr(mk, "listing_country", None),
            "ccy": getattr(f, "amounts_currency", None),
            "gdp": _measured(m, "gdp_growth_rate", "gdp_growth_rate_provenance"),
            "fed_funds": _measured(m, "fed_funds_rate", "fed_funds_rate_provenance"),
            "cpi": _measured(m, "cpi_inflation_rate", "cpi_inflation_rate_provenance"),
            "spread": _measured(m, "yield_spread_10y_2y", "yield_spread_10y_2y_provenance"),
            "m2": _measured(m, "m2_money_supply_yoy", "m2_money_supply_yoy_provenance"),
            "vix": _measured(m, "vix_index", "vix_index_provenance"),
            "cape": _measured(m, "shiller_cape_pe", "shiller_cape_pe_provenance"),
            "sp500_pe": _measured(m, "sp500_pe_ratio", "sp500_pe_ratio_provenance"),
            "sp500_pe_basis": (getattr(m, "sp500_pe_basis", None)
                               if _measured(m, "sp500_pe_ratio", "sp500_pe_ratio_provenance") is not None else None),
            "population": _measured(m, "population_growth_rate", "population_growth_provenance"),
            "gov_exp": _measured(m, "gov_expenditure_pct_gdp", "gov_expenditure_provenance"),
            "commodity": _measured(m, "commodity_index_yoy", "commodity_index_yoy_provenance"),
            # A 0-1 probability (macro_regime rescales the FRED 0-100 series).
            "recession": _measured(m, "recession_probability", "recession_probability_provenance"),
            "price": _nonzero(_measured(mk, "current_price", MP)),
            # Which share basis that price is on, when a split followed the date.
            "share_basis": (share_basis_note(mk)
                            if _nonzero(_measured(mk, "current_price", MP)) is not None else None),
            "low52": _nonzero(_measured(mk, "fifty_two_week_low", MP)),
            "high52": _nonzero(_measured(mk, "fifty_two_week_high", MP)),
            "mcap": _nonzero(_measured(mk, "market_cap", "market_cap_provenance", MP)),
            "ev": _nonzero(_measured(mk, "enterprise_value", "enterprise_value_provenance",
                                     "market_cap_provenance", MP)),
            "trailing_pe": _nonzero(_measured(mk, "trailing_pe", MP)),
            "forward_pe": _nonzero(_measured(mk, "forward_pe", "forward_pe_provenance")),
            "pb": _nonzero(_measured(mk, "price_to_book", MP)),
            "ps": _nonzero(_measured(mk, "price_to_sales", "price_to_sales_provenance")),
            "ev_ebitda": _nonzero(_measured(mk, "ev_to_ebitda", "enterprise_value_provenance", MP)),
            "peg": _nonzero(_measured(mk, "peg_ratio", "forward_pe_provenance")),
            "div_yield": _measured(mk, "dividend_yield", "dividend_yield_provenance"),
            "beta": _measured(mk, "beta", "beta_provenance", MP),
            "beta_basis": getattr(mk, "beta_basis", "") or "",
            # yfinance's shortPercentOfFloat, the field's only source, is a
            # FRACTION of float; it was printed with a bare "%" so 1.2% read "0.0%".
            "short_float": _measured(mk, "short_percent_of_float", MP),
            "etf_1y": _measured(mk, "sector_etf_1y_return", "sector_etf_1y_return_provenance"),
            "etf": mk.sector_etf_ticker,
            "etf_scope": (mk.sector_etf_scope or "sector").lower(),
            "peer_pe": _nonzero(_measured(mk, "peer_median_pe", "peer_median_pe_provenance")),
            "peer_basis": mk.peer_group_basis if mk.peer_median_pe_provenance == "SEC_EDGAR_XBRL" else "",
            "iv": _nonzero(_measured(mk, "options_implied_volatility",
                                     "options_implied_volatility_provenance", MP)),
            "backlog": _measured(mk, "order_backlog_usd", "order_backlog_provenance"),
            "backlog_end": mk.order_backlog_period_end,
            "revenue": _measured(f, "total_revenue", FP),
            "gross_profit": _measured(f, "gross_profit", "gross_profit_provenance", FP),
            "gm": _measured(f, "gross_margin_pct", "gross_profit_provenance", FP),
            "gm10": _measured(f, "historical_10y_gross_margin_median", "historical_gross_margin_series_provenance", FP),
            "om": _measured(f, "operating_margin_pct", FP),
            "om10": _measured(f, "historical_10y_operating_margin_median", FP),
            # The fiscal years each median covers (2026-11-14): printed as "10Y"
            # however few years the history held -- three for a filer whose
            # facts begin three years before the date.
            "gm10_span": median_span(getattr(f, "historical_gross_margin_series", None)),
            "om10_span": median_span(getattr(f, "historical_operating_margin_series", None)),
            "op_income": _measured(f, "operating_income", FP),
            # Why a statement that was read has no operating income (2026-11-13).
            "op_income_basis": (getattr(f, "operating_income_basis", "") or ""
                                if _measured(f, "operating_income", FP) is None else ""),
            "net_income": _measured(f, "net_income", FP),
            "ocf": _measured(f, "operating_cash_flow", FP),
            "fcf": _measured(f, "free_cash_flow", FP),
            "roic": _measured(f, "roic_pct", "roic_pct_provenance"),
            "wacc": _measured(f, "wacc_pct", "wacc_pct_provenance"),
            "wacc_basis": (f.wacc_basis if _measured(f, "wacc_pct", "wacc_pct_provenance") is not None
                           else (f"not computed: {f.wacc_unavailable_reason}"
                                 if getattr(f, "wacc_unavailable_reason", "") else "")),
            "segments": getattr(f, "segment_results_basis", "") or "",
            "assets": _measured(f, "total_assets", FP),
            "debt": _measured(f, "total_debt", "total_debt_provenance"),
            "cash": _measured(f, "cash_and_equivalents", "cash_and_equivalents_provenance"),
            "de": _measured(f, "debt_to_equity_ratio", "debt_to_equity_ratio_provenance"),
            "cash_to_debt": _measured(f, "cash_to_debt_ratio", "cash_to_debt_ratio_provenance"),
            "current_ratio": _measured(f, "current_ratio", "current_ratio_provenance"),
            "beneish": _measured(f, "beneish_m_score", "beneish_m_score_provenance"),
            "sloan": _measured(f, "sloan_accrual_ratio", FP),
            "non_gaap": _measured(f, "non_gaap_addbacks_pct"),
            "off_bs": _measured(f, "off_balance_sheet_debt"),
            "patents": _measured(f, "patent_citations_count", "qualitative_ip_data_provenance"),
            "trials": _measured(f, "clinical_trials_count", "qualitative_ip_data_provenance"),
        }
        v["spread_rw"] = (v["roic"] - v["wacc"]) if v["roic"] is not None and v["wacc"] is not None else None
        return v

    def get_all_metric_facts(self) -> List[str]:
        """Returns exhaustive list of formatted metric facts available across the dossier.

        An unmeasured value is listed as UNAVAILABLE, never as its default.
        """
        v = self._measured_values()
        lab = macro_line_labels(v["country"])
        facts = [
            f"REAL_GDP_GROWTH_YOY [{lab['gdp']}]: {_fmt(v['gdp'], '.1f', suffix='%')}",
            f"POLICY_RATE [{lab['fed_funds']}]: {_fmt(v['fed_funds'], '.2f', suffix='%')}",
            f"CPI_INFLATION_RATE_YOY [{lab['cpi']}]: {_fmt(v['cpi'], '.1f', suffix='%')}",
            f"YIELD_CURVE_SPREAD [{lab['spread']}]: {_fmt(v['spread'], '+.2f', suffix='%')}",
            f"MONEY_SUPPLY_YOY [{lab['m2']}]: {_fmt(v['m2'], '+.1f', suffix='%')}",
            f"CBOE_VIX_INDEX: {_fmt(v['vix'], '.1f')}",
            f"SHILLER_CAPE_PE: {_fmt(v['cape'], '.1f', suffix='x')}",
            f"SP500_PE_RATIO: {_fmt(v['sp500_pe'], '.1f', suffix='x')}{_note(v['sp500_pe_basis'])}",
            f"POPULATION_GROWTH_YOY [{lab['population']}]: {_fmt(v['population'], '.2f', suffix='%')}",
            f"GOV_EXPENDITURE_PCT_GDP [{lab['gov_exp']}]: {_fmt(v['gov_exp'], '.1f', suffix='%')}",
            f"COMMODITY_INPUT_INDEX_YOY [{lab['commodity']}]: {_fmt(v['commodity'], '+.1f', suffix='%')}",
            f"RECESSION_PROBABILITY [{lab['recession']}]: {_fmt(v['recession'], '.1f', suffix='%', scale=100.0)}",
            f"CURRENT_STOCK_PRICE: {_price(v['price'], v['px_ccy'])}",
            f"MARKET_CAP: {_money(v['mcap'], v['px_ccy'])}",
            f"ENTERPRISE_VALUE: {_money(v['ev'], v['px_ccy'])}",
            f"TRAILING_PE: {_fmt(v['trailing_pe'], '.1f', suffix='x')}",
            f"FORWARD_PE: {_fmt(v['forward_pe'], '.1f', suffix='x')}",
            f"PRICE_TO_BOOK: {_fmt(v['pb'], '.2f', suffix='x')}",
            f"PRICE_TO_SALES: {_fmt(v['ps'], '.2f', suffix='x')}",
            f"EV_TO_EBITDA: {_fmt(v['ev_ebitda'], '.1f', suffix='x')}",
            f"PEG_RATIO: {_fmt(v['peg'], '.2f')}",
            f"DIVIDEND_YIELD: {_fmt(v['div_yield'], '.2f', suffix='%', scale=100.0)}",
            f"ASSET_BETA: {_fmt(v['beta'], '.2f')}",
            f"SHORT_INTEREST_FLOAT_PCT: {_fmt(v['short_float'], '.1f', suffix='%', scale=100.0)}",
            f"SECTOR_ETF_1Y_RETURN: {_fmt(v['etf_1y'], '+.1f', suffix='%')} ({v['etf_scope']} ETF: {_text(v['etf'])})",
            f"PEER_MEDIAN_PE: {_fmt(v['peer_pe'], '.1f', suffix='x')}",
            f"OPTIONS_IMPLIED_VOLATILITY: {_fmt(v['iv'], '.1f', suffix='%')}",
        ]
        if v["backlog"] is not None:
            facts.append(f"CONTRACT_ORDER_BACKLOG: {_money(v['backlog'], 'USD')} "
                         f"(remaining performance obligations at {v['backlog_end']})")
        facts += [
            f"TOTAL_REVENUE: {_money(v['revenue'], v['ccy'])}",
            f"GROSS_MARGIN_PCT (consolidated, GAAP): {_fmt(v['gm'], '.1f', suffix='%')}",
            f"OPERATING_MARGIN_PCT (consolidated, GAAP): {_fmt(v['om'], '.1f', suffix='%')}",
            f"HISTORICAL_OP_MARGIN_MEDIAN ({v['om10_span']}): {_fmt(v['om10'], '.1f', suffix='%')}",
            f"OPERATING_INCOME: {_money(v['op_income'], v['ccy'])}",
        ] + ([f"BUSINESS_SEGMENT_RESULTS: {v['segments']}"] if v["segments"] else []) + [
            f"NET_INCOME: {_money(v['net_income'], v['ccy'])}",
            f"OPERATING_CASH_FLOW: {_money(v['ocf'], v['ccy'])}",
            f"FREE_CASH_FLOW: {_money(v['fcf'], v['ccy'])}",
            f"ROIC_PCT: {_fmt(v['roic'], '.1f', suffix='%')}",
            f"WACC_PCT: {_fmt(v['wacc'], '.1f', suffix='%')}" + (f" ({v['wacc_basis']})" if v['wacc_basis'] else ""),
            f"ROIC_WACC_SPREAD: {_fmt(v['spread_rw'], '+.1f', suffix='%')}",
            f"DEBT_TO_EQUITY_RATIO: {_fmt(v['de'], '.2f')}",
            f"CASH_TO_DEBT_RATIO: {_fmt(v['cash_to_debt'], '.2f')}",
            f"BENEISH_M_SCORE: {_fmt(v['beneish'], '.2f')}",
            f"SLOAN_ACCRUAL_RATIO: {_fmt(v['sloan'], '.3f')}",
        ]
        # Listed only when measured; a measured zero is listed like any value.
        if v["non_gaap"] is not None:
            facts.append(f"NON_GAAP_ADDBACKS_PCT: {_fmt(v['non_gaap'], '.1f', suffix='%')}")
        if v["off_bs"] is not None:
            facts.append(f"OFF_BALANCE_SHEET_DEBT: {_money(v['off_bs'], v['ccy'])}")
        if v["patents"] is not None:
            facts.append(f"PATENT_CITATIONS_COUNT: {v['patents']}")
        if v["trials"] is not None:
            facts.append(f"ACTIVE_CLINICAL_TRIALS: {v['trials']}")

        # Discovered auxiliary metrics
        for item in self.discovered_auxiliary_metrics:
            facts.append(f"{item.metric_name}: {_raw(item)} (Source: {item.source_name})")

        return facts

    def format_dossier_text(self, focus_category: Optional[str] = None, top_down: bool = False,
                            valuation: bool = True, thesis: bool = True, filing: bool = True) -> str:
        """
        Formats the dossier into a rich, structured markdown string for LLM evaluation prompts.

        `top_down` (Factors 1-10, Homm's macro part) withholds the company's own
        valuation target: those steps judge the market and the industry. On
        2026-10-06 Factor 7 -- a purely top-down risk-reward -- took Lockheed's
        DCF target (+186.8%) from this block as its upside scenario and graded
        HIGH, where Homm weighs the market rising 20-30% against falling 30%.

        `valuation=False` withholds the target, the stop and the CRV from a step
        whose question is not this company's value against its price, and
        `filing=False` leaves out the company's filings (the annual report and
        the year's other filings, whole) -- the switch for the measurement of
        whether they pull the top-down steps toward company detail
        (_step_kit, HOMM_TOP_DOWN_FILING).

        `thesis=False` the Step 1 classifier's catalyst and kill-factor
        hypotheses from a step whose question is not the thesis (2026-10-15;
        src/workflows/_step_kit.VALUATION_STEPS / THESIS_STEPS). Shown to every
        step, they were tested again in nearly every one -- on the Lockheed run
        of 2026-10-15 the same budget catalyst ran through all ten macro steps
        and the same kill lines through most of the ten verification points.
        """
        ap = self.archetype
        v = self._measured_values()

        sections = []

        # 1. Company Profile & Archetype Overview
        ap_info = ""
        if ap:
            # Target, stop and CRV come from one resolver and are real only
            # when it named a target source; otherwise they are None and print
            # as UNAVAILABLE.
            crv_real = ap.target_price_source not in _NOT_MEASURED
            crv = ap.crv_ratio if crv_real else None
            target = _nonzero(ap.target_price) if crv_real else None
            stop = _nonzero(ap.stop_loss_price) if crv_real else None
            if top_down:
                crv_line = ("- CRV Setup: not shown to this step -- a top-down step judges the market and "
                            "the industry, not this company's valuation\n")
            elif not valuation:
                crv_line = ("- CRV Setup: not shown to this step -- its question is not this company's "
                            "value against its price\n")
            elif ap.is_long_candidate is None:
                # A class with no thesis direction has no stop and no CRV
                # (2026-11-14); the measured target stands.
                crv_line = (f"- CRV Setup: UNAVAILABLE -- thesis direction {thesis_direction_label(ap)}, so there is "
                            f"no stop and no CRV (Target: {_price(target, v['px_ccy'])}, Target Source: "
                            f"{_text(ap.target_price_source)})\n")
            else:
                crv_line = (f"- CRV Setup: {_fmt(crv, '.1f', suffix=':1')} (Target: {_price(target, v['px_ccy'])}, "
                            f"Stop: {_price(stop, v['px_ccy'])}, Target Source: {_text(ap.target_price_source)})\n")
                # Factor 15's central scenario as the target (src/router/carry_forward.py):
                # where it comes from, and the measured DCF beside it.
                if ap.target_price_source == "FACTOR15_SCENARIO" and ap.target_price_basis:
                    crv_line += f"  Target basis: {ap.target_price_basis}\n"
            ap_info = (
                f"- Investment category (his, course-pdf-32): `{_text(ap.archetype)}` | Lifecycle: "
                f"`{_text(ap.corporate_lifecycle_phase)}`\n"
                f"{crv_line}"
            )
            if not thesis:
                ap_info += ("- Catalysts and kill-factors: not shown to this step -- its question is not the "
                            "thesis's catalyst, its timing or its invalidation\n")
        if ap and thesis:
            ap_info += (
                f"- Dominant Catalyst: {_text(ap.dominant_catalyst)}\n"
                f"- Primary Kill-Factor: {_text(ap.primary_kill_factor)}\n"
            )
            # These four fields are the Step 1 classifier's OWN hypotheses, not
            # measurements: it is handed ratios and asked to propose catalysts.
            # Unlabelled, they read exactly like the measured lines above them,
            # and every step shown them reads this block. Measured before
            # the label existed: LMT at 2021-02-11 was given "FY26/27 defense
            # budget uplift", CCJ at 2019-12-01 "post-Russian enrichment ban".
            if ap.discovered_catalysts:
                ap_info += "- Discovered Forward Catalysts:\n" + "\n".join(f"  * {c}" for c in ap.discovered_catalysts) + "\n"
            if ap.discovered_kill_factors:
                ap_info += "- Discovered Kill-Factors:\n" + "\n".join(f"  * {k}" for k in ap.discovered_kill_factors) + "\n"
            ap_info += (
                "  [The catalyst and kill-factor lines above are HYPOTHESES generated by this "
                "engine's own classifier from the ratios in this dossier. They are NOT filing "
                "text, NOT measured, and NOT verified. Treat them as candidates to test against "
                "the evidence below -- never quote them as a source, and discard any that the "
                "evidence does not support or that postdates the analysis date.]\n"
            )

        sections.append(
            f"=== COMPANY & ARCHETYPE CONTEXT ===\n"
            f"Company: {_text(self.company_name)} ({self.ticker})\n"
            f"Sector: {_text(self.sector)} | Industry: {_text(self.industry)} | Date: {self.analysis_date}\n"
            # What the name and the sector and industry are (2026-11-25): the
            # provider's profile is today's (src/dal/dated_identity.py).
            + (f"Name basis: {self.market.company_name_basis}\n"
               if self.market.company_name_provider or self.company_name is None and self.market.company_name_basis
               else "")
            + (f"Sector and industry basis: {self.market.sector_industry_basis}\n"
               if self.market.sector_industry_basis else "")
            + f"{ap_info}"
        )

        # 2. Comprehensive Macro Environment, each line named by its country and
        # series (2026-11-14; macro_regime.macro_line_labels).
        lab = macro_line_labels(v["country"])
        sections.append(
            f"=== MACROECONOMIC & MONETARY ENVIRONMENT ===\n"
            f"- {lab['gdp']}: {_fmt(v['gdp'], '.1f', suffix='%')}\n"
            f"- {lab['fed_funds']}: {_fmt(v['fed_funds'], '.2f', suffix='%')}\n"
            f"- {lab['cpi']}: {_fmt(v['cpi'], '.1f', suffix='%')}\n"
            f"- {lab['spread']}: {_fmt(v['spread'], '+.2f', suffix='%')}\n"
            f"- {lab['m2']}: {_fmt(v['m2'], '+.1f', suffix='%')}\n"
            f"- {lab['vix']}: {_fmt(v['vix'], '.1f')}\n"
            f"- {lab['cape']}: {_fmt(v['cape'], '.1f', suffix='x')}\n"
            f"- {lab['sp500_pe']}: {_fmt(v['sp500_pe'], '.1f', suffix='x')}{_note(v['sp500_pe_basis'])}\n"
            f"- {lab['population']}: {_fmt(v['population'], '.2f', suffix='%')}\n"
            f"- {lab['gov_exp']}: {_fmt(v['gov_exp'], '.1f', suffix='%')}\n"
            f"- {lab['commodity']}: {_fmt(v['commodity'], '+.1f', suffix='%')}\n"
            f"- {lab['recession']}: {_fmt(v['recession'], '.1f', suffix='%', scale=100.0)}\n"
            + _fred_basis_line(getattr(self.macro, "fred_series_basis", None) or {})
        )

        # 3. Comprehensive Market Multiples & Trading Data
        backlog_note = (f" (remaining performance obligations at {v['backlog_end']})"
                        if v["backlog"] is not None else "")
        sections.append(
            f"=== MARKET TRADING & VALUATION MULTIPLES ===\n"
            f"- Current Price: {_price(v['price'], v['px_ccy'])} | 52W Range: "
            f"{_price(v['low52'], v['px_ccy'])} - {_price(v['high52'], v['px_ccy'])}\n"
            + (f"- {v['share_basis']}\n" if v['share_basis'] else "")
            + f"- Market Cap: {_money(v['mcap'], v['px_ccy'])} | Enterprise Value: {_money(v['ev'], v['px_ccy'])}\n"
            f"- Trailing P/E: {_fmt(v['trailing_pe'], '.1f', suffix='x')} | Forward P/E: "
            f"{_fmt(v['forward_pe'], '.1f', suffix='x')} | Peer Median P/E: {_fmt(v['peer_pe'], '.1f', suffix='x')}"
            + (f" ({v['peer_basis']})" if v['peer_basis'] else "") + "\n"
            f"- Price-to-Book (P/B): {_fmt(v['pb'], '.2f', suffix='x')} | Price-to-Sales (P/S): {_fmt(v['ps'], '.2f', suffix='x')}\n"
            f"- EV/EBITDA: {_fmt(v['ev_ebitda'], '.1f', suffix='x')} | PEG Ratio: {_fmt(v['peg'], '.2f')}\n"
            f"- Dividend Yield: {_fmt(v['div_yield'], '.2f', suffix='%', scale=100.0)}\n"
            # The regression slope of the stock's returns on the index's -- the
            # levered (equity) beta; "Asset Beta", the label until 2026-11-14,
            # names the unlevered one, and steps read it so.
            f"- Beta (regression of the stock's returns on the index's, not unlevered): {_fmt(v['beta'], '.2f')}"
            + (f" ({v['beta_basis']})" if v['beta_basis'] else "")
            + f" | Sector ETF 1Y Return: {_fmt(v['etf_1y'], '+.1f', suffix='%')} "
            f"({v['etf_scope']} ETF: {_text(v['etf'])})\n"
            f"- Short Interest % of Float: {_fmt(v['short_float'], '.1f', suffix='%', scale=100.0)} | "
            f"Options Implied Volatility: {_fmt(v['iv'], '.1f', suffix='%')}\n"
            f"- Order Backlog: {_money(v['backlog'], 'USD')}{backlog_note}\n"
        )

        # 4. Comprehensive Financial Statements & Forensics
        sections.append(
            f"=== FINANCIAL STATEMENTS & FORENSIC METRICS ===\n"
            f"- Total Revenue: {_money(v['revenue'], v['ccy'])} | Gross Profit: {_money(v['gross_profit'], v['ccy'])}\n"
            f"- Gross Margin (consolidated, GAAP): {_fmt(v['gm'], '.1f', suffix='%')} | Median Gross Margin "
            f"({v['gm10_span']}): {_fmt(v['gm10'], '.1f', suffix='%')}\n"
            f"- Operating Margin (consolidated, GAAP): {_fmt(v['om'], '.1f', suffix='%')} | Median Operating Margin "
            f"({v['om10_span']}): {_fmt(v['om10'], '.1f', suffix='%')}\n"
            f"- Operating Income: {_money(v['op_income'], v['ccy'])}"
            + (f" ({v['op_income_basis']}; EBIT, EBITDA, the operating margin and ROIC are not computed)"
               if v['op_income_basis'] else "")
            + f" | Net Income: {_money(v['net_income'], v['ccy'])}\n"
            + (f"- Business segments, as filed: {v['segments']}\n" if v['segments'] else "")
            + f"- Operating Cash Flow: {_money(v['ocf'], v['ccy'])} | Free Cash Flow: {_money(v['fcf'], v['ccy'])}\n"
            f"- ROIC: {_fmt(v['roic'], '.1f', suffix='%')} | WACC: {_fmt(v['wacc'], '.1f', suffix='%')} | "
            f"Spread (ROIC - WACC): {_fmt(v['spread_rw'], '+.1f', suffix='%')}\n"
            + (f"- WACC basis: {v['wacc_basis']}\n" if v['wacc_basis'] else "")
            + f"- Total Assets: {_money(v['assets'], v['ccy'])} | Total Debt: {_money(v['debt'], v['ccy'])} | Cash: {_money(v['cash'], v['ccy'])}\n"
            f"- Debt-to-Equity: {_fmt(v['de'], '.2f')} | Cash-to-Debt: {_fmt(v['cash_to_debt'], '.2f')} | "
            f"Current Ratio: {_fmt(v['current_ratio'], '.2f')}\n"
            f"- Beneish M-Score: {_fmt(v['beneish'], '.2f')} (Manipulator Threshold > {BENEISH_MANIPULATION_THRESHOLD:.2f}, course-pdf-30 p.87)\n"
            f"- Sloan Accrual Ratio: {_fmt(v['sloan'], '.3f')}\n"
            f"- Non-GAAP EBITDA Add-Backs %: {_fmt(v['non_gaap'], '.1f', suffix='%')}\n"
            f"- Off-Balance-Sheet Debt / Leases: {_money(v['off_bs'], v['ccy'])}\n"
            f"- Patent Citations: {_fmt(v['patents'])} | Active Clinical Trials: {_fmt(v['trials'])}\n"
        )

        # 5. Discovered Auxiliary & On-Demand Researched Metrics
        if self.discovered_auxiliary_metrics:
            aux_lines = [
                f"- {item.metric_name}: {_raw(item)} [Source: {item.source_name}] - {item.derivation_notes or item.exact_citation_quote}"
                for item in self.discovered_auxiliary_metrics
            ]
            sections.append(
                f"=== ON-DEMAND DISCOVERED AUXILIARY METRICS ===\n" + "\n".join(aux_lines) + "\n"
            )

        # 6. The company's filing: its sections and material contracts
        if self.sec_filing_sections and not filing:
            sections.append(f"=== COMPANY FILING ({self.ticker}) ===\n"
                            "Not shown to this step: it judges the market and the industry from the measured "
                            "series above.")
        elif self.sec_filing_sections:
            sec = self.sec_filing_sections
            sec_lines = [
                # The header used to say "SEC FORM 10-K / 20-F" over a 40-F's
                # exhibits, a prospectus and a German annual report alike.
                f"=== COMPANY FILING: SECTIONS & MATERIAL CONTRACTS ({self.ticker}) ===\n"
                f"Filing source: {_text(sec.filing_provenance)}\n"
                # Which document, for which period, how old (SOURCING_PLAN.md
                # 1.3). Its URL names the company, so an anonymised run omits it.
                + sec.document_line(self.analysis_date, with_url=not self.anonymize),
            ]
            if sec.full_text:
                # THE WHOLE FILING (user decision 2026-10-12: "I don't want to
                # cap characters because info is lost then"). Every step used to
                # get the front of four parsed sections -- Item 1 and 1A cut to
                # 15,000 characters, Item 7 to 20,000, Item 15 to 10,000 -- which
                # kept 13 % of Lockheed's MD&A and, where sections are found by
                # content, handed Cameco an audit-committee charter as its risk
                # factors (SOURCING_PLAN.md Phase 0). The filing's own headings
                # say where each part is.
                # Between the markers, so the router can send it as the system
                # prompt every call about this company shares (prompt cache).
                # The current reports follow it there, each document whole.
                reports = sec.current_reports_text(self.analysis_date)
                sec_lines.append(f"[The filing's full text, uncut -- {len(sec.full_text):,} characters"
                                 + (f"; then the year's other filings below, {len(reports):,} characters" if reports else "")
                                 + "]" + FILING_TEXT_BEGIN + sec.document_text(self.analysis_date) + FILING_TEXT_END)
            else:
                # Neutral headings. They used to read "Co-Packer & Customer
                # Concentration", "Cash Burn Rate, Liquidity Runway & Backlog"
                # and "Offtake Pricing Formulas" -- the decisive facts of
                # particular case studies, printed above every company's text.
                # A section no filing supplied reads UNAVAILABLE, not blank.
                sec_lines += [
                    f"[Item 1: Business]\n{_text(sec.item_1_business)}",
                    f"[Item 1A: Risk Factors]\n{_text(sec.item_1a_risk_factors)}",
                    f"[Item 7: Management's Discussion and Analysis]\n{_text(sec.item_7_mda)}",
                    f"[Item 15: Exhibits and Material Contracts]\n{_text(sec.item_15_material_contracts)}",
                ]
                if sec.current_reports:
                    # No annual filing to put them after: the reports alone, still
                    # between the markers.
                    sec_lines.append("[The current reports, whole]" + FILING_TEXT_BEGIN
                                     + sec.document_text(self.analysis_date) + FILING_TEXT_END)
            # The current reports at a glance: what each one is about (an 8-K's
            # items), when, and how long before the date.
            if sec.current_reports:
                sec_lines.append(
                    f"[The year's other filings (Form 8-K, 6-K, 10-Q, proxy statement) from {sec.current_reports_from} "
                    f"to the analysis date: {len(sec.current_reports)}, oldest first -- each one's whole text is with "
                    f"the filing's]\n"
                    + "\n".join(f"- {r.summary_line(self.analysis_date)}" for r in sec.current_reports))
            elif sec.current_reports_provenance != "UNAVAILABLE":
                sec_lines.append(f"[The year's other filings (Form 8-K, 6-K, 10-Q, proxy statement)]: none filed from "
                                 f"{sec.current_reports_from} to the analysis date")
            elif sec.current_reports_note:
                sec_lines.append(f"[The year's other filings (Form 8-K, 6-K, 10-Q, proxy statement)]: UNAVAILABLE -- "
                                 f"{sec.current_reports_note}")
            if sec.form_4_insider_activity:
                sec_lines.append(f"[Form 4 Insider Transactions]\n" + "\n".join(f"- {i}" for i in sec.form_4_insider_activity))
            sections.append("\n\n".join(sec_lines))

        return "\n\n".join(sections)
