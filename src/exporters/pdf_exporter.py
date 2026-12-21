"""
PDF LaTeX Exporter Module: Publication-Ready Institutional Equity Research Reports.
Renders Florian Homm's 30-Factor Model evaluations into LaTeX PDFs matching official case study structures.
Features:
- Dedicated Executive Summary & Table of Contents (Inhaltsübersicht)
- Chapter 1: Disclaimer & Regulatory Framework
- Chapter 2: Company Introduction (Business Overview, Financial Profile, Asymmetric Setup)
- Chapter 3: The 10 Macro Factors (3.1 to 3.10 with official questions & inline charts)
- Chapter 4: The 10 Micro Factors (4.1 to 4.10 with official questions & financial schedules [T1]-[T7])
- Chapter 5: The 10 Verification Points (5.1 to 5.10 with Greenblatt Screen [T8])
- Chapter 6: Run Status, Coverage & Master Dataset Registry [T9]
- Single SHA-256 hash per [SX] primary dataset in Master Registry
- Interactive clickable hyperlinked navigation ([TX], [CHX], [SX], [CX], [PX])
- Framed containers around every chart and financial table
- Strict point-in-time chart date alignment
"""

import os
import re
import math
import shutil
import logging
import subprocess
import hashlib
import unicodedata
from typing import Dict, List, Optional, Any, Set, Tuple, TypeGuard

from ..schemas.report import Homm30FactorReport
from ..schemas.factor import FactorEvaluationObject, check_note
from ..integrity.validator import IntegrityValidator
from ..report_paths import reports_dir

logger = logging.getLogger(__name__)

# Master Primary Dataset Registry (8 Authoritative Point-in-Time Data Feeds)
DATASET_REGISTRY = {
    "S1": {
        "tag": "S1",
        "name": "SEC EDGAR Form 10-K Audited Financial Statements",
        "provider": "U.S. Securities and Exchange Commission",
        "scope": "Item 1, 1A, 7, 8, 15: Audited Income Statements, Balance Sheets, Cash Flows, Notes & Segment Disclosures.",
        "url_template": "https://www.sec.gov/edgar/searchedgar/companysearch",
    },
    "S2": {
        "tag": "S2",
        "name": "SEC EDGAR Form 4 Insider Ownership & Governance Logs",
        "provider": "U.S. Securities and Exchange Commission",
        "scope": "Table I & II: Insider Open-Market Transactions, Director Shareholdings, Option Grants & Proxy Filings.",
        "url_template": "https://www.sec.gov/edgar/searchedgar/companysearch",
    },
    "S3": {
        "tag": "S3",
        "name": "Yahoo Finance Market Pricing & Multiples Feed",
        "provider": "Yahoo! Finance Market Data Engine",
        "scope": "Point-in-Time Share Price, Historical P/E Bands, Sector ETF Returns, Beta, Short Interest & Implied Volatility.",
        "url_template": "https://finance.yahoo.com/quote/{clean_ticker}",
    },
    "S4": {
        "tag": "S4",
        "name": "FRED Macroeconomic Time-Series (St. Louis Fed)",
        "provider": "Federal Reserve Bank of St. Louis",
        "scope": "Real GDP Growth (GDPC1), Fed Funds Rate (FEDFUNDS), CPI Inflation (CPIAUCSL), 10Y-2Y Yield Spread (T10Y2Y).",
        "url_template": "https://fred.stlouisfed.org/series/T10Y2Y",
    },
    "S5": {
        "tag": "S5",
        "name": "World Bank Global Demographics & Sovereign Outlays",
        "provider": "The World Bank Open Data API",
        "scope": "Population Growth Rate (SP.POP.GROW), General Government Final Consumption Expenditure % of GDP (NE.CON.GOVT.ZS).",
        "url_template": "https://data.worldbank.org/indicator/SP.POP.GROW",
    },
    "S6": {
        "tag": "S6",
        "name": "Yale Shiller CAPE & S&P Benchmark Multiples",
        "provider": "Robert Shiller / Yale University Department of Economics",
        "scope": "Cyclically Adjusted Price-to-Earnings (CAPE), S&P 500 Historical Valuation Multiples & Equity Risk Premium.",
        "url_template": "http://www.econ.yale.edu/~shiller/data.htm",
    },
    "S8": {
        "tag": "S8",
        "name": "CBOE Volatility Index (^VIX)",
        "provider": "Chicago Board Options Exchange",
        "scope": "30-Day Implied Volatility of S&P 500 Index Options, Systemic Tail-Risk Pricing & Market Stress Index.",
        "url_template": "https://www.cboe.com/tradable_products/vix/",
    },
}

# His investment categories (course-pdf-32 S3-4), as Step 1 classifies them
# (src/schemas/archetype.py), with his name and an English gloss.
ARCHETYPE_CATEGORY_MAP: Dict[str, str] = {
    "ZINSSUBSTITUTE": "Zinssubstitut / Interest Substitute (Long)",
    "WACHSTUMSWERTE": "Wachstumswert / Growth Stock (Long)",
    "AVERAGE_GROWERS": "Average Grower (Long)",
    "OPTIONALITAET": "Optionalität / Optionality (Long)",
    "TYPISCHE_ZYKLIKER": "Typischer Zykliker / Typical Cyclical (Long)",
    "TURNAROUND": "Turnaround (Long)",
    "ASSET_PLAY": "Asset Play (Long)",
    "ROHSTOFFE_EDELMETALLE": "Edelmetalle & Rohstoffe / Precious Metals & Commodities (Long)",
    "WERTZERSTOERER": "Wertzerstörer / Value Destroyer (Short)",
    "PAIR_TRADES": "Pair Trade (Short)",
    "BETTING_ON_ZERO": "Betting on Zero (Short)",
    "VALUATION": "Valuation (Short)",
    "NEUTRAL_MARKET_PERFORMER": "No category fits (no direction)",
}

# Canonical Factor Metadata: English Titles and Authoritative Core Questions
FACTOR_CANONICAL_METADATA: Dict[str, Dict[str, str]] = {
    # Chapter 3: Part 1 Macro Factors (3.1 to 3.10)
    "Factor 1": {
        "num": "3.1",
        "title": "Current Market Environment & Industry Tailwinds/Headwinds",
        "canonical_question": "What is the current market environment and does the industry face secular tailwinds or headwinds?",
    },
    "Factor 2": {
        "num": "3.2",
        "title": "Relevant Market Demographics & Long-Term Demand Trajectory",
        "canonical_question": "What are the relevant market demographics and how do they impact long-term demand?",
    },
    "Factor 3": {
        "num": "3.3",
        "title": "Structural Capital & Liquidity Flows",
        "canonical_question": "Where is institutional capital currently flowing and where will liquidity migrate in the near term?",
    },
    "Factor 4": {
        "num": "3.4",
        "title": "Core Sector Correlations & Macro Sensitivities",
        "canonical_question": "What are the primary sector correlations and how do macro sensitivities impact the investment thesis?",
    },
    "Factor 5": {
        "num": "3.5",
        "title": "Macroeconomic Range & Benchmark Dynamics",
        "canonical_question": "What are the key macroeconomic valuation bands and how do interest rate/yield dynamics transmit to the industry?",
    },
    "Factor 6": {
        "num": "3.6",
        "title": "Industry Core Success Factors & Moat Stability",
        "canonical_question": "What are the foundational competitive success factors of the industry and how durable is the corporate moat?",
    },
    "Factor 7": {
        "num": "3.7",
        "title": "Top-Down Macro Risk-Reward Ratio (CRV)",
        "canonical_question": "What is the top-down asymmetric Risk-Reward Ratio (CRV) based on structural macroeconomic drivers?",
    },
    "Factor 8": {
        "num": "3.8",
        "title": "Structural Secular Trends & Reversals",
        "canonical_question": "What is the prevailing secular macroeconomic regime and how does it translate to operational performance?",
    },
    "Factor 9": {
        "num": "3.9",
        "title": "Government Intervention, Subsidies & Regulatory Burden",
        "canonical_question": "How extensive is state intervention, subsidies, or regulatory burden and does it create net positive or negative externalities?",
    },
    "Factor 10": {
        "num": "3.10",
        "title": "Ideological Objectives, Governance Efficiency & Sovereign Health",
        "canonical_question": "How do geopolitical/ideological mandates affect regional economics and how efficiently does regional governance operate?",
    },
    # Chapter 4: Part 2 Micro Factors (4.1 to 4.10)
    "Factor 11": {
        "num": "4.1",
        "title": "Peer Group Relative Valuation & Multiples",
        "canonical_question": "Relative valuation benchmarking against peer group median multiples (trailing P/E, EV/EBITDA, P/S).",
    },
    "Factor 12": {
        "num": "4.2",
        "title": "Value Creation, Preservation or Destruction (ROIC vs. WACC)",
        "canonical_question": "Economic value creation versus value destruction spread (ROIC % minus WACC % spread hurdle).",
    },
    "Factor 13": {
        "num": "4.3",
        "title": "Company Pricing Power & Moat Resilience",
        "canonical_question": "Pricing power, gross margin durability, and structural competitive barriers to entry.",
    },
    "Factor 14": {
        "num": "4.4",
        "title": "Price-Earnings-to-Growth (PEG) Valuation Opportunities",
        "canonical_question": "Price-to-Earnings Growth (PEG) ratio and asymmetric undervaluation opportunities.",
    },
    "Factor 15": {
        "num": "4.5",
        "title": "Net Present Value (NPV), DCF & Sum-of-the-Parts (SOTP) Valuation",
        "canonical_question": "Discounted cash flow (2-Stage DCF NPV) and Sum-of-the-Parts (SOTP) intrinsic equity valuation.",
    },
    "Factor 16": {
        "num": "4.6",
        "title": "Catalysts & Event Triggers",
        "canonical_question": "Identified operational, financial, or regulatory catalysts driving near-term thesis realization.",
    },
    "Factor 17": {
        "num": "4.7",
        "title": "Long or Short the Whole Company?",
        "canonical_question": "Would you be comfortable owning the whole company if the market closed for 10 years? Real multi-decade durability, cash-flow predictability, and margin of safety (Altman Z-Score kept only as a small engineering-addition adjustment, not the driver).",
    },
    "Factor 18": {
        "num": "4.8",
        "title": "Downside Protection & Hedging Opportunities",
        "canonical_question": "Hedging mechanisms, derivative structures, and asymmetric downside protection opportunities.",
    },
    "Factor 19": {
        "num": "4.9",
        "title": "Forensic Accounting Quality, Insider Transactions & Corporate Governance",
        "canonical_question": "Earnings quality, SEC Form 4 insider transactions, and forensic accounting audit (Beneish M-Score).",
    },
    "Factor 20": {
        "num": "4.10",
        "title": "Margin Squeeze & Margin Expansion Trends",
        "canonical_question": "Structural input cost dynamics: margin squeeze vulnerability versus margin expansion tailwinds.",
    },
    # Chapter 5: Part 3 Verification Points (5.1 to 5.10)
    "Point 21": {
        "num": "5.1",
        "title": "Bottom-Up Risk-Reward Ratio (CRV)",
        "canonical_question": "Bottom-up asymmetric Risk-Reward Ratio (CRV >= 3.0:1 hurdle calibration).",
    },
    "Factor 21": {
        "num": "5.1",
        "title": "Bottom-Up Risk-Reward Ratio (CRV)",
        "canonical_question": "Bottom-up asymmetric Risk-Reward Ratio (CRV >= 3.0:1 hurdle calibration).",
    },
    "Point 22": {
        "num": "5.2",
        "title": "Thesis Realization Probability & Scenario Analysis",
        "canonical_question": "Downside scenario modeling, maximum loss exposure, and tail-risk protection.",
    },
    "Factor 22": {
        "num": "5.2",
        "title": "Thesis Realization Probability & Scenario Analysis",
        "canonical_question": "Downside scenario modeling, maximum loss exposure, and tail-risk protection.",
    },
    "Point 23": {
        "num": "5.3",
        "title": "Algorithmic Screening & Joel Greenblatt Magic Formula Validation",
        "canonical_question": "Quantitative screener validation via Joel Greenblatt Magic Formula ranking (ROC + Earnings Yield).",
    },
    "Factor 23": {
        "num": "5.3",
        "title": "Algorithmic Screening & Joel Greenblatt Magic Formula Validation",
        "canonical_question": "Quantitative screener validation via Joel Greenblatt Magic Formula ranking (ROC + Earnings Yield).",
    },
    "Point 24": {
        "num": "5.4",
        "title": "Investment Horizon, Catalyst Timeframe & Strategy Fit",
        "canonical_question": "Investment time horizon alignment, catalyst duration, and portfolio mandate fit.",
    },
    "Factor 24": {
        "num": "5.4",
        "title": "Investment Horizon, Catalyst Timeframe & Strategy Fit",
        "canonical_question": "Investment time horizon alignment, catalyst duration, and portfolio mandate fit.",
    },
    "Point 25": {
        "num": "5.5",
        "title": "Great Company / Bad Investment Dilemma Verification",
        "canonical_question": "Audit for Great Company / Bad Investment (overvalued) or Bad Company / Bad Short dynamics.",
    },
    "Factor 25": {
        "num": "5.5",
        "title": "Great Company / Bad Investment Dilemma Verification",
        "canonical_question": "Audit for Great Company / Bad Investment (overvalued) or Bad Company / Bad Short dynamics.",
    },
    "Point 26": {
        "num": "5.6",
        "title": "Market Consensus & Pricing Expectation Audit",
        "canonical_question": "Discounted market consensus expectations versus differentiated reality disconnect.",
    },
    "Factor 26": {
        "num": "5.6",
        "title": "Market Consensus & Pricing Expectation Audit",
        "canonical_question": "Discounted market consensus expectations versus differentiated reality disconnect.",
    },
    "Point 27": {
        "num": "5.7",
        "title": "Cognitive, Confirmation & Behavioral Bias Audit",
        "canonical_question": "Audit for cognitive, emotional, and confirmation biases in thesis construction.",
    },
    "Factor 27": {
        "num": "5.7",
        "title": "Cognitive, Confirmation & Behavioral Bias Audit",
        "canonical_question": "Audit for cognitive, emotional, and confirmation biases in thesis construction.",
    },
    "Point 28": {
        "num": "5.8",
        "title": "Alpha Generation Probability & Edge Durability",
        "canonical_question": "Alpha generation potential, structural edge, and durability of competitive differentiation.",
    },
    "Factor 28": {
        "num": "5.8",
        "title": "Alpha Generation Probability & Edge Durability",
        "canonical_question": "Alpha generation potential, structural edge, and durability of competitive differentiation.",
    },
    "Point 29": {
        "num": "5.9",
        "title": "Legal Information Advantage & Mosaic Theory Verification",
        "canonical_question": "Legal information advantage verification and Mosaic Theory compliance audit.",
    },
    "Factor 29": {
        "num": "5.9",
        "title": "Legal Information Advantage & Mosaic Theory Verification",
        "canonical_question": "Legal information advantage verification and Mosaic Theory compliance audit.",
    },
    "Point 30": {
        "num": "5.10",
        "title": "Portfolio Allocation & Risk Sizing Integration",
        "canonical_question": "Portfolio risk sizing, position weighting, and capital allocation integration.",
    },
    "Factor 30": {
        "num": "5.10",
        "title": "Portfolio Allocation & Risk Sizing Integration",
        "canonical_question": "Portfolio risk sizing, position weighting, and capital allocation integration.",
    },
}


# A value that was not measured prints as the absence it is -- never as a
# number. Several fields are None when unmeasured, and the valuation engines
# leave 0.0 in a per-share or price field they could not compute (the DCF does
# so when the share count is unknown), so prices, per-share values and share
# counts print only when positive. NA_CELL is the same word for narrow cells.
NA = "UNAVAILABLE"
NA_CELL = "n/a"


def _is_num(value: Any) -> TypeGuard[float]:
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value))


def _fmt(value: Any, spec: str, prefix: str = "", suffix: str = "", na: str = NA) -> str:
    """`value` formatted with `spec`, or `na` when it is not a real number."""
    return f"{prefix}{value:{spec}}{suffix}" if _is_num(value) else na


def _positive(value: Any) -> Optional[float]:
    """The value when it is a real positive number; None otherwise (see above)."""
    return float(value) if _is_num(value) and value > 0 else None


def _ccy_tex(currency: Optional[str]) -> str:
    """The currency code written before an amount ("USD~"). Every amount used
    to be printed with "\\$" whatever currency it was in."""
    return f"{currency}~" if currency else "(currency not stated)~"


def _price(value: Any, currency: Optional[str], na: str = NA) -> str:
    return _fmt(_positive(value), ",.2f", prefix=_ccy_tex(currency), na=na)


def _money(value: Any, currency: Optional[str], spec: str = ",.0f", suffix: str = "", na: str = NA) -> str:
    return _fmt(value, spec, prefix=_ccy_tex(currency), suffix=suffix, na=na)


def _pct(value: Any, spec: str = ".1f", na: str = NA) -> str:
    return _fmt(value, spec, suffix="\\%", na=na)


def _multiple(value: Any) -> str:
    """A valuation multiple cell: n/a when missing, n/m (not meaningful) when
    measured but zero or negative -- a loss-maker's P/E is a fact, not a gap."""
    if not _is_num(value):
        return NA_CELL
    return f"{value:.1f}x" if value > 0 else "n/m"


def _target_fields(ap: Any, currency: Optional[str]) -> Tuple[str, str, str, str]:
    """(target, stop, CRV, target source) for the cover and thesis.

    With no real target price (target_price_source UNAVAILABLE) target, stop
    and CRV are None and all three print as UNAVAILABLE.
    """
    if ap is None or not ap.target_price_source or ap.target_price_source == "UNAVAILABLE":
        return NA, NA, NA, NA
    return (_price(ap.target_price, currency), _price(ap.stop_loss_price, currency),
            _fmt(ap.crv_ratio, ".1f", suffix=" : 1"), ap.target_price_source)


def _enterprise_value(report: Any) -> Optional[float]:
    """Enterprise value as reported, else market cap + debt - cash when all three
    were measured. None without a real market cap: an EV assembled from debt and
    cash with the missing market cap read as 0 (what the export used to print)
    is not an enterprise value."""
    if _positive(report.market_cap) is None:
        return None
    reported = _positive(report.enterprise_value)
    if reported is not None:
        return reported
    if _is_num(report.total_debt) and _is_num(report.cash_and_equivalents):
        return report.market_cap + report.total_debt - report.cash_and_equivalents
    return None


def _payload_file_hashes(artifact_dir: Optional[str]) -> List[Tuple[str, str]]:
    """(file name, SHA-256 of its bytes) for each JSON payload in the audit
    bundle's fetched_api_data directory; empty when there is none."""
    if not artifact_dir or not os.path.isdir(artifact_dir):
        return []
    out = []
    for fname in sorted(os.listdir(artifact_dir)):
        fpath = os.path.join(artifact_dir, fname)
        if fname.endswith(".json") and os.path.isfile(fpath):
            with open(fpath, "rb") as fh:
                out.append((fname, hashlib.sha256(fh.read()).hexdigest()))
    return out


def _audit_status(report: Any) -> str:
    """The pipeline's real audit-trace check (quotes against their SHA-256
    hashes, calculations re-evaluated from their AST), as PASSED or FAILED."""
    return "PASSED" if report.audit_trace_valid else "FAILED"


def sanitize_latex(text: Any) -> str:
    """Escapes special LaTeX characters to guarantee error-free compilation."""
    if text is None:
        return NA
    s = str(text)
    replacements = [
        ("\\", r"\textbackslash{}"),
        ("&", r"\&"),
        ("%", r"\%"),
        ("$", r"\$"),
        ("#", r"\#"),
        ("_", r"\_"),
        ("{", r"\{"),
        ("}", r"\}"),
        ("~", r"\textasciitilde{}"),
        ("^", r"\textasciicircum{}"),
        (">=", r"$\ge$"),
        ("<=", r"$\le$"),
        (">", r"$>$"),
        ("<", r"$<$"),
        ("“", "''"),
        ("”", "''"),
        ("„", ",,"),
        ("‘", "'"),
        ("’", "'"),
        ("—", "---"),
        ("–", "--"),
        ("…", r"\dots{}"),
        ("≥", r"$\ge$"),
        ("≤", r"$\le$"),
        ("±", r"$\pm$"),
        ("•", r"$\bullet$"),
        ("·", r"$\cdot$"),
    ]
    for old, new in replacements:
        s = s.replace(old, new)
    for old, new in _LATEX_SYMBOLS.items():
        s = s.replace(old, new)
    # Any other math symbol, other symbol or Greek letter pdflatex's utf8 input
    # has no definition for is written by its Unicode name rather than left to
    # stop the run with "Unicode character ... not set up for use with LaTeX".
    return "".join(f"[{unicodedata.name(ch, 'symbol').lower()}]" if _unset_for_pdflatex(ch) else ch for ch in s)


# The characters the steps' text uses that pdflatex's utf8 input does not set
# up (2026-10-16). Past report logs held "Unicode character - (U+2212) not set
# up for use with LaTeX" 34 times, the approximately-equal sign 11 times and
# sigma 8 times. In nonstopmode pdflatex drops the character and carries on, so
# the PDF printed "-3.2%" as "3.2%". Math mode has a command for each.
_LATEX_SYMBOLS = {
    "−": r"$-$", "≈": r"$\approx$", "≠": r"$\neq$", "×": r"$\times$",
    "÷": r"$\div$", "→": r"$\rightarrow$", "←": r"$\leftarrow$", "↑": r"$\uparrow$",
    "↓": r"$\downarrow$", "∞": r"$\infty$", "√": r"$\surd$", "∑": r"$\sum$",
    "∆": r"$\Delta$", "Δ": r"$\Delta$", "Σ": r"$\Sigma$", "α": r"$\alpha$",
    "β": r"$\beta$", "γ": r"$\gamma$", "δ": r"$\delta$", "ε": r"$\epsilon$",
    "θ": r"$\theta$", "λ": r"$\lambda$", "μ": r"$\mu$", "π": r"$\pi$",
    "ρ": r"$\rho$", "σ": r"$\sigma$", "τ": r"$\tau$", "φ": r"$\phi$",
    "ω": r"$\omega$",
}


def _unset_for_pdflatex(ch: str) -> bool:
    """A character above Latin-1 that is a math or other symbol, or Greek --
    the classes pdflatex's utf8 input leaves undefined. Latin letters with
    accents (names) are set up, and are left alone."""
    code = ord(ch)
    return code > 0xFF and (unicodedata.category(ch) in ("Sm", "So") or 0x370 <= code <= 0x3FF)


def sanitize_url_for_latex(url: str) -> str:
    """Sanitize URL characters for LaTeX hyperref commands."""
    if not url:
        return ""
    return url.replace("&", "%26").replace("#", "%23")


def get_dataset_tag_for_source(source_doc: str, quote_text: str = "") -> Optional[str]:
    """Deterministically map citations to primary dataset tags S1 through S8.

    None when neither the source name nor the quote identifies a dataset. This
    used to end in `return "S1"`, crediting every unidentified citation to the
    audited 10-K."""
    doc_lower = (source_doc or "").lower()
    q_lower = (quote_text or "").lower()

    if any(k in doc_lower for k in ["sec edgar", "10-k", "10-q", "annual report", "audited", "balance sheet", "income statement", "cash flow statement"]):
        if any(k in doc_lower for k in ["form 4", "insider", "ownership log", "proxy", "table i", "table ii"]):
            return "S2"
        return "S1"

    if any(k in doc_lower for k in ["form 4", "insider", "beneficial ownership"]):
        return "S2"

    if any(k in doc_lower for k in ["fred", "federal reserve", "st. louis", "gdpc1", "fedfunds", "cpiaucsl", "t10y2y", "prawindexm"]):
        return "S4"

    if any(k in doc_lower for k in ["world bank", "demographics", "sp.pop.grow", "government expenditure", "ne.con.govt"]):
        return "S5"

    if any(k in doc_lower for k in ["shiller", "cape", "yale", "s&p benchmark multiples"]):
        return "S6"

    if any(k in doc_lower for k in ["vix", "cboe", "volatility index"]):
        return "S8"

    if any(k in doc_lower for k in ["yahoo", "pricing feed", "market cap", "etf", "beta", "short interest", "options implied volatility", "peer median"]):
        return "S3"

    # Secondary text pattern inference
    if any(k in q_lower for k in ["roic", "wacc", "working capital", "retained earnings", "gross margin", "operating margin", "backlog"]):
        return "S1"
    if any(k in q_lower for k in ["insider", "officer", "shares sold", "shares bought"]):
        return "S2"
    if any(k in q_lower for k in ["gdp", "cpi", "fed funds", "treasury", "yield curve"]):
        return "S4"
    if any(k in q_lower for k in ["vix", "tail risk"]):
        return "S8"

    return None


def clean_premise_text(raw_premise: str) -> str:
    """Strip redundant prefixes like 'Premise 1 (Macro):', '[P13]', etc."""
    s = str(raw_premise).strip()
    s = re.sub(r"^\[P\d+\]\s*", "", s, flags=re.IGNORECASE)
    s = re.sub(r"^Premise\s+\d+\s*\([^)]*\)\s*:\s*", "", s, flags=re.IGNORECASE)
    s = re.sub(r"^Premise\s+\d+\s*:\s*", "", s, flags=re.IGNORECASE)
    s = re.sub(r"^Premise\s*:\s*", "", s, flags=re.IGNORECASE)
    if s.startswith("{") and "thought" in s:
        m = re.search(r"['\"]thought['\"]\s*:\s*['\"]([^'\"]+)['\"]", s)
        if m:
            s = m.group(1)
    return s.strip()


def format_clickable_link(tag: str) -> str:
    """Format an individual tag [T1], [CH1], [S1], [C1], [P1] as a clickable hyperlinked LaTeX badge."""
    tag_clean = tag.strip("[] ")
    if tag_clean.startswith("T"):
        target_name = f"tbl:{tag_clean}"
    elif tag_clean.startswith("CH"):
        target_name = f"chart:{tag_clean}"
    elif tag_clean.startswith("S"):
        target_name = f"ds:{tag_clean}"
    elif tag_clean.startswith("C"):
        target_name = f"calc:{tag_clean}"
    elif tag_clean.startswith("P"):
        target_name = f"premise:{tag_clean}"
    else:
        target_name = tag_clean

    return f"\\hyperlink{{{target_name}}}{{\\textcolor{{NavyBlue}}{{\\textbf{{[{tag_clean}]}}}}}}"


def format_clickable_badge(links: List[str]) -> str:
    """Format a list of tags as clickable badges."""
    if not links:
        return ""
    unique = []
    for lk in links:
        if lk and lk not in unique:
            unique.append(lk)
    formatted = [format_clickable_link(lk) for lk in unique]
    return r"\quad " + ", ".join(formatted)


def determine_premise_dataset_links(
    clean_p: str,
    local_p_idx: int,
    citations: List[Any],
    calculations: List[Any],
    calc_start_idx: int,
    factor_id: str = "",
    report: Optional[Any] = None,
    explicit_table_ids: Optional[List[str]] = None,
    explicit_chart_ids: Optional[List[str]] = None,
) -> str:
    """Determine table tags [TX], chart tags [CHX], dataset tags [SX], and calculation tags [CX] for a premise."""
    p_lower = clean_p.lower()

    # 1. Match Institutional Financial Schedule / Table Tags [T1]..[T8]
    tbl_links = list(explicit_table_ids or [])
    if factor_id == "Factor 11" and report and getattr(report, "peer_benchmarking_matrix", None):
        if "T1" not in tbl_links:
            tbl_links.append("T1")
    elif factor_id == "Factor 15" and report:
        if ("sotp" in p_lower or "segment" in p_lower or "division" in p_lower) and getattr(report, "sotp_valuation_result", None):
            if "T4" not in tbl_links:
                tbl_links.append("T4")
        elif ("reserve" in p_lower or "mineral" in p_lower or "nav" in p_lower or "in-ground" in p_lower) and getattr(report, "commodity_reserve_nav_result", None):
            if "T5" not in tbl_links:
                tbl_links.append("T5")
        elif ("sensitivity" in p_lower or "wacc" in p_lower or "terminal growth" in p_lower) and getattr(report, "dcf_valuation_result", None):
            if "T3" not in tbl_links:
                tbl_links.append("T3")
        elif getattr(report, "dcf_valuation_result", None):
            if "T2" not in tbl_links:
                tbl_links.append("T2")
    elif factor_id == "Factor 17" and report and getattr(report, "cash_burn_runway_result", None):
        cb = report.cash_burn_runway_result
        if cb and cb.is_liquidity_distressed:
            if "T6" not in tbl_links:
                tbl_links.append("T6")
    elif factor_id in ("Factor 17", "Factor 18") and report and getattr(report, "ma_arbitrage_result", None):
        if any(k in p_lower for k in ["m&a", "arbitrage", "acquisition", "bolt-on", "reinvest"]):
            if "T7" not in tbl_links:
                tbl_links.append("T7")
    elif factor_id in ("Point 23", "Factor 23") and report and getattr(report, "greenblatt_screen_result", None):
        if any(k in p_lower for k in ["greenblatt", "magic formula", "earnings yield", "return on capital", "roc"]):
            if "T8" not in tbl_links:
                tbl_links.append("T8")

    # 2. Match Vector Chart Tags [CH1]..[CH5] -- only for a chart that was
    # actually drawn. A chart without real data is not drawn (its path is
    # empty), and a badge to it would point at nothing.
    ch_links = list(explicit_chart_ids or [])
    if report and getattr(report, "generated_chart_paths", None):
        c_paths = [c for c, path in report.generated_chart_paths.items() if path and os.path.exists(path)]
        if factor_id in ("Factor 2", "Factor 5") and any("macro_yield_curve" in c for c in c_paths):
            if "CH1" not in ch_links:
                ch_links.append("CH1")
        elif factor_id == "Factor 12" and any("roic_wacc_spread" in c for c in c_paths):
            if "CH2" not in ch_links:
                ch_links.append("CH2")
        elif factor_id == "Factor 15" and ("sotp" in p_lower or "segment" in p_lower) and any("sotp_breakdown" in c for c in c_paths):
            if "CH3" not in ch_links:
                ch_links.append("CH3")
        elif factor_id in ("Factor 18", "Factor 20") and any(k in p_lower for k in ["buyback", "repurchase", "share count", "dividend"]) and any("buyback_dividends" in c for c in c_paths):
            if "CH4" not in ch_links:
                ch_links.append("CH4")
        elif factor_id in ("Factor 19", "Point 23", "Factor 23") and any(k in p_lower for k in ["insider", "form 4", "transaction", "ownership"]) and any("insider_trades" in c for c in c_paths):
            if "CH5" not in ch_links:
                ch_links.append("CH5")

    # 3. Match specific datasets [S1]..[S8]; a citation no dataset can be
    # identified for gets no tag.
    ds_links = []
    for local_c_idx, g in enumerate(citations):
        raw_doc = getattr(g, "source_doc", "") or getattr(g, "source_name", "")
        raw_quote = getattr(g, "exact_verbatim_quote", "") or getattr(g, "exact_quote_1_1", "")
        ds_tag = get_dataset_tag_for_source(raw_doc, raw_quote)
        if ds_tag is None:
            continue

        q_lower = raw_quote.lower()
        numbers = re.findall(r"\d+\.?\d*", q_lower)
        matched_num = any(num in p_lower for num in numbers if len(num) >= 2)
        
        key_terms = [
            "gdp", "beta", "p/e", "pe", "roic", "wacc", "cfroi", "margin", "z-score", "m-score",
            "vix", "cpi", "backlog", "sloan", "greenblatt", "etf", "yield curve", "debt", "cape", "price"
        ]
        matched_term = any(term in p_lower and term in q_lower for term in key_terms)
        
        if matched_num or matched_term:
            if ds_tag not in ds_links:
                ds_links.append(ds_tag)
        elif (local_p_idx - 1) == local_c_idx:
            if ds_tag not in ds_links:
                ds_links.append(ds_tag)

    if not ds_links and citations:
        raw_doc = getattr(citations[0], "source_doc", "") or getattr(citations[0], "source_name", "")
        first_tag = get_dataset_tag_for_source(raw_doc)
        ds_links = [first_tag] if first_tag else []

    # 4. Match calculations [C1]..[C25]
    c_links = []
    for local_calc_idx, calc in enumerate(calculations):
        global_calc_idx = calc_start_idx + local_calc_idx
        calc_tag = f"C{global_calc_idx}"
        res_str = str(calc.calculated_output) if calc.calculated_output is not None else None
        if (res_str is not None and res_str in clean_p) or any(str(inp.raw_numerical_value) in clean_p for inp in calc.inputs):
            if calc_tag not in c_links:
                c_links.append(calc_tag)

    # Clean duplicates while preserving order: [T], [CH], [S], [C]
    all_links = []
    for item in tbl_links + ch_links + ds_links + c_links:
        if item not in all_links:
            all_links.append(item)

    return format_clickable_badge(all_links)


class LaTeXPDFExporter:
    """Exports Homm30FactorReport objects into comprehensive multi-chapter LaTeX PDF research dossiers."""

    def __init__(self, pdflatex_cmd: Optional[str] = None):
        self.pdflatex_cmd = pdflatex_cmd or self._find_pdflatex()

    def _find_pdflatex(self) -> str:
        """Find local pdflatex executable path."""
        candidates = [
            "/Library/TeX/texbin/pdflatex",
            "/usr/local/bin/pdflatex",
            "/usr/bin/pdflatex",
            "pdflatex",
        ]
        for cmd in candidates:
            try:
                res = subprocess.run([cmd, "--version"], capture_output=True, text=True)
                if res.returncode == 0:
                    return cmd
            except Exception:  # FileNotFoundError included: not on this path
                pass
        return "pdflatex"

    def generate_latex_source(self, report: Homm30FactorReport, artifact_dir: Optional[str] = None) -> str:
        """Construct full LaTeX document source code matching the Florian Homm case study dossiers."""
        # No overall verdict and no grades (user decision 2026-10-15: the
        # engine is the analysis alone). The cover says whether every step was
        # written.
        theme_color = "SlateBlue"
        if report.run_status == "INCOMPLETE":
            _cover_text = ("This run is incomplete: the qualitative layer could not author all of it. "
                           + " | ".join(report.incomplete_reasons))
        else:
            _cover_text = "Every step of the analysis was written; the chapters below are the result."

        _hdr_ccy = sanitize_latex(report.trading_currency or "currency not stated")
        def format_usd_stat(val: Optional[float]) -> str:
            # "-" used to stand for a missing value here, which in a financial
            # table reads as zero. Amounts are in the listing's trading
            # currency (statements converted by the data layer), not "$".
            if not _is_num(val):
                return NA
            c = _ccy_tex(report.trading_currency)
            if abs(val) >= 1e9:
                return f"{c}{val / 1e9:,.2f}B"
            elif abs(val) >= 1e6:
                return f"{c}{val / 1e6:,.1f}M"
            elif abs(val) >= 1e3:
                return f"{c}{val / 1e3:,.1f}k"
            return f"{c}{val:,.2f}"

        # The thesis the points verified (Factor 15's central scenario) where it
        # differs from Step 1's (2026-10-18).
        tgt_str, stop_str, crv_str, tgt_src = _target_fields(report.verified_thesis or report.archetype_profile,
                                                             report.trading_currency)
        effective_ev = _enterprise_value(report)

        # Clean display name to avoid duplicated (TICKER) in title
        if report.company_name and f"({report.ticker})" in report.company_name:
            display_company_name = report.company_name
        else:
            display_company_name = f"{report.company_name or NA} ({report.ticker})"

        tex = [
            r"\documentclass[10pt,a4paper]{article}",
            r"\usepackage[utf8]{inputenc}",
            r"\usepackage[margin=1.3cm,top=1.5cm,bottom=1.5cm]{geometry}",
            r"\usepackage{url}",
            r"\def\UrlBreaks{\do\/\do\-\do\.\do\_}",
            r"\usepackage{amsmath}",  # \implies in the schedule boxes
            r"\usepackage{xcolor}",
            r"\usepackage{graphicx}",
            r"\usepackage{booktabs}",
            r"\usepackage{tabularx}",
            r"\usepackage{longtable}",
            r"\usepackage{array}",
            r"\usepackage{fancyhdr}",
            r"\usepackage{hyperref}",
            r"\usepackage{enumitem}",
            r"\setlist{nosep,leftmargin=1.5em}",
            r"\newcolumntype{L}{>{\raggedright\arraybackslash}X}",
            r"\newcolumntype{R}{>{\raggedleft\arraybackslash}X}",
            r"\newcolumntype{C}{>{\centering\arraybackslash}X}",
            r"\definecolor{NavyBlue}{HTML}{0B192C}",
            r"\definecolor{DarkSlate}{HTML}{1E201E}",
            r"\definecolor{AccentBlue}{HTML}{1E3E62}",
            r"\definecolor{EmeraldGreen}{HTML}{1B5E20}",
            r"\definecolor{ForestGreen}{HTML}{2E7D32}",
            r"\definecolor{CrimsonRed}{HTML}{B71C1C}",
            r"\definecolor{GoldAccent}{HTML}{E65100}",
            r"\definecolor{SlateBlue}{HTML}{455A64}",
            r"\definecolor{LightBg}{HTML}{F8FAFC}",
            r"\definecolor{CardBorder}{HTML}{CFD8DC}",
            r"\definecolor{BadgeBg}{HTML}{EAEFF5}",
            r"\hypersetup{colorlinks=true,linkcolor=NavyBlue,citecolor=NavyBlue,urlcolor=NavyBlue}",
            r"\renewcommand{\contentsname}{Table of Contents \ / \ Inhalts\"ubersicht}",
            r"\pagestyle{fancy}",
            r"\fancyhf{}",
            f"\\lhead{{\\small \\textbf{{FLORIAN HOMM 30-FACTOR REPORT: {sanitize_latex(report.ticker)}}} (Share Price: \\textbf{{{_price(report.current_share_price, report.trading_currency)}}} as of {sanitize_latex(report.analysis_date)})}}",
            f"\\rhead{{\\small Sector: {sanitize_latex(report.sector)} | Run: \\textbf{{{sanitize_latex(report.run_status)}}}}}",
            r"\cfoot{\small Page \thepage}",
            r"\renewcommand{\headrulewidth}{0.4pt}",
            r"\begin{document}",
            r"\sloppy",
            
            # =========================================================================
            # PAGE 1: DEDICATED INSTITUTIONAL COVER PAGE
            # =========================================================================
            r"\thispagestyle{empty}",
            r"\setlength{\fboxsep}{10pt}",
            # Top Brand Bar
            f"\\colorbox{{NavyBlue}}{{\\parbox{{\\dimexpr\\linewidth-2\\fboxsep\\relax}}{{\\color{{white}}\\normalsize \\textbf{{TOTAL RETURN CAPITAL MANAGEMENT AG}} \\hfill \\small Point-in-Time Date: \\textbf{{{sanitize_latex(report.analysis_date)}}}\\\\[3pt]\\small \\textbf{{FLORIAN HOMM 30-STEP ANALYSIS}} \\enspace $\\vert$ \\enspace \\textit{{Institutional Equity Research Dossier}}}}}}",
            r"\vspace{4mm}",
            
            # Main Company Header Block
            f"{{\\raggedright\\sloppy",
            f"\\Huge \\textbf{{{sanitize_latex(display_company_name)}}}\\\\[4pt]",
            # Was a literal "100% VERIFIED (SHA-256 & AST)" on every report,
            # whatever the pipeline's audit check had found.
            f"\\large \\textbf{{Ticker: {sanitize_latex(report.ticker)}}} \\quad $\\vert$ \\quad \\textbf{{Sector:}} {sanitize_latex(report.sector)} \\quad $\\vert$ \\quad \\textbf{{Audit Trace Check:}} \\textcolor{{{'EmeraldGreen' if report.audit_trace_valid else 'CrimsonRed'}}}{{\\textbf{{{_audit_status(report)}}}}}\\\\",
            f"}}",
            r"\vspace{3mm}",
            
            # Hero Decision & Score Card
            r"\setlength{\fboxsep}{8pt}",
            r"\setlength{\fboxrule}{1.5pt}",
            f"\\fcolorbox{{{theme_color}}}{{LightBg}}{{\\parbox{{\\dimexpr\\linewidth-2\\fboxsep-2\\fboxrule\\relax}}{{%",
            r"\begin{tabularx}{\linewidth}{@{}p{5.5cm}p{4.2cm}L@{}}",
            f"\\colorbox{{{theme_color}}}{{\\color{{white}}\\large \\textbf{{ RUN: {sanitize_latex(report.run_status)} }}}} & "
            f"\\multicolumn{{2}}{{L}}{{\\footnotesize {sanitize_latex(_cover_text)}"
            + "}\\\\",
            r"\end{tabularx}",
            r"}}",
            r"\vspace{3mm}",
            
            # 4-Metric Key Trading Matrix (2x2 / 4-Col Grid)
            r"\setlength{\fboxsep}{6pt}",
            r"\setlength{\fboxrule}{0.8pt}",
            r"\fcolorbox{CardBorder}{LightBg}{\parbox{\dimexpr\linewidth-2\fboxsep-2\fboxrule\relax}{%",
            r"\begin{tabularx}{\linewidth}{@{}CCCC@{}}",
            # These four printed $0.00, $0.00 and "3.0 : 1" (exactly the hurdle)
            # with no archetype profile, and the classifier's placeholder
            # target = stop = price, CRV 1.0 when no real target existed.
            r"\textbf{Analyzed Share Price} & \textbf{Conservative Target Price} & \textbf{Structural Stop-Loss} & \textbf{Risk-Reward Ratio (CRV)} \\",
            f"\\Large \\textbf{{{_price(report.current_share_price, report.trading_currency)}}} & "
            f"\\Large \\textbf{{{tgt_str}}} & "
            f"\\Large \\textbf{{{stop_str}}} & "
            f"\\Large \\textbf{{{crv_str}}} \\\\",
            f"\\footnotesize Point-in-Time Market Price & \\footnotesize Target source: {sanitize_latex(tgt_src)} & \\footnotesize ATR or percentage-floor stop (which one is not recorded) & \\footnotesize Strict Hurdle $\\ge$ 3.0:1 \\\\",
            r"\end{tabularx}",
            r"}}",
            r"\vspace{3mm}",
        ]

        # Archetype, Lifecycle & Setup Card
        if report.archetype_profile:
            ap = report.archetype_profile
            cat_label = ARCHETYPE_CATEGORY_MAP.get(ap.archetype, ap.archetype)
            tex.extend([
                r"\setlength{\fboxsep}{7pt}",
                r"\setlength{\fboxrule}{0.8pt}",
                r"\fcolorbox{CardBorder}{BadgeBg}{\parbox{\dimexpr\linewidth-2\fboxsep-2\fboxrule\relax}{%",
                r"\begin{tabularx}{\linewidth}{@{}p{3.8cm}L@{}}",
                f"\\textbf{{Investment Category:}} & \\textbf{{{sanitize_latex(cat_label)}}} (\\texttt{{{sanitize_latex(ap.archetype)}}}) \\\\",
                f"\\textbf{{Corporate Lifecycle:}} & \\texttt{{{sanitize_latex(ap.corporate_lifecycle_phase)}}} (Florian Homm 5-Phase Model) \\\\",
            ])
            if getattr(ap, "discovered_catalysts", None):
                cats_bullets = r" \enspace $\bullet$ \enspace ".join([sanitize_latex(c) for c in ap.discovered_catalysts[:3]])
                tex.append(f"\\textbf{{Key Catalysts:}} & {cats_bullets} \\\\")
            elif ap.dominant_catalyst:
                tex.append(f"\\textbf{{Dominant Catalyst:}} & {sanitize_latex(ap.dominant_catalyst)} \\\\")

            if getattr(ap, "discovered_kill_factors", None):
                kills_bullets = r" \enspace $\bullet$ \enspace ".join([sanitize_latex(k) for k in ap.discovered_kill_factors[:3]])
                tex.append(f"\\textbf{{Structural Kill Factors:}} & {kills_bullets} \\\\")
            elif ap.primary_kill_factor:
                tex.append(f"\\textbf{{Primary Kill Factor:}} & {sanitize_latex(ap.primary_kill_factor)} \\\\")

            tex.extend([
                f"\\textbf{{Market Valuation:}} & Market Cap: \\textbf{{{format_usd_stat(_positive(report.market_cap))}}} \\enspace $\\vert$ \\enspace Enterprise Value: \\textbf{{{format_usd_stat(effective_ev)}}} \\enspace $\\vert$ \\enspace Total Debt: \\textbf{{{format_usd_stat(report.total_debt)}}} \\\\",
                r"\end{tabularx}",
                r"}}",
                r"\vspace{3mm}",
            ])

        # Institutional Audit & Anti-Black-Box Guarantee Box on Cover
        tex.extend([
            r"\setlength{\fboxsep}{6pt}",
            r"\setlength{\fboxrule}{0.6pt}",
            r"\fcolorbox{NavyBlue}{LightBg}{\parbox{\dimexpr\linewidth-2\fboxsep-2\fboxrule\relax}{%",
            # This box used to assert "100% Verifiable Primary Citations" and "zero
            # computational errors" on every report. It now states the result of
            # the check the pipeline actually ran, and what that check covers.
            r"\footnotesize \textbf{Audit Trace Check:}\par\vspace{1mm}",
            f"$\\bullet$ \\textbf{{Result: {_audit_status(report)}.}} Verbatim quotes from documents fetched in this run are checked against their SHA-256 hashes, and each calculation carrying a formula is re-evaluated from its AST.\\par",
            r"$\bullet$ Quotes from documents that were not fetched, and calculations without a formula, are not checked; a PASSED result covers only what could be checked.",
            r"}}",
            r"\vfill",
            r"\noindent\rule{\linewidth}{0.6pt}\\[2pt]",
            r"{\footnotesize \textbf{Total Return Model Portfolio Research} \hfill \textbf{Confidential Institutional Dossier} \hfill \textbf{Florian Homm 30-Factor System}}",
            r"\clearpage",
            
            # =========================================================================
            # PAGE 2: TABLE OF CONTENTS & DISCLAIMER
            # =========================================================================
            r"\setlength{\fboxsep}{8pt}\setlength{\fboxrule}{0.8pt}",
            r"\fcolorbox{CardBorder}{LightBg}{\parbox{\dimexpr\linewidth-2\fboxsep-2\fboxrule\relax}{%",
            r"\tableofcontents",
            r"}}",
            r"\vspace{4mm}",
            
            # CHAPTER 1: DISCLAIMER & REGULATORY FRAMEWORK
            r"\section{Disclaimer \& Regulatory Framework}",
            r"\setlength{\fboxsep}{8pt}\setlength{\fboxrule}{0.8pt}",
            f"\\fcolorbox{{NavyBlue}}{{LightBg}}{{\\parbox{{\\dimexpr\\linewidth-2\\fboxsep-2\\fboxrule\\relax}}{{%",
            r"\small \raggedright\sloppy",
            r"\textbf{Regulatory Disclosure \& Educational Research Notice:}\par\vspace{2mm}",
            f"The quantitative analyses, models, and scores contained within this institutional equity research dossier for \\textbf{{{sanitize_latex(report.company_name)} ({sanitize_latex(report.ticker)})}} are prepared strictly in accordance with Florian Homm's \\textbf{{Total Return 30-Factor Investment Methodology}}. All underlying data, SEC filings, macroeconomic time-series, and market multiples reflect the point-in-time state as of \\textbf{{{sanitize_latex(report.analysis_date)}}}.\\par\\vspace{{2mm}}",
            r"This report serves educational, diagnostic, and analytical purposes and \textbf{under no circumstances constitutes financial advice, investment counsel, or a public solicitation to buy or sell securities, commodities, or derivatives}. Every investment in financial markets is inherently subject to market fluctuations and risks, including the potential for partial or total loss of invested capital. Investors must conduct independent due diligence and seek professional advice tailored to their individual financial profile.\par\vspace{2mm}",
            f"\\textbf{{Integrity:}} The pipeline's audit-trace check of this run: \\textbf{{{_audit_status(report)}}} (quotes from fetched documents against their SHA-256 hashes; calculations re-evaluated from their AST). Chapter 6.2 lists the data payload files exported with this report and the SHA-256 of each, where such files exist.",
            r"}}",
            r"\clearpage",
            
            # =========================================================================
            # PAGE 3: CHAPTER 2 COMPANY INTRODUCTION
            # =========================================================================
            f"\\section{{{sanitize_latex(report.company_name)} -- Introduction}}",
            r"\noindent\setlength{\fboxsep}{5pt}\setlength{\fboxrule}{0.6pt}%",
            r"\fcolorbox{CardBorder}{BadgeBg}{\parbox{\dimexpr\linewidth-2\fboxsep-2\fboxrule\relax}{%",
            r"\footnotesize \textbf{Primary Empirical Data Source Grounding for Chapter 2:}\\",
            # The first bullet credited "SEC Form 10-K / 10-Q ... and Company
            # Investor Relations Disclosures" whatever the profile's real source;
            # the third named Bloomberg, which this engine never queries, as a
            # "Real-Time" feed for a point-in-time price; the last claimed every
            # cited fact carried a SHA-256 hash in Chapter 6.2, where the hashes
            # were computed from the dataset's name, not from any data.
            r"$\bullet$ \textbf{Business Description:} "
            + sanitize_latex(report.company_profile_provenance or "provenance unrecorded") + r".\\",
            r"$\bullet$ \textbf{Financial Statements \& Balance Sheet:} SEC EDGAR Audited Financial Statements [S1] (Revenue, EBITDA, Net Income, FCF, Cash, and Total Debt).\\",
            f"$\\bullet$ \\textbf{{Share Price:}} Yahoo Finance price history [S3]: \\textbf{{{_price(report.current_share_price, report.trading_currency)}}} as of {sanitize_latex(report.analysis_date)}.\\\\",
            r"\textit{A figure that could not be measured for this run is printed as " + NA + r", never as a number.}",
            r"}}\par\vspace{3mm}",
            r"\subsection{Company Overview \& Operating Business Model}",
        ])
        
        # 1. Business description narrative
        # A missing description used to be replaced by a sentence asserting the
        # company "is an established operating enterprise" -- a claim no source made.
        b_desc = report.business_description
        if not b_desc:
            b_desc = f"Business description {NA}: no company profile was produced for this run."

        tex.extend([
            # Tagged as read from Item 1 only when it actually was. The
            # description is hand-written per ticker on a run with no LLM.
            r"\noindent\small " + sanitize_latex(b_desc)
            + (r" \textbf{[S1: SEC Form 10-K, Item 1]}"
               if "LLM-authored from the SEC filing" in (report.company_profile_provenance or "") else "")
            + r"\par\vspace{2.5mm}",
        ])

        # Operating segments breakdown if available
        if report.sotp_valuation_result and report.sotp_valuation_result.segments:
            # Was "[S1: SEC Form 10-K, Note 22]" for all three segment sources,
            # including the hand-written case-study table.
            _sotp_prov = report.sotp_valuation_result.segment_provenance or "provenance unrecorded"
            tex.append(r"\textbf{Primary Operating Divisions \& Product Lines:} {\footnotesize "
                       + sanitize_latex(_sotp_prov) + r"}")
            tex.append(r"\begin{itemize}")
            _seg_tag = " \\textbf{[S1]}" if _sotp_prov.startswith("Reported") else ""
            for seg in report.sotp_valuation_result.segments:
                tex.append(f"\\item \\textbf{{{sanitize_latex(seg.segment_name)}}}{_seg_tag}: Revenue contribution of {_fmt(seg.revenue, ',.0f', prefix=_ccy_tex(report.trading_currency), suffix='M')} ({_fmt(seg.revenue_share_pct, '.1f', suffix=chr(92) + '%')} of total) operating at an operating margin of {_fmt(seg.operating_margin_pct, '.1f', suffix=chr(92) + '%')}.")
            tex.append(r"\end{itemize}")
            tex.append(r"\vspace{2mm}")
        elif report.archetype_profile and report.archetype_profile.segment_names:
            tex.append(r"\textbf{Core Operating Segments [S1]:} " + ", ".join([sanitize_latex(s) + " [S1]" for s in report.archetype_profile.segment_names]) + r"\par\vspace{2mm}")

        # 2.2 Financial Profile & Revenue Breakdown
        tex.extend([
            r"\subsection{Financial Profile \& Revenue Breakdown [S1, S3]}",
        ])

        rev_str = format_usd_stat(report.annual_revenue)
        ebitda_str = format_usd_stat(report.annual_ebitda)
        netinc_str = format_usd_stat(report.annual_net_income)
        fcf_str = format_usd_stat(report.free_cash_flow)
        
        gm_str = _fmt(report.gross_margin_pct, ".1f", suffix="\\%")
        opm_str = _fmt(report.operating_margin_pct, ".1f", suffix="\\%")

        # A zero net income or FCF is a measurement; only a missing one, or a
        # non-positive denominator, leaves the ratio unavailable.
        revenue_pos, ebitda_pos = _positive(report.annual_revenue), _positive(report.annual_ebitda)
        if _is_num(report.annual_net_income) and revenue_pos:
            net_margin_str = f"{(report.annual_net_income / revenue_pos) * 100.0:.1f}\\%"
        else:
            net_margin_str = NA

        if _is_num(report.free_cash_flow) and ebitda_pos:
            fcf_conv_str = f"{(report.free_cash_flow / ebitda_pos) * 100.0:.1f}\\%"
        else:
            fcf_conv_str = NA

        cash_str = format_usd_stat(report.cash_and_equivalents)
        debt_str = format_usd_stat(report.total_debt)
        net_debt_str = format_usd_stat(report.net_debt)

        px_str = _price(report.current_share_price, report.trading_currency)
        # A market cap of 0 is the unset default, never a measurement.
        mcap_str = format_usd_stat(_positive(report.market_cap))
        ev_str = format_usd_stat(effective_ev)

        if effective_ev is not None and ebitda_pos:
            ev_ebitda_str = f"{effective_ev / ebitda_pos:.1f}x"
        else:
            ev_ebitda_str = NA

        # Financial narrative in English with bracketed citations
        fin_narrative = (
            f"During the relevant reporting period, \\textbf{{{sanitize_latex(report.company_name)}}} generated total revenue of \\textbf{{{rev_str}}} \\textbf{{[S1]}}, "
            f"EBITDA of \\textbf{{{ebitda_str}}} \\textbf{{[S1]}}, and net income of \\textbf{{{netinc_str}}} \\textbf{{[S1]}}. "
            f"Free cash flow (FCF) reached \\textbf{{{fcf_str}}} \\textbf{{[S1]}}. "
            f"The company operates with a gross margin of \\textbf{{{gm_str}}} \\textbf{{[S1]}} and an operating EBIT margin of \\textbf{{{opm_str}}} \\textbf{{[S1]}}. "
            f"Current market capitalization stands at \\textbf{{{mcap_str}}} \\textbf{{[S3]}} based on an analyzed point-in-time share price of \\textbf{{{px_str}}} \\textbf{{[S3]}}."
        )
        tex.append(r"\noindent\small " + fin_narrative + r"\par\vspace{2mm}")

        tex.extend([
            r"{\small\renewcommand{\arraystretch}{1.15}",
            r"\begin{tabularx}{\linewidth}{@{}p{4.2cm}p{4.2cm}p{4.2cm}L@{}}",
            r"\toprule",
            (r"\textbf{Income Statement (" + _hdr_ccy + r" M) [S1]} & \textbf{Profitability \& Margins [S1]} & \textbf{Balance Sheet \& Liquidity [S1]} & \textbf{Market Valuation (" + _hdr_ccy + r" M) [S3]} \\"),
            r"\midrule",
            f"Revenue [S1]: \\textbf{{{rev_str}}} & Gross Margin [S1]: \\textbf{{{gm_str}}} & Cash \\& Eq [S1]: \\textbf{{{cash_str}}} & Current Share Price [S3]: \\textbf{{{px_str}}} \\\\",
            f"EBITDA [S1]: \\textbf{{{ebitda_str}}} & Op. Margin [S1]: \\textbf{{{opm_str}}} & Total Debt [S1]: \\textbf{{{debt_str}}} & Market Capitalization [S3]: \\textbf{{{mcap_str}}} \\\\",
            f"Net Income [S1]: \\textbf{{{netinc_str}}} & Net Margin [S1]: \\textbf{{{net_margin_str}}} & Net Debt [S1]: \\textbf{{{net_debt_str}}} & Enterprise Value [S3]: \\textbf{{{ev_str}}} \\\\",
            f"Free Cash Flow [S1]: \\textbf{{{fcf_str}}} & FCF Conversion [S1]: \\textbf{{{fcf_conv_str}}} & Liquidity Buffer [S1]: \\textbf{{{cash_str}}} & EV / EBITDA Multiple [S1,S3]: \\textbf{{{ev_ebitda_str}}} \\\\",
            r"\bottomrule",
            r"\end{tabularx}",
            r"}",
            r"\vspace{1.5mm}",
            # The old note here credited "segment reporting disclosures in Note 22
            # / MD&A" for the customer and geographic splits. Those splits were
            # typed into src/pipeline.py by ticker; no Note 22 was ever read. The
            # financial figures beside them ARE from the filings, which is what
            # made the invented half convincing -- so the note now states the
            # profile's real provenance instead of a filing coordinate.
            r"\noindent{\footnotesize \textbf{Data Grounding Note:} \textit{Financial figures: the data layer's point-in-time statements -- SEC EDGAR XBRL [S1] for SEC filers; for other filers the source is not recorded per figure in this report. Market capitalization and multiples derived from pricing feeds [S3]. Company profile provenance: "
            + sanitize_latex(report.company_profile_provenance or "unrecorded")
            + r"}}\par\vspace{2.5mm}",
        ])

        if report.customer_breakdown_note or report.geographic_breakdown_note:
            tex.append(r"\noindent\small ")
            # Tagged [S1] only when the profile really was read from the filing.
            src = " [S1]" if "LLM-authored from the SEC filing" in (report.company_profile_provenance or "") else ""
            if report.customer_breakdown_note:
                tex.append(f"\\textbf{{Customer Segmentation:}} {sanitize_latex(report.customer_breakdown_note)}{src}\\\\")
            if report.geographic_breakdown_note:
                tex.append(f"\\textbf{{Geographic Revenue Split:}} {sanitize_latex(report.geographic_breakdown_note)}{src}\\\\")
            tex.append(r"\vspace{2.5mm}")

        # 2.3 Strategic Investment Thesis & Core Growth Drivers
        tex.extend([
            r"\subsection{Florian Homm Investment Thesis \& Asymmetric Setup}",
        ])
        if report.archetype_profile:
            ap = report.archetype_profile
            cat_label = ARCHETYPE_CATEGORY_MAP.get(ap.archetype, ap.archetype)
            # Only the measured share price. ap.current_price is the classifier's
            # copy, which it fills with a constant when the price is missing; the
            # old chain then fell through to $0.00.
            entry_px = _price(report.current_share_price, report.trading_currency)
            # A missing narrative used to become "Long asymmetric setup for ...",
            # for short archetypes too.
            thesis_body = ap.thesis_narrative_summary or f"Thesis narrative {NA}: none was produced for this run."

            tex.extend([
                r"\noindent\setlength{\fboxsep}{7pt}\setlength{\fboxrule}{0.8pt}%",
                f"\\fcolorbox{{{theme_color}}}{{LightBg}}{{\\parbox{{\\dimexpr\\linewidth-2\\fboxsep-2\\fboxrule\\relax}}{{%",
                r"\small \raggedright\sloppy",
                # Was "was added to our Total-Return Model Portfolio on <date>" -- an
                # event that no run performs.
                f"\\textbf{{Florian Homm Total-Return Investment Note [S1, S3]:}} The equity \\textbf{{{sanitize_latex(report.company_name)} ({sanitize_latex(report.ticker)})}} was analyzed as of \\textbf{{{sanitize_latex(report.analysis_date)}}} at a point-in-time share price of \\textbf{{{entry_px}}} \\textbf{{[S3]}} in the category \\textbf{{{sanitize_latex(cat_label)}}}. Risk-Reward Ratio (CRV): \\textbf{{{crv_str}}} (Price Target: \\textbf{{{tgt_str}}}, target source: {sanitize_latex(tgt_src)}; Point-in-Time Entry Price: \\textbf{{{entry_px}}} \\textbf{{[S3]}}; Strict Stop-Loss: \\textbf{{{stop_str}}}).\\par\\vspace{{2.5mm}}",
                r"\textbf{Asymmetric Investment Rationale [S1, S3, S4]:}\par\vspace{1mm}",
                sanitize_latex(thesis_body),
                r"}}",
                r"\vspace{3mm}",
            ])
        else:
            # Was a generic paragraph crediting the company with "competitive
            # positioning, operational efficiency, margin stability" -- unmeasured.
            tex.extend([
                r"\noindent\small " + f"Investment thesis {NA}: no archetype profile was produced for this run." + r"\par\vspace{3mm}",
            ])
        tex.append(r"\clearpage")

        # Global calculation, premise, and chart counters
        global_calculation_counter = 0
        global_premise_counter = 0
        global_chart_counter = 0
        rendered_charts: Set[str] = set()

        # Helper to render vector chart inline in a clean framed container
        def render_inline_chart(factor_id_str: str) -> List[str]:
            nonlocal global_chart_counter, rendered_charts
            chart_lines = []
            
            # Factor to chart type mapping. Each chart type has a fixed tag, the
            # same one determine_premise_dataset_links links to; a render-order
            # counter used to number them, so a badge could point at another chart.
            factor_chart_targets = {
                "Factor 2": ("macro_yield_curve", "CH1", "Macro Interest Rate Structure & Inflation Dynamics", "Federal Reserve Bank of St. Louis (FRED) [S4]"),
                "Factor 12": ("roic_wacc_spread", "CH2", "Historical Value Creation & ROIC-WACC Spread", "SEC EDGAR Form 10-K Financials [S1]; WACC is an engine estimate"),
                "Factor 15": ("sotp_breakdown", "CH3", "Sum-of-the-Parts (SOTP) Segment Valuation Breakdown", "Reported Operating Segments [S1]; equity values are model estimates"),
                "Factor 18": ("buyback_dividends", "CH4", "Capital Allocation: Share Repurchase Ramp & Dividend Trajectory", "SEC EDGAR 10-K & Market Pricing Feed [S1, S3]"),
                "Factor 20": ("buyback_dividends", "CH4", "Capital Allocation: Share Repurchase Ramp & Dividend Trajectory", "SEC EDGAR 10-K & Market Pricing Feed [S1, S3]"),
                "Point 23": ("insider_trades", "CH5", "SEC Form 4 Open-Market Insider Transactions", "SEC EDGAR Form 4 Ownership Logs [S2]"),
                "Factor 23": ("insider_trades", "CH5", "SEC Form 4 Open-Market Insider Transactions", "SEC EDGAR Form 4 Ownership Logs [S2]"),
                "Factor 19": ("insider_trades", "CH5", "SEC Form 4 Open-Market Insider Transactions", "SEC EDGAR Form 4 Ownership Logs [S2]"),
            }

            if factor_id_str in factor_chart_targets:
                key_pattern, ch_tag, title, src_text = factor_chart_targets[factor_id_str]
                # Look up in generated_chart_paths. A chart the plotter declined
                # to draw (no real data) has an empty path: say so, once.
                for c_id, c_path in report.generated_chart_paths.items():
                    if key_pattern not in c_id or c_id in rendered_charts:
                        continue
                    if not (c_path and os.path.exists(c_path)):
                        rendered_charts.add(c_id)
                        chart_lines.append(
                            f"\\par{{\\footnotesize \\textit{{Chart not drawn -- {sanitize_latex(title)}: "
                            f"no point-in-time data was available for it in this run.}}}}\\par")
                        break
                    rendered_charts.add(c_id)
                    global_chart_counter += 1
                    c_abs = os.path.abspath(c_path).replace("\\", "/")
                    chart_lines.extend([
                        r"\par\vspace{2mm}",
                        r"\setlength{\fboxsep}{6pt}\setlength{\fboxrule}{0.6pt}",
                        r"\fcolorbox{CardBorder}{LightBg}{\parbox{\dimexpr\linewidth-2\fboxsep-2\fboxrule\relax}{%",
                        f"\\centering\\hypertarget{{chart:{ch_tag}}}{{}}",
                        f"\\includegraphics[width=0.92\\linewidth]{{{c_abs}}}\\\\[1.5mm]",
                        f"{{\\footnotesize \\textbf{{[{ch_tag}]}} \\textbf{{{sanitize_latex(title)}}} \\quad $\\vert$ \\quad \\textcolor{{SlateBlue}}{{\\textit{{AI-Generated Vector Chart}}}} \\quad $\\vert$ \\quad \\textbf{{Source:}} {sanitize_latex(src_text)}}}",
                        r"}}",
                        r"\vspace{2mm}",
                    ])
                    break

            return chart_lines

        # Helper to render financial schedule inline in a clean framed container
        def render_inline_schedule(factor_id_str: str) -> List[str]:
            sched_lines = []

            # 1. Peer Multi-Ratio Benchmarking Matrix inside Factor 11
            if factor_id_str == "Factor 11" and report.peer_benchmarking_matrix:
                pm = report.peer_benchmarking_matrix
                sum_text = sanitize_latex(pm.matrix_summary)
                # The title used to promise "10-Competitor" whatever the matrix held.
                n_peers = sum(1 for r in pm.peers if not r.is_target_company)
                sched_lines.extend([
                    r"\par\vspace{2mm}",
                    r"\setlength{\fboxsep}{6pt}\setlength{\fboxrule}{0.6pt}",
                    r"\fcolorbox{CardBorder}{LightBg}{\parbox{\dimexpr\linewidth-2\fboxsep-2\fboxrule\relax}{%",
                    r"\hypertarget{tbl:T1}{}",
                    r"{\small \textbf{[T1] Cross-Sectional Valuation Matrix, " + str(n_peers) + r" peers (Factor 11):}\\" +
                    r" \footnotesize \textit{" + sum_text + r"}\\" +
                    r" \textbf{Data Source Reference:} \textcolor{SlateBlue}{\textit{Target multiples as measured for this run [S1, S3]; peer set: "
                    + sanitize_latex(pm.peer_set_provenance) + r". n/a = not available; n/m = not meaningful (zero or negative multiple).}}}\\[1.5mm]",
                    r"{\scriptsize",
                    r"\renewcommand{\arraystretch}{1.08}",
                    r"\begin{tabularx}{\linewidth}{@{}p{1.3cm}Lp{1.1cm}p{0.9cm}p{0.9cm}p{1.1cm}p{1.2cm}p{1.1cm}p{1.3cm}p{1.1cm}@{}}",
                    r"\toprule",
                    r"\textbf{Ticker} & \textbf{Company} & \textbf{Trailing P/E} & \textbf{P/B} & \textbf{P/S} & \textbf{EV/S} & \textbf{EV/EBITDA} & \textbf{P/FCF} & \textbf{Op.\,Margin} & \textbf{ROIC} \\",
                    r"\midrule",
                ])
                for r in pm.peers:
                    t_flag = r"\textbf{*}" if r.is_target_company else ""
                    # "-" used to stand for missing AND for a negative multiple,
                    # and reads as zero in a financial table.
                    fwd_pe_str = _multiple(r.trailing_pe)
                    pb_str = _multiple(r.price_to_book)
                    ps_str = _multiple(r.price_to_sales)
                    ev_s_str = _multiple(r.ev_to_sales)
                    ev_e_str = _multiple(r.ev_to_ebitda)
                    pfcf_str = _multiple(r.price_to_fcf)
                    opm_str = _fmt(r.operating_margin_pct, ".1f", suffix="\\%", na=NA_CELL)
                    roic_str = _fmt(r.roic_pct, ".1f", suffix="\\%", na=NA_CELL)
                    
                    row_fmt = r"\textbf" if r.is_target_company else r"\textrm"
                    sched_lines.append(f"{row_fmt}{{{sanitize_latex(r.ticker)}}}{t_flag} & {row_fmt}{{{sanitize_latex(r.company_name)}}} & {fwd_pe_str} & {pb_str} & {ps_str} & {ev_s_str} & {ev_e_str} & {pfcf_str} & {opm_str} & {roic_str} \\\\")
                sched_lines.extend([
                    r"\bottomrule",
                    r"\end{tabularx}",
                    r"}",
                    r"}}",
                    r"\vspace{2mm}",
                ])

            # 2. The DCF / FCFF projections schedule & sensitivity inside Factor 15
            if factor_id_str == "Factor 15" and report.dcf_valuation_result:
                dcf = report.dcf_valuation_result
                assump_text = sanitize_latex(dcf.model_assumptions_summary)
                sched_lines.extend([
                    r"\par\vspace{2mm}",
                    r"\setlength{\fboxsep}{6pt}\setlength{\fboxrule}{0.6pt}",
                    r"\fcolorbox{CardBorder}{LightBg}{\parbox{\dimexpr\linewidth-2\fboxsep-2\fboxrule\relax}{%",
                    r"\hypertarget{tbl:T2}{}",
                    r"{\small \textbf{[T2] " + str(dcf.forecast_years) + r"-Year Discounted Free Cash Flow (FCFF) Model (Factor 15):}\\" +
                    r" \footnotesize \textit{" + assump_text + r"}\\" +
                    r" \textbf{Data Source Reference:} \textcolor{SlateBlue}{\textit{Base year from SEC EDGAR Form 10-K Audited Financial Statements [S1]; WACC, growth, margin and reinvestment rates are model assumptions stated above.}}}\\[1.5mm]",
                    r"{\scriptsize",
                    r"\renewcommand{\arraystretch}{1.08}",
                    r"\begin{tabularx}{\linewidth}{@{}p{0.6cm}p{0.8cm}p{1.3cm}p{1.1cm}p{1.2cm}p{1.2cm}p{1.0cm}p{1.0cm}p{1.0cm}p{1.2cm}p{1.0cm}p{1.2cm}@{}}",
                    r"\toprule",
                    (r"\textbf{Yr} & \textbf{Cal} & \textbf{Rev (" + _hdr_ccy + r" M)} & \textbf{Growth} & \textbf{Gross (" + _hdr_ccy + r" M)} & \textbf{EBIT (" + _hdr_ccy + r" M)} & \textbf{Tax} & \textbf{Capex} & \textbf{D\&A} & \textbf{FCFF (" + _hdr_ccy + r" M)} & \textbf{DFactor} & \textbf{PV (" + _hdr_ccy + r" M)} \\"),
                    r"\midrule",
                ])
                M = dict(prefix="\\$", na=NA_CELL)
                for py in dcf.projections_10y:
                    sched_lines.append(
                        f"Y{py.year_index} & {py.calendar_year} & {_fmt(py.revenue, ',.0f', **M)} & {_fmt(py.revenue_growth_pct, '+.1f', suffix=chr(92) + '%', na=NA_CELL)} & "
                        f"{_fmt(py.gross_profit, ',.0f', **M)} & {_fmt(py.ebit, ',.0f', **M)} & {_fmt(py.taxes, ',.0f', **M)} & {_fmt(py.capex, ',.0f', **M)} & "
                        f"{_fmt(py.depreciation_amortization, ',.0f', **M)} & \\textbf{{{_fmt(py.free_cash_flow_to_firm, ',.0f', **M)}}} & {_fmt(py.discount_factor, '.3f', na=NA_CELL)} & {_fmt(py.present_value, ',.0f', **M)} \\\\"
                    )
                # The engine leaves the per-share fair value, its upside and the
                # conservative target at 0.0 when it could not compute them (no
                # share count; no Factor 8/9 scores) and says why in
                # macro_discount_rationale. They used to print as "$0.00 / share
                # (+0.0%)" -- read as a measured valuation of zero.
                fair_value = _positive(dcf.implied_fair_value_per_share)
                if fair_value is not None:
                    fv_text = (f"\\textbf{{Unconstrained DCF Fair Value: {_price(fair_value, report.trading_currency)} / share}} "
                               f"(Market: {_price(dcf.current_share_price, report.trading_currency)}, "
                               f"\\textbf{{{_fmt(dcf.upside_downside_pct, '+.1f', suffix=chr(92) + '%')}}})")
                else:
                    fv_text = (f"\\textbf{{DCF Fair Value per share: not computed}} -- "
                               f"{sanitize_latex(dcf.macro_discount_rationale or NA)}")
                conservative = _positive(dcf.conservative_macro_target_price)
                if fair_value is not None:
                    cons_text = (f"\\\\\\textbf{{Tactical Conservative Target: {_price(conservative, report.trading_currency)} / share}} "
                                 f"({sanitize_latex(dcf.macro_discount_rationale)})" if conservative is not None
                                 else f"\\\\\\textbf{{Tactical Conservative Target: not computed}} -- "
                                      f"{sanitize_latex(dcf.macro_discount_rationale or NA)}")
                else:
                    cons_text = ""
                sched_lines.extend([
                    r"\bottomrule",
                    r"\end{tabularx}",
                    r"}",
                    r"\vspace{1.5mm}",
                    r"\setlength{\fboxsep}{4pt}\setlength{\fboxrule}{0.5pt}",
                    f"\\fcolorbox{{NavyBlue}}{{LightBg}}{{\\parbox{{\\dimexpr\\linewidth-2\\fboxsep-2\\fboxrule\\relax}}{{\\footnotesize \\raggedright\\sloppy \\textbf{{{dcf.forecast_years}-Year DCF Valuation Output:}} Cumulative PV of {dcf.forecast_years}Y FCFF: \\textbf{{{_fmt(dcf.cumulative_pv_explicit_fcf, ',.0f', prefix=_hdr_ccy + ' ', suffix='M')}}} \\quad | \\quad Terminal Value: \\textbf{{{_fmt(dcf.terminal_value, ',.0f', prefix=_hdr_ccy + ' ', suffix='M')}}} (PV: {_fmt(dcf.pv_terminal_value, ',.0f', prefix=_hdr_ccy + ' ', suffix='M')})\\\\Enterprise Value: \\textbf{{{_fmt(dcf.enterprise_value, ',.0f', prefix=_hdr_ccy + ' ', suffix='M')}}} minus Net Debt: {_fmt(dcf.net_debt, ',.0f', prefix=_hdr_ccy + ' ', suffix='M')} $\\implies$ {fv_text}{cons_text}}}}}\\\\[1.5mm]",
                ])

                # DCF Sensitivity Matrix Grid -- per-share values, so the engine
                # leaves it empty without a share count. Say so rather than print
                # an empty or ragged table.
                wacc_steps = list(dcf.sensitivity_wacc_steps or [])
                growth_steps = list(dcf.sensitivity_growth_steps or [])
                grid = list(dcf.sensitivity_fair_values or [])
                grid_ok = (wacc_steps and growth_steps and len(grid) == len(wacc_steps)
                           and all(len(row or []) == len(growth_steps) for row in grid))
                if not grid_ok:
                    sched_lines.extend([
                        r"\hypertarget{tbl:T3}{}",
                        r"{\scriptsize \textbf{[T3] DCF Valuation Sensitivity Grid:} not computed -- "
                        + sanitize_latex(dcf.macro_discount_rationale if fair_value is None and dcf.macro_discount_rationale
                                         else "the engine returned no complete WACC x terminal-growth grid for this run.")
                        + r"}\\[1mm]",
                    ])
                else:
                    market_px = _positive(dcf.current_share_price)
                    sched_lines.extend([
                        r"\hypertarget{tbl:T3}{}",
                        r"{\scriptsize \textbf{[T3] DCF Valuation Sensitivity Grid (WACC vs. Perpetual Terminal Growth):}\\[1mm]",
                        r"\begin{tabularx}{\linewidth}{@{}l" + "C" * len(growth_steps) + "@{}}",
                        r"\toprule",
                    ])
                    growth_headers = " & ".join([f"\\textbf{{{_fmt(g, '.2f', suffix=chr(92) + '%', na=NA_CELL)}}}" for g in growth_steps])
                    sched_lines.append(f"\\textbf{{WACC \\textbackslash\\, Growth}} & {growth_headers} \\\\")
                    sched_lines.append(r"\midrule")
                    for w_val, row in zip(wacc_steps, grid):
                        row_cells = []
                        for val in row:
                            cell = _price(val, report.trading_currency, na=NA_CELL)
                            # Coloured against the market price only when both are real.
                            pv = _positive(val)
                            if market_px is None or pv is None:
                                row_cells.append(cell)
                            elif pv >= market_px * 1.20:
                                row_cells.append(f"\\textcolor{{ForestGreen}}{{\\textbf{{{cell}}}}}")
                            elif pv >= market_px:
                                row_cells.append(f"\\textcolor{{NavyBlue}}{{{cell}}}")
                            else:
                                row_cells.append(f"\\textcolor{{CrimsonRed}}{{{cell}}}")
                        sched_lines.append(f"\\textbf{{{_fmt(w_val, '.2f', suffix=chr(92) + '%', na=NA_CELL)}}} & " + " & ".join(row_cells) + r" \\")
                    sched_lines.extend([
                        r"\bottomrule",
                        r"\end{tabularx}",
                        r"}",
                    ])

                sched_lines.extend([
                    r"}}",
                    r"\vspace{2mm}",
                ])

            # 3. Sum-of-the-Parts (SOTP) Segment Breakdown inside Factor 15
            if factor_id_str == "Factor 15" and report.sotp_valuation_result:
                sotp = report.sotp_valuation_result
                sotp_text = sanitize_latex(sotp.model_summary)
                sched_lines.extend([
                    r"\par\vspace{2mm}",
                    r"\setlength{\fboxsep}{6pt}\setlength{\fboxrule}{0.6pt}",
                    r"\fcolorbox{CardBorder}{LightBg}{\parbox{\dimexpr\linewidth-2\fboxsep-2\fboxrule\relax}{%",
                    r"\hypertarget{tbl:T4}{}",
                    r"{\small \textbf{[T4] Sum-of-the-Parts (SOTP) Segment Breakdown (Factor 15):}\\" +
                    r" \footnotesize \textit{" + sotp_text + r"}\\" +
                    r" \textbf{Data Source Reference:} \textcolor{SlateBlue}{\textit{Derived from SEC Form 10-K Segment Disclosures [S1] and Peer Multiples [S3].}}}\\[1.5mm]",
                    r"{\scriptsize",
                    r"\renewcommand{\arraystretch}{1.08}",
                    r"\begin{tabularx}{\linewidth}{@{}Lp{1.8cm}p{1.4cm}p{1.6cm}p{2.0cm}p{2.0cm}@{}}",
                    r"\toprule",
                    r"\textbf{Operating Division} & \textbf{Revenue (\$M)} & \textbf{Rev Share} & \textbf{Op.\,Margin} & \textbf{Peer Multiple} & \textbf{Implied Value (\$M)} \\",
                    r"\midrule",
                ])
                for seg in sotp.segments:
                    sched_lines.append(f"\\textbf{{{sanitize_latex(seg.segment_name)}}} & {_money(seg.revenue, report.trading_currency, na=NA_CELL)} & {_pct(seg.revenue_share_pct, na=NA_CELL)} & {_pct(seg.operating_margin_pct, na=NA_CELL)} & {_fmt(seg.assigned_peer_multiple, '.1f', suffix='x', na=NA_CELL)} ({sanitize_latex(seg.valuation_metric_type)}) & \\textbf{{{_money(seg.implied_segment_value, report.trading_currency, na=NA_CELL)}}} \\\\")
                sched_lines.extend([
                    r"\midrule",
                    f"\\textbf{{Aggregated Segment EV}} & & & & & \\textbf{{{_money(sotp.total_segment_enterprise_value, report.trading_currency)}}} \\\\",
                    f"Conglomerate Adjustment ({_pct(sotp.conglomerate_adjustment_pct, '+.1f')}) & & & & & {_money(sotp.adjusted_equity_value + sotp.net_debt if _is_num(sotp.adjusted_equity_value) and _is_num(sotp.net_debt) else None, report.trading_currency)} \\\\",
                    f"Less Net Debt & & & & & {_money(-sotp.net_debt if _is_num(sotp.net_debt) else None, report.trading_currency)} \\\\",
                    f"\\textbf{{Implied SOTP Equity Value}} & & & & & \\textbf{{{_money(sotp.adjusted_equity_value, report.trading_currency)}}} (\\textbf{{{_price(sotp.implied_sotp_fair_value_per_share, report.trading_currency)}/share}}) \\\\",
                    r"\bottomrule",
                    r"\end{tabularx}",
                    r"}",
                    r"}}",
                    r"\vspace{2mm}",
                ])

            # 4. Commodity Mineral Reserve NAV Model inside Factor 15
            if factor_id_str == "Factor 15" and report.commodity_reserve_nav_result:
                nav = report.commodity_reserve_nav_result
                sched_lines.extend([
                    r"\par\vspace{2mm}",
                    r"\setlength{\fboxsep}{6pt}\setlength{\fboxrule}{0.6pt}",
                    f"\\fcolorbox{{NavyBlue}}{{LightBg}}{{\\parbox{{\\dimexpr\\linewidth-2\\fboxsep-2\\fboxrule\\relax}}{{%",
                    r"\hypertarget{tbl:T5}{}",
                    f"\\small \\textbf{{[T5] Commodity Mineral Reserve Net Asset Value (NAV) Model (Factor 15):}}\\\\ \\footnotesize \\raggedright\\sloppy \\textbf{{Resource Asset Base:}} {_fmt(nav.proven_probable_reserves_volume, ',.0f')} {sanitize_latex(nav.proven_probable_reserves_unit)} of {sanitize_latex(nav.commodity_name)}.\\\\At Long-Term Incentive Price of \\textbf{{{_money(nav.long_term_incentive_price_usd, 'USD', '.2f')}}} (Cost: {_money(nav.marginal_cost_of_production_usd, 'USD', '.2f')}) $\\implies$ \\textbf{{Implied In-Ground NAV: {_money(nav.net_asset_value_per_share, report.trading_currency, '.2f')} / share}}.\\\\\\textbf{{Data Source Reference:}} \\textcolor{{SlateBlue}}{{\\textit{{SEC Form 10-K Mineral Reserves Disclosures [S1] \\& Spot Index [S4].}}}}",
                    r"}}",
                    r"\vspace{2mm}",
                ])

            # 5. Liquidity Runway & Dilution Risk Audit inside Factor 17/20
            if factor_id_str in ("Factor 17", "Factor 20") and report.cash_burn_runway_result and report.cash_burn_runway_result.is_liquidity_distressed:
                cb = report.cash_burn_runway_result
                sched_lines.extend([
                    r"\par\vspace{2mm}",
                    r"\setlength{\fboxsep}{6pt}\setlength{\fboxrule}{0.6pt}",
                    f"\\fcolorbox{{CrimsonRed}}{{LightBg}}{{\\parbox{{\\dimexpr\\linewidth-2\\fboxsep-2\\fboxrule\\relax}}{{%",
                    r"\hypertarget{tbl:T6}{}",
                    f"\\small \\textbf{{[T6] Liquidity Runway \\& Dilution Risk Audit (Factor 17):}}\\\\ \\footnotesize \\raggedright\\sloppy \\textbf{{Cash Burn Alert:}} Annual FCF Outflow: \\textbf{{{_money(cb.annual_fcf_burn / 1e6 if _is_num(cb.annual_fcf_burn) else None, cb.currency, ',.1f', suffix='M')}}} against Cash Balance: \\textbf{{{_money(cb.cash_and_equivalents / 1e6 if _is_num(cb.cash_and_equivalents) else None, cb.currency, ',.1f', suffix='M')}}}.\\\\\\textbf{{Liquidity Runway: {_fmt(cb.cash_runway_months, '.1f', suffix=' Months')}}} $\\implies$ 24-Month Capital Funding Gap: \\textbf{{{_money(cb.projected_24m_funding_gap / 1e6 if _is_num(cb.projected_24m_funding_gap) else None, cb.currency, ',.1f', suffix='M')}}} (Projected Dilution: \\textbf{{{_pct(cb.projected_dilution_pct)}}}).\\\\\\textbf{{Data Source Reference:}} \\textcolor{{SlateBlue}}{{\\textit{{SEC EDGAR Form 10-K / 10-Q Cash Flow Statements [S1].}}}}",
                    r"}}",
                    r"\vspace{2mm}",
                ])

            # 6. Buy-and-Build M&A Multiple Arbitrage Model inside Factor 17/18
            ma = report.ma_arbitrage_result
            if factor_id_str in ("Factor 17", "Factor 18") and ma is not None:
                sched_lines.extend([
                    r"\par\vspace{2mm}",
                    r"\setlength{\fboxsep}{6pt}\setlength{\fboxrule}{0.6pt}",
                    f"\\fcolorbox{{ForestGreen}}{{LightBg}}{{\\parbox{{\\dimexpr\\linewidth-2\\fboxsep-2\\fboxrule\\relax}}{{%",
                    r"\hypertarget{tbl:T7}{}",
                    f"\\small \\textbf{{[T7] Buy-and-Build M\\&A Multiple Arbitrage Model (Factor 18):}}\\\\ \\footnotesize \\raggedright\\sloppy \\textbf{{M\\&A Arbitrage Economics:}} Parent Multiple: \\textbf{{{_fmt(ma.parent_ev_ebitda, '.1f', suffix='x')} EV/EBITDA}} vs. Private Target: \\textbf{{{_fmt(ma.target_acquisition_ev_ebitda, '.1f', suffix='x')}}} $\\implies$ Spread: \\textbf{{{_fmt(ma.multiple_arbitrage_spread, '+.1f', suffix='x')}}}.\\\\Each \\$100M deployed captures \\textbf{{{_money(ma.ebitda_accretion_per_100m_deployed, report.trading_currency, '.1f', suffix='M')} EBITDA}} creating \\textbf{{{_money(ma.instant_value_created_per_100m, report.trading_currency, '.1f', suffix='M')} Value}} (\\textbf{{{_pct(ma.post_deal_roi_on_capital_pct, '+.1f')} Capital ROI}}).\\\\\\textbf{{Data Source Reference:}} \\textcolor{{SlateBlue}}{{\\textit{{SEC EDGAR M\\&A History [S1] \\& Market Multiples [S3].}}}}",
                    r"}}",
                    r"\vspace{2mm}",
                ])

            # 7. Joel Greenblatt Magic Formula Screening Table inside Point 23 / Factor 23
            if factor_id_str in ("Point 23", "Factor 23") and report.greenblatt_screen_result:
                gb = report.greenblatt_screen_result
                gb_text = sanitize_latex(gb.summary_verdict)
                sched_lines.extend([
                    r"\par\vspace{2mm}",
                    r"\setlength{\fboxsep}{6pt}\setlength{\fboxrule}{0.6pt}",
                    r"\fcolorbox{CardBorder}{LightBg}{\parbox{\dimexpr\linewidth-2\fboxsep-2\fboxrule\relax}{%",
                    r"\hypertarget{tbl:T8}{}",
                    r"{\small \textbf{[T8] Joel Greenblatt Magic Formula Screening Table (Point 23):}\\" +
                    r" \footnotesize \textit{" + gb_text + r"}\\" +
                    r" \textbf{Data Source Reference:} \textcolor{SlateBlue}{\textit{Derived from SEC EDGAR 10-K Audited Financials [S1] and Market Multiples [S3].}}}\\[1.5mm]",
                    r"{\scriptsize",
                    r"\renewcommand{\arraystretch}{1.08}",
                    r"\begin{tabularx}{\linewidth}{@{}p{0.8cm}p{1.4cm}Lp{2.0cm}p{2.0cm}p{1.8cm}p{1.2cm}@{}}",
                    r"\toprule",
                    r"\textbf{Rank} & \textbf{Ticker} & \textbf{Company Name} & \textbf{Earnings Yield} & \textbf{Return on Capital} & \textbf{Combined Rank} & \textbf{Status} \\",
                    r"\midrule",
                ])
                for rank_i, gr in enumerate(gb.screening_rows, 1):
                    t_flag = r"\textbf{*}" if gr.is_target_company else ""
                    pass_str = r"\textcolor{ForestGreen}{\textbf{PASS}}" if gr.status_pass else r"\textcolor{CrimsonRed}{\textbf{FAIL}}"
                    row_fmt = r"\textbf" if gr.is_target_company else r"\textrm"
                    sched_lines.append(f"\\#{rank_i} & {row_fmt}{{{sanitize_latex(gr.ticker)}}}{t_flag} & {row_fmt}{{{sanitize_latex(gr.company_name)}}} & {_pct(gr.earnings_yield_pct, '+.1f', na=NA_CELL)} (\\#{_fmt(gr.earnings_yield_rank, 'd', na=NA_CELL)}) & {_pct(gr.return_on_capital_pct, '+.1f', na=NA_CELL)} (\\#{_fmt(gr.return_on_capital_rank, 'd', na=NA_CELL)}) & {_fmt(gr.combined_rank, 'd', na=NA_CELL)} & {pass_str} \\\\")
                sched_lines.extend([
                    r"\bottomrule",
                    r"\end{tabularx}",
                    r"}",
                    r"}}",
                    r"\vspace{2mm}",
                ])

            return sched_lines

        # Helper to render a factor block cleanly with case study headings
        def render_factor_block(f: Any, is_micro_or_macro: bool = True):
            nonlocal global_calculation_counter, global_premise_counter
            
            f_id = f.factor_id
            meta = FACTOR_CANONICAL_METADATA.get(f_id, {
                "num": f_id,
                "title": f.factor_name,
                "canonical_question": f.factor_name,
            })
            
            sub_num = meta["num"]
            title_en = meta["title"]
            quest_en = meta.get("canonical_question", f.factor_name)

            tex.append(f"\\subsection{{{sanitize_latex(title_en)}}}")
            tex.append(f"\\noindent\\textcolor{{SlateBlue}}{{\\textit{{{sanitize_latex(quest_en)}}}}}\\\\[2pt]")

            # Factor 19's Beneish flag, the course's only red flag: a finding,
            # printed beside the step.
            if f.is_red_flag_triggered:
                tex.append(r"\textcolor{CrimsonRed}{\textbf{[Red flag: Beneish M-Score in the manipulation "
                           r"zone]}}\\[2pt]")
            # Why the step was not EVALUATED (user decision 2026-09-27 (b)).
            state_text = {
                "INCOMPLETE": "Incomplete -- not authored",
                "NOT_EVALUABLE": "Not evaluable -- a gap in this engine's sources, not a finding",
                "NOT_COMPUTABLE": "Not computable -- a finding about the company",
            }.get(f.evaluability)
            if state_text:
                tex.append(f"\\textbf{{{sanitize_latex(state_text)}:}} {sanitize_latex(f.evaluability_reason)}\\\\[2pt]")
            if f.unavailable_inputs:
                tex.append(f"{{\\footnotesize \\textbf{{Inputs this engine could not measure:}} "
                           f"{sanitize_latex('; '.join(f.unavailable_inputs))}}}\\\\[2pt]")

            calc_start = global_calculation_counter + 1

            # 1. Mathematical Calculation Box if present
            factor_calc_tags = []
            if f.calculated_metrics:
                for calc in f.calculated_metrics:
                    global_calculation_counter += 1
                    calc_tag = f"C{global_calculation_counter}"
                    factor_calc_tags.append(calc_tag)
                    calc_type = sanitize_latex(calc.calculation_type.upper())
                    formula_text = sanitize_latex(calc.applied_formula_text)
                    output_val = sanitize_latex(_fmt(calc.calculated_output, "g"))
                    # Every box used to be stamped "[AST-Verified]" whether or not
                    # anything was checked. Re-run the pipeline's own check here.
                    try:
                        ast_ok, _ = IntegrityValidator.verify_calculation(calc)
                    except Exception:
                        ast_ok = False
                    ast_badge = (r"\textcolor{EmeraldGreen}{\textbf{[AST-Verified]}}" if ast_ok
                                 else r"\textcolor{CrimsonRed}{\textbf{[AST not verified]}}")
                    tex.append(r"\setlength{\fboxsep}{4pt}\setlength{\fboxrule}{0.5pt}")
                    tex.append(f"\\fcolorbox{{CardBorder}}{{LightBg}}{{\\parbox{{\\dimexpr\\linewidth-2\\fboxsep-2\\fboxrule\\relax}}{{\\small \\raggedright\\sloppy \\hypertarget{{calc:{calc_tag}}}{{\\textbf{{[{calc_tag}]}}}} \\textbf{{AST Mathematics [{calc_type}]:}} \\texttt{{{formula_text}}} = \\textbf{{{output_val}}} \\quad {ast_badge}}}}}\\\\[2pt]")

            # Collect grounding citations for factor tagging
            factor_s_tags = []
            if f.grounding_evidence:
                for g in f.grounding_evidence:
                    raw_doc = getattr(g, "source_doc", "") or getattr(g, "source_name", "")
                    raw_quote = getattr(g, "exact_verbatim_quote", "") or getattr(g, "exact_quote_1_1", "")
                    s_tag = get_dataset_tag_for_source(raw_doc, raw_quote)
                    if s_tag and s_tag not in factor_s_tags:
                        factor_s_tags.append(s_tag)

            # 2. Render Inline Vector Chart if mapped to this factor
            tex.extend(render_inline_chart(f.factor_id))

            # 3. Render Inline Financial Schedules & Valuation Models if mapped to this factor
            tex.extend(render_inline_schedule(f.factor_id))

            # 4. Clean Analytical Deductions & Empirical Premises with Clickable Tags
            factor_premise_tags = []
            tex.append(r"\begin{itemize}")

            if f.structured_premises:
                for sp in f.structured_premises:
                    p_tag = getattr(sp, "premise_id", None) or f"P{global_premise_counter+1}"
                    if not getattr(sp, "premise_id", None):
                        global_premise_counter += 1
                    else:
                        m_p = re.search(r"(\d+)", p_tag)
                        if m_p:
                            global_premise_counter = max(global_premise_counter, int(m_p.group(1)))
                    factor_premise_tags.append(p_tag)

                    f_text = sanitize_latex(sp.empirical_fact)
                    m_text = sanitize_latex(sp.economic_mechanism)
                    d_text = sanitize_latex(sp.decision_implication)

                    ds_links = list(getattr(sp, "citation_ids", []) or [])
                    ds_links = [re.sub(r"DS-(\d+)", r"S\1", lk) for lk in ds_links]
                    c_links = list(getattr(sp, "calculation_ids", []) or [])
                    explicit_tbls = list(getattr(sp, "table_ids", []) or [])
                    explicit_chs = list(getattr(sp, "chart_ids", []) or [])

                    narrative = sp.format_causal_narrative() if hasattr(sp, "format_causal_narrative") else f"{sp.empirical_fact} {sp.economic_mechanism} {sp.decision_implication}"
                    link_badge = determine_premise_dataset_links(
                        narrative, 1, f.grounding_evidence, f.calculated_metrics,
                        calc_start, factor_id=f.factor_id, report=report,
                        explicit_table_ids=explicit_tbls, explicit_chart_ids=explicit_chs
                    )
                    
                    emergent_str = r" \textcolor{CrimsonRed}{\scriptsize \textbf{[Hypothesis]}}" if getattr(sp, "is_emergent_insight", False) else ""

                    tex.append(
                        f"\\item \\small \\hypertarget{{premise:{p_tag}}}{{\\textbf{{[{p_tag}]}}}} "
                        f"\\textbf{{[Fact]:}} {f_text} "
                        f"\\textcolor{{SlateBlue}}{{\\textbf{{[Mechanism]:}}}} {m_text} "
                        f"\\textcolor{{NavyBlue}}{{\\textbf{{[Implication]:}}}} {d_text}"
                        f"{emergent_str}{link_badge}"
                    )
            else:
                raw_premises = f.analytical_reasoning.structured_premises if (f.analytical_reasoning and f.analytical_reasoning.structured_premises) else []
                deductive_premises = []
                for p_str in raw_premises:
                    clean_p = clean_premise_text(p_str)
                    if not ("score calibrated" in clean_p.lower() or "synthesis" in clean_p.lower() or "score:" in clean_p.lower()):
                        deductive_premises.append(clean_p)

                for local_idx, clean_p in enumerate(deductive_premises, 1):
                    global_premise_counter += 1
                    p_tag = f"P{global_premise_counter}"
                    factor_premise_tags.append(p_tag)
                    link_badge = determine_premise_dataset_links(
                        clean_p, local_idx, f.grounding_evidence, f.calculated_metrics,
                        calc_start, factor_id=f.factor_id, report=report
                    )
                    tex.append(f"\\item \\small \\hypertarget{{premise:{p_tag}}}{{\\textbf{{[{p_tag}]}}}} {sanitize_latex(clean_p)}{link_badge}")

            tex.append(r"\end{itemize}")
            tex.append(r"\vspace{1.5mm}")

            # Factor table tag lookup
            factor_tbl_tags = []
            if f.factor_id == "Factor 11" and report.peer_benchmarking_matrix:
                factor_tbl_tags.append("T1")
            elif f.factor_id == "Factor 15":
                if report.dcf_valuation_result:
                    factor_tbl_tags.append("T2")
                if report.sotp_valuation_result:
                    factor_tbl_tags.append("T4")
                if report.commodity_reserve_nav_result:
                    factor_tbl_tags.append("T5")
            elif f.factor_id == "Factor 17" and report.cash_burn_runway_result and report.cash_burn_runway_result.is_liquidity_distressed:
                factor_tbl_tags.append("T6")
            elif f.factor_id in ("Factor 17", "Factor 18") and getattr(report, "ma_arbitrage_result", None):
                factor_tbl_tags.append("T7")
            elif f.factor_id in ("Point 23", "Factor 23") and report.greenblatt_screen_result:
                factor_tbl_tags.append("T8")

            # 5. The step's conclusion, with clickable tags: the analysis's
            # own, the data it says it lacked, and the independent check.
            c = f.conclusion
            parts = []
            if c is not None and c.summary:
                parts.append(c.summary)
            if c is not None and c.data_wanted:
                parts.append("Data the step lacked: " + "; ".join(d.data for d in c.data_wanted) + ".")
            if check_note(f):
                parts.append(check_note(f))
            calibration_text = " ".join(parts) or f"Conclusion {NA}: none was recorded for this step."
            score_links = factor_premise_tags + factor_tbl_tags + factor_s_tags + factor_calc_tags
            score_badge = format_clickable_badge(score_links)

            tex.append(r"\setlength{\fboxsep}{4pt}\setlength{\fboxrule}{0.6pt}")
            tex.append(f"\\fcolorbox{{NavyBlue}}{{LightBg}}{{\\parbox{{\\dimexpr\\linewidth-2\\fboxsep-2\\fboxrule\\relax}}{{%")
            tex.append(f"\\small \\textbf{{Conclusion:}}\\\\[1.5pt]")
            tex.append(f"\\footnotesize \\raggedright\\sloppy {sanitize_latex(calibration_text)}{score_badge}")
            tex.append(r"}}")
            tex.append(r"\vspace{2.5mm}")

        # CHAPTER 3: THE 10 MACRO FACTORS
        tex.append(r"\section{The 10 Macro Factors}")
        tex.append(r"\vspace{1mm}")
        for f in report.macro_factors:
            render_factor_block(f, is_micro_or_macro=True)

        tex.append(r"\clearpage")

        # CHAPTER 4: THE 10 MICRO FACTORS
        tex.append(r"\section{The 10 Micro Factors}")
        tex.append(r"\vspace{1mm}")
        for f in report.micro_factors:
            render_factor_block(f, is_micro_or_macro=True)

        tex.append(r"\clearpage")

        # CHAPTER 5: THE 10 VERIFICATION POINTS
        tex.append(r"\section{The 10 Verification Points}")
        tex.append(r"\vspace{1mm}")
        if not report.verification_points:
            # Points 21-30 run on demand (2026-11-01): the chapter says so.
            # The flag set literally: LaTeX would join its two hyphens into a dash.
            tex.append(sanitize_latex(report.steps_run).replace("--points", r"\texttt{-{}-points}") + r".\\[2mm]")
        for f in report.verification_points:
            render_factor_block(f, is_micro_or_macro=False)

        # CHAPTER 6: RUN STATUS & PRIMARY DATA AUDIT REGISTRY
        # No overall verdict and no grades (user decision 2026-10-15: the engine
        # is the analysis alone). Until then this chapter opened with the
        # verdict in words (2026-09-27), and before that with a 0-200 total.
        tex.append(r"\clearpage")
        tex.append(r"\section{Run Status \& Master Primary Data Registry}")
        tex.append(r"\subsection{Run Status}")
        tex.append(r"\vspace{1mm}")
        if report.run_status == "INCOMPLETE":
            tex.append(r"\textbf{This run is incomplete.} The qualitative layer could not author all of it "
                       r"after a retry: " + sanitize_latex(" | ".join(report.incomplete_reasons)) + r"\\[2mm]")
        else:
            tex.append(r"Every step of the analysis was written. The chapters above are the result: this "
                       r"engine grades no step and reaches no verdict.\\[2mm]")
        tex.extend([
            f"\\textbf{{Audit trace integrity:}} {_audit_status(report)}\\\\[2mm]",
            r"\vspace{2mm}",
        ])

        # 6.1b What the run could and could not measure (user decision
        # 2026-09-27 (b)): every step that was not EVALUATED, or was evaluated
        # with inputs this engine could not measure.
        _cov = report.coverage
        tex.append(r"\subsection{Coverage: What This Run Could and Could Not Measure}")
        tex.append(
            f"{_cov.evaluated} steps evaluated, {_cov.not_computable} not computable (a finding about the "
            f"company), {_cov.not_evaluable} not evaluable (a gap in this engine's sources, not a finding), "
            f"{_cov.incomplete} incomplete (not authored).\\\\[1.5mm]")
        if _cov.gaps:
            tex.extend([
                r"{\footnotesize\renewcommand{\arraystretch}{1.15}",
                r"\begin{tabularx}{\linewidth}{@{}p{2.2cm}p{2.6cm}LL@{}}",
                r"\toprule",
                r"\textbf{Step} & \textbf{State} & \textbf{Why} & \textbf{Inputs not measured} \\",
                r"\midrule",
            ])
            for g in _cov.gaps:
                tex.append(
                    f"{sanitize_latex(g.step_id)} & {sanitize_latex((g.evaluability or 'not recorded').replace('_', ' '))} & "
                    f"{sanitize_latex(g.reason) or '--'} & {sanitize_latex('; '.join(g.unavailable_inputs)) or '--'} \\\\")
            tex.extend([r"\bottomrule", r"\end{tabularx}", r"}", r"\vspace{3mm}"])

        # 6.2 Dataset tags and audit-bundle payload hashes. This section used
        # to print, per dataset, a "Cryptographic SHA-256 Hash" computed from
        # the string "<tag>:<ticker>:<date>:<file name>" -- a hash of the
        # engine's own label, verifying no data -- beside file names that the
        # bundle never writes, under a claim that every evaluation derives
        # from all eight datasets. The tags are kept (they are the link targets
        # of every [S] badge); the hashes are now of real files, or absent.
        tex.append(r"\subsection{Dataset Tags [S1--S8] \& Payload File Hashes}")
        tex.append(r"A dataset tag names the provider a cited figure is attributed to; it does not by itself mean that provider was queried in this run.\\[2mm]")

        clean_t = report.ticker.split(".")[0]
        tex.append(r"{\footnotesize")
        tex.append(r"\renewcommand{\arraystretch}{1.15}")
        tex.append(r"\begin{tabularx}{\textwidth}{@{}p{0.8cm}p{3.6cm}Lp{1.2cm}@{}}",)
        tex.append(r"\toprule")
        tex.append(r"\textbf{Tag} & \textbf{Authority / Issuer} & \textbf{Dataset Name \& Scope} & \textbf{Portal} \\")
        tex.append(r"\midrule")

        for s_key in sorted(DATASET_REGISTRY.keys()):
            ds = DATASET_REGISTRY[s_key]
            tag_str = ds["tag"]
            prov_str = sanitize_latex(ds["provider"])
            name_str = sanitize_latex(ds["name"])
            scope_str = sanitize_latex(ds["scope"])
            raw_u = ds["url_template"].format(clean_ticker=clean_t, ticker=report.ticker)
            url_str = sanitize_url_for_latex(raw_u)
            scope_cell = f"\\textbf{{{name_str}}}\\newline {{\\scriptsize {scope_str}}}"
            tex.append(f"\\hypertarget{{ds:{tag_str}}}{{\\textbf{{[{tag_str}]}}}} & \\textbf{{{prov_str}}} & {scope_cell} & \\href{{{url_str}}}{{\\textcolor{{NavyBlue}}{{\\textbf{{[Link]}}}}}} \\\\")
            tex.append(r"\midrule")

        tex.append(r"\bottomrule")
        tex.append(r"\end{tabularx}")
        tex.append(r"}")
        tex.append(r"\vspace{3mm}")

        payloads = _payload_file_hashes(artifact_dir)
        if payloads:
            tex.append(r"\noindent\textbf{Payload files exported with this report (SHA-256 of the file bytes):}\\[1mm]")
            tex.append(r"{\footnotesize")
            tex.append(r"\begin{tabularx}{\textwidth}{@{}p{5.2cm}L@{}}")
            tex.append(r"\toprule")
            tex.append(r"\textbf{File} & \textbf{SHA-256} \\")
            tex.append(r"\midrule")
            for fname, digest in payloads:
                tex.append(f"\\texttt{{{sanitize_latex(fname)}}} & \\texttt{{\\tiny {digest[:32]}\\newline {digest[32:]}}} \\\\")
            tex.append(r"\bottomrule")
            tex.append(r"\end{tabularx}")
            tex.append(r"}")
        else:
            tex.append(r"\noindent\textit{No data payload files were exported beside this report, so no data hashes are printed.}")
        tex.append(r"\vspace{4mm}")
        tex.append(r"\end{document}")

        return "\n".join(tex)

    def export_pdf(self, report: Homm30FactorReport, output_dir: Optional[str] = None) -> str:
        """Compiles generated LaTeX document into a publication-ready PDF report."""
        output_dir = output_dir or reports_dir()
        if output_dir.endswith(".pdf") or output_dir.endswith(".tex"):
            target_dir = os.path.dirname(output_dir) or "."
        else:
            target_dir = output_dir

        os.makedirs(target_dir, exist_ok=True)
        tex_source = self.generate_latex_source(report, artifact_dir=os.path.join(target_dir, "fetched_api_data"))

        clean_ticker = report.ticker.replace("^", "").replace("/", "_")
        tex_filename = f"homm_30_factor_{clean_ticker}_report.tex"
        pdf_filename = f"homm_30_factor_{clean_ticker}_report.pdf"

        tex_filepath = os.path.join(target_dir, tex_filename)
        pdf_filepath = os.path.join(target_dir, pdf_filename)

        with open(tex_filepath, "w", encoding="utf-8") as f:
            f.write(tex_source)

        try:
            cmd = [
                self.pdflatex_cmd,
                "-interaction=nonstopmode",
                f"-output-directory={target_dir}",
                tex_filepath,
            ]
            # Run pdflatex twice for Table of Contents, cross-references & hyperlinks to resolve
            subprocess.run(cmd, capture_output=True, check=True, text=True)
            subprocess.run(cmd, capture_output=True, check=True, text=True)
            logger.info(f"LaTeX PDF compiled successfully: {pdf_filepath}")
        except subprocess.CalledProcessError as e:
            logger.error(f"pdflatex compilation failed with code {e.returncode}: {e.stderr or e.stdout}")
        except FileNotFoundError:
            logger.warning("pdflatex binary not found; saved .tex source code only.")

        return pdf_filepath
