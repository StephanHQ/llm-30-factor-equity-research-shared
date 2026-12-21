"""Tools a step can call to fetch the evidence it asks for, each answering only
as of the analysis date (2026-10-15; behind HOMM_STEP_TOOLS, which names
Factor 15 by default since 2026-10-18).

WHY
A step's inputs are wired in code: each step file chooses the measured series
its model sees. The model's own view of what it needs never reached the
engine except as `data_wanted` -- 180 entries on one Lockheed run, from peers'
competition sections to the engine's own DCF inputs -- which nothing fulfils.
The user (2026-10-15): "the engine should be able to think and ask openly what
things it wants to see". With this switch on, the step keeps its fixed inputs
and can fetch more through the tools below.

THE DATE LOCK
The tool server is started for one step call with the analysis date, and no
tool takes a date: every reader is the engine's own point-in-time reader --
FRED as published that day (ALFRED), filings filed on or before it, World Bank
years published by it, the N-PORT quarter public by it. The open web is not a
tool: for a historical date it is the future.

WHAT THE ENGINE KEEPS
Every call and its whole result go to a log the router reads after the call.
The results join the step's inputs for the independent check and for quote
verification, and are cached with the answer, so a replay carries them.

The server speaks MCP over stdio (newline-delimited JSON-RPC 2.0); the `claude`
CLI starts it from the config `session` writes (`--mcp-config`).
"""

import argparse
import json
import os
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ENV = "HOMM_STEP_TOOLS"            # "Factor 6", "Factor 6,Factor 13", "all", or "0" for none
# Unset, Factor 15 has its tools (2026-10-18, user decision): its DCF tool is
# what lets it name the central scenario carry_forward makes the later steps'
# target -- the configuration measured on both cases (LENS_PLAN.md s.15). A
# value names the steps instead of the default ("Factor 6" alone leaves
# Factor 15 without its tools; "Factor 6,Factor 15" keeps both).
DEFAULT_STEPS = "Factor 15"
OFF = {"", "0", "none", "off", "no", "false"}
SERVER = "engine"
MAX_TURNS = 16                     # each tool round is a turn
TIMEOUT_SECONDS = 2700             # a step with several fetches at xhigh effort

# THE SIZE OF ONE ANSWER (2026-10-25). The CLI hands the model a tool result of
# at most RESULT_TOKEN_LIMIT tokens, counted exactly; a larger one never reaches
# it -- the CLI tries to save it to a file, which a step has no tool to read,
# and the model gets one error line. In the isolated tests of 2026-10-25 that
# withheld 21 results, every filing section above about 80,000 characters,
# while the call log showed each one served. cli_client pins the limit
# (MAX_MCP_OUTPUT_TOKENS; left to the CLI, a remote setting can move it), and
# an answer longer than PART_CHARS is served in parts: paged, never cut.
RESULT_TOKEN_LIMIT = 25_000
# ENGINEERING JUDGMENT CALL, not course-cited: a part of 40,000 characters
# exceeds the limit only above 0.625 tokens a character. Measured: Lockheed's
# 2020 MD&A with its tables, 80,113 characters, was over 25,000 tokens (above
# 0.31 a character); its risk factors, plain prose, 80,090 characters, were not.
PART_CHARS = 40_000
PART_PROPERTY: Dict[str, Any] = {
    "type": "integer", "minimum": 1,
    "description": "which part of a long answer, from 1 (default 1); its first line says part k of n"}

TOOLS: List[Dict[str, Any]] = [
    {"name": "fred_search",
     "description": ("Search FRED's catalogue as it stood on the analysis date -- about 800,000 series: every "
                     "country's economy (OECD and Eurostat series included), central banks, prices, wages, "
                     "credit, trade, industries. Returns the series found, most relevant first, each with its id, "
                     "title, frequency, units and the observations published by then. Read one with fred_series. "
                     "A series FRED keeps without vintages (several central-bank rates) is in no dated "
                     "catalogue; fred_series reads it by its id."),
     "inputSchema": {"type": "object", "properties": {
         "query": {"type": "string", "description": "a few plain words, e.g. 'Germany harmonized unemployment "
                                                    "rate', 'corporate profits after tax', 'FOMC projections'; "
                                                    "a long phrase often finds nothing"}},
         "required": ["query"]}},
    {"name": "fred_series",
     "description": ("A FRED series as it had been published on the analysis date (ALFRED vintage): its "
                     "observations of the last years. Nothing published later, and no later revision, is visible."),
     "inputSchema": {"type": "object", "properties": {
         "series_id": {"type": "string", "description": "the FRED series id, e.g. FDEFX, CPIAUCSL "
                                                        "(fred_search finds one)"}},
         "required": ["series_id"]}},
    {"name": "world_bank",
     "description": ("A World Bank indicator for a country or aggregate, the years published by the analysis "
                     "date (a year is taken as published from July of the following year)."),
     "inputSchema": {"type": "object", "properties": {
         "indicator": {"type": "string", "description": "the World Bank code, e.g. MS.MIL.XPND.CD, NY.GDP.MKTP.KD.ZG"},
         "country": {"type": "string", "description": "ISO3 code or aggregate, e.g. USA, CHN, WLD"}},
         "required": ["indicator", "country"]}},
    {"name": "annual_report_section",
     "description": ("A section of a company's latest annual report (10-K, 10-KT, 20-F or 40-F; an amendment "
                     "only when no report was filed) filed on or before the analysis date, in full -- any SEC "
                     "filer, including competitors, suppliers and customers. company: its ticker, or its SEC "
                     "CIK number (EDGAR search results show it) when the ticker no longer exists. section: "
                     "business, risk_factors, mdna, or full for the whole filing. A long text comes in parts: "
                     "the answer says 'part k of n', and part asks for another."),
     "inputSchema": {"type": "object", "properties": {
         "company": {"type": "string"},
         "section": {"type": "string", "enum": ["business", "risk_factors", "mdna", "full"]},
         "part": PART_PROPERTY},
         "required": ["company", "section"]}},
    {"name": "company_financials",
     "description": ("A company's annual revenue, operating income and net income as filed in its annual "
                     "reports (XBRL) on or before the analysis date, by fiscal year, in the currency filed -- "
                     "any SEC filer. company: its ticker, or its SEC CIK number when the ticker no longer exists."),
     "inputSchema": {"type": "object", "properties": {"company": {"type": "string"}},
                     "required": ["company"]}},
    {"name": "edgar_search",
     "description": ("SEC EDGAR full-text search over filings made in the year before the analysis date: "
                     "which filers wrote about something, in which filing and when. Plain words find filings "
                     "containing all of them -- the usual choice for a topic; quote marks find only that exact "
                     "phrase and often nothing. forms: comma-separated form types, default annual reports "
                     "(10-K,20-F,40-F); add 8-K or S-4 for deals."),
     "inputSchema": {"type": "object", "properties": {
         "query": {"type": "string"},
         "forms": {"type": "string"}},
         "required": ["query"]}},
    {"name": "fund_flow",
     "description": ("A US fund's (ETF's) net flow -- shares sold plus reinvested distributions less "
                     "redemptions -- over its latest quarter public on the analysis date (SEC Form N-PORT)."),
     "inputSchema": {"type": "object", "properties": {"fund": {"type": "string", "description": "the fund's ticker"}},
                     "required": ["fund"]}},
    {"name": "market_prices",
     "description": ("Daily closes of any listed security, fund or index up to the analysis date (Yahoo): the "
                     "last close, price returns over 1, 3, 6 and 12 months and 3 years, the 52-week range and "
                     "month-end closes of the last two years. With compare_to, also the correlation and beta of "
                     "the two's weekly returns over one and three years. Price returns: dividends are not in them."),
     "inputSchema": {"type": "object", "properties": {
         "symbol": {"type": "string", "description": "the Yahoo symbol, e.g. XLE, ^GSPC, ^GDAXI, EXV2.DE, URA"},
         "compare_to": {"type": "string", "description": "optional: a second Yahoo symbol to correlate with"}},
         "required": ["symbol"]}},
]
TOOL_NAMES = [t["name"] for t in TOOLS]
SERVER_START = "server_start"   # the log line a server writes when it starts (read_calls)

# THE DCF TOOL (2026-10-17). Not a fetch: the engine's own DCF schedule
# (analytics/dcf_engine) for the company under analysis, on assumptions the
# step sets. Offered only to a step that binds the company's measured DCF
# inputs (bind_valuation; Factor 15), so the model never names the company --
# under masking it could not. Every input it does not set stays as measured,
# and the answer says which were set: a scenario, never a measurement.
DCF_TOOL: Dict[str, Any] = {
    "name": "dcf_valuation",
    "description": ("The engine's DCF for the company under analysis on the assumptions you set. Every input you "
                    "leave out stays as measured from its statements at the analysis date (the DCF_MODEL line). "
                    "Returns the value per share against the price, the enterprise value and how much of it the "
                    "terminal value is, and the schedule by year. The result is a scenario on your assumptions, "
                    "not a measurement."),
    "inputSchema": {"type": "object", "properties": {
        "label": {"type": "string", "description": "a short name for this scenario"},
        "forecast_years": {"type": "integer", "minimum": 2, "maximum": 30},
        "revenue_growth_pct_by_year": {"type": "array", "items": {"type": "number"},
                                       "description": "one percentage per forecast year, in place of the fade"},
        "initial_revenue_growth_pct": {"type": "number", "description": "year 1 of a linear fade"},
        "terminal_revenue_growth_pct": {"type": "number", "description": "the last year of a linear fade"},
        "operating_margin_pct": {"type": "number", "description": "held in every year"},
        "operating_margin_pct_by_year": {"type": "array", "items": {"type": "number"}},
        "tax_rate_pct": {"type": "number"},
        "capex_pct_of_revenue": {"type": "number"},
        "da_pct_of_revenue": {"type": "number"},
        "operating_working_capital_pct_of_revenue": {"type": "number"},
        "terminal_capex_floor_pct_of_revenue": {"type": "number",
                                                "description": "the least capex the terminal year spends"},
        "wacc_pct": {"type": "number"},
        "terminal_growth_pct": {"type": "number"},
        "net_debt_adjustment": {"type": "number", "description": ("millions of the price's currency added to net "
                                                                    "debt (negative to subtract), e.g. an unfunded "
                                                                    "pension")},
        "net_debt_adjustment_reason": {"type": "string"}},
        "required": ["label"]}}

VALUATION_NOTE = (
    "\n\nDCF TOOL: dcf_valuation runs the engine's own DCF schedule for this company on assumptions you set -- "
    "the horizon, revenue growth by year or a fade, the operating margin by year or held, the tax rate, capex, "
    "D&A and operating working capital as shares of revenue, the terminal year's capex floor, the WACC, the "
    "terminal growth, and an adjustment to net debt with its reason. What you do not set stays as measured "
    "(the DCF_MODEL line). Its answer is a scenario on your assumptions, not a measurement: where you use one, "
    "say which assumptions you set and why, cite the figures the tool returned, and keep the measured DCF as "
    "the reference."
)

# Factor 15's valuation as the later steps' target (router/carry_forward.py,
# HOMM_CARRY_FORWARD): appended after VALUATION_NOTE when the switch is on.
CENTRAL_NOTE = (
    "\n\nCENTRAL SCENARIO: name the dcf_valuation scenario you take as this step's valuation in a top-level "
    "field \"central_scenario\" -- its label exactly as you ran it -- the one whose assumptions you can give "
    "logical and rational reasons for, estimated conservatively and cautiously (his DCF chapter, "
    "course-pdf-11 p.10). The engine recomputes it and it becomes the valuation target the later steps "
    "verify, labelled a scenario with the measured DCF beside it. If no scenario you ran is one you would "
    "stand behind, leave the field empty and the measured DCF stays the target."
)

# THE EARLIER-STEP TOOL (2026-10-17, router/carry_forward.py). Not a fetch:
# any step of this same analysis that ran before the asking step, in full.
EARLIER_TOOL: Dict[str, Any] = {
    "name": "earlier_step",
    "description": ("An earlier step of this same analysis in full, as that step wrote it: its state, its "
                    "conclusion, every premise with its source, its calculations, the measured inputs it was "
                    "given, the data it said it lacked, the independent check's findings and the step's response, "
                    "and its own tool calls with their results. Only steps that ran before this one."),
    "inputSchema": {"type": "object", "properties": {
        "step": {"type": "string", "description": "the step, e.g. \"Factor 15\" or \"Point 21\""},
        "document": {"type": "integer", "minimum": 1,
                     "description": "one of the documents that step fetched, by the number its text gives it, "
                                    "to read it whole"},
        "part": PART_PROPERTY},
        "required": ["step"]}}

EARLIER_NOTE = (
    "\n\nEARLIER STEPS: earlier_step returns any step of this analysis that ran before this one in full -- its "
    "premises and figures, its calculations, the measured inputs it was given, the independent check's "
    "findings, the tools it used. Where your answer builds on an earlier step, or departs from it, look at "
    "what that step actually found and how, rather than its bottom line alone, and cite it as that step "
    "(\"Factor 15 found ...\"). Its figures are that step's analysis, not new measurements."
)

# (step, analysis date, ticker) -> the earlier steps this step may read:
# {step: {"text": ..., "documents": [...]}} (carry_forward.tool_records).
_EARLIER: Dict[Tuple[str, str, str], Dict[str, Dict[str, Any]]] = {}


def bind_earlier(factor_id: str, as_of_date: str, ticker: str,
                 records: Optional[Dict[str, Dict[str, Any]]]) -> None:
    """Offer the earlier-step tool to this step's call (records None or empty: withdraw it)."""
    key = _valuation_key(factor_id, as_of_date, ticker)
    if records:
        _EARLIER[key] = dict(records)
    else:
        _EARLIER.pop(key, None)


def earlier_bound(factor_id: str, as_of_date: str, ticker: str) -> bool:
    return _valuation_key(factor_id, as_of_date, ticker) in _EARLIER


def _earlier_step(earlier: Dict[str, Dict[str, Any]], a: Dict[str, Any]) -> str:
    from .carry_forward import normalize_step
    sid = normalize_step(str(a.get("step") or ""))
    if sid is None or sid not in earlier:
        return (f"earlier_step: no step {a.get('step')!r} before this one in this analysis. "
                f"Steps you can read: {', '.join(earlier) or 'none'}.")
    record = earlier[sid]
    if a.get("document") is None:
        return record["text"]
    documents = record.get("documents") or []
    n = int(a["document"])
    if not 1 <= n <= len(documents):
        return f"earlier_step: {sid} fetched {len(documents)} document(s); there is no document {n}."
    return f"{sid}, document {n}, as that step fetched it:\n{documents[n - 1]}"


# (step, analysis date, ticker) -> the company's measured DCF base.
_VALUATIONS: Dict[Tuple[str, str, str], Dict[str, Any]] = {}


def _valuation_key(factor_id: str, as_of_date: str, ticker: str) -> Tuple[str, str, str]:
    return factor_id.strip().lower(), as_of_date, (ticker or "").strip().upper()


def bind_valuation(factor_id: str, as_of_date: str, ticker: str, base: Optional[Dict[str, Any]]) -> None:
    """Offer the DCF tool to this step's call for this company (base None:
    withdraw it). `base` is target_price.dcf_tool_base's dict."""
    key = _valuation_key(factor_id, as_of_date, ticker)
    if base is None:
        _VALUATIONS.pop(key, None)
    else:
        _VALUATIONS[key] = base


def valuation_bound(factor_id: str, as_of_date: str, ticker: str) -> bool:
    return _valuation_key(factor_id, as_of_date, ticker) in _VALUATIONS


def bound_valuation(factor_id: str, as_of_date: str, ticker: str) -> Optional[Dict[str, Any]]:
    return _VALUATIONS.get(_valuation_key(factor_id, as_of_date, ticker))


# THE MASKED COMPANY IN THE TOOLS (2026-11-14). Under masking the step knows the
# company only as masking.MASK_TICKER / MASK_NAME, and a tool asked for it found
# nothing: Factor 15 asked for "TARGET_EQUITY"'s prices, got "no daily closes",
# and wrote "no Yahoo price history" into its answer. A bound target lets a tool
# read the company under its mask, and masks its name and ticker in every
# answer the step is shown.
_TARGETS: Dict[Tuple[str, str, str], Dict[str, Any]] = {}
_TARGET_ARGS = ("symbol", "compare_to", "company")


def bind_target(factor_id: str, as_of_date: str, ticker: str, target: Optional[Dict[str, Any]]) -> None:
    """{"ticker", "company_name", "former_names"} of the masked company for this
    step's call (None: withdraw it)."""
    key = _valuation_key(factor_id, as_of_date, ticker)
    if target is None:
        _TARGETS.pop(key, None)
    else:
        _TARGETS[key] = target


def target_bound(factor_id: str, as_of_date: str, ticker: str) -> bool:
    return _valuation_key(factor_id, as_of_date, ticker) in _TARGETS


def _unmasked_arguments(arguments: Dict[str, Any], target: Dict[str, Any]) -> Dict[str, Any]:
    """The arguments with the mask, where it names the company, read as its ticker."""
    from .masking import MASK_NAME, MASK_TICKER
    masks = {MASK_TICKER.upper(), MASK_NAME.upper()}
    return {k: (target["ticker"] if k in _TARGET_ARGS and isinstance(v, str) and v.strip().upper() in masks else v)
            for k, v in arguments.items()}


# THE COMPANY'S OWN FILING IN THE TOOLS (2026-11-25). annual_report_section reads
# SEC, so a company outside it -- its annual report published on its own site or
# a register -- was UNAVAILABLE to a step that fetches, while the dossier prints
# that report (dal.dossier.company_filing). A bound filing is that document: the
# tool answers with it when asked for the company, inside or outside SEC.
# Bound by Step 1's tools arm (HOMM_STEP1_EVIDENCE=tools), which runs before the
# dossier; the thirty steps read the same document in the dossier itself.
_FILINGS: Dict[Tuple[str, str, str], Dict[str, Any]] = {}
STEP1 = "Step 1"


def filing_payload(sections: Any, ticker: str) -> Optional[Dict[str, Any]]:
    """The tool's view of a SECFilingSections: the document's name and its
    sections, None when it carries no text."""
    if sections is None or not getattr(sections, "full_text", ""):
        return None
    name = getattr(sections, "company_name", "") or ticker
    return {"ticker": ticker, "document": f"{name} ({ticker}) {sections.document_name()}",
            "source_type": sections.source_type(), "source_url": getattr(sections, "source_url", None),
            "sections": {"business": sections.item_1_business, "risk_factors": sections.item_1a_risk_factors,
                         "mdna": sections.item_7_mda, "full": sections.full_text}}


def bind_filing(factor_id: str, as_of_date: str, ticker: str, payload: Optional[Dict[str, Any]]) -> None:
    """The company's own filing for this step's call (filing_payload; None: withdraw it)."""
    key = _valuation_key(factor_id, as_of_date, ticker)
    if payload is None:
        _FILINGS.pop(key, None)
    else:
        _FILINGS[key] = payload


def filing_bound(factor_id: str, as_of_date: str, ticker: str) -> bool:
    return _valuation_key(factor_id, as_of_date, ticker) in _FILINGS


def _bound_filing_section(filing: Dict[str, Any], section: str):
    """annual_report_section's answer from a bound filing, in the tool's own form."""
    heading = "Filing text" if section == "full" else _SECTION_HEADINGS.get(section, section)
    text = (filing.get("sections") or {}).get(section) or ""
    if not text:
        return (f"{filing['document']} was read, but its {heading} could not be located in the text "
                f"(section full returns the whole filing)")
    meta = {"text": text, "document": filing["document"], "section": heading,
            "source_type": filing.get("source_type") or "OTHER", "source_url": filing.get("source_url")}
    return f"{filing['document']}, {heading}:\n{text}", meta

# Appended to the step's prompt when the switch is on for it. Case-agnostic:
# it names the tools' rules, never a company, a source a case used, or what to find.
TOOLS_NOTE = (
    "\n\nTOOLS: beyond the inputs above you can fetch evidence with the tools provided "
    f"({', '.join(TOOL_NAMES)}). Every tool answers only as of the analysis date -- nothing published "
    "later is visible -- and says where its answer comes from. Before you answer, go through this step's "
    "analyst questions one by one. Where the inputs above leave a question open, fetch what would answer "
    "it -- another company's own filing (a competitor, supplier or customer), a series, a figure -- and "
    "judge it on that. Do not set a question aside as irrelevant or unanswerable without having looked. "
    "Every fetch should serve one of the step's questions; do not fetch for its own sake. A fact you "
    "fetched is cited like any input -- name the tool's source line -- and a verbatim quote must be "
    "copied from the fetched text. What no tool could give you still goes in data_wanted. "
    f"You have at most {MAX_TURNS - 2} rounds of tool calls: put the fetches that do not depend on each "
    "other into one round, fetch first what your questions most need, and keep the last round for your answer. "
    "A long answer comes in parts (its first line says part k of n): ask for the parts you need together."
)

# Appended under masking when a tool step has the company bound (2026-11-14).
TARGET_NOTE = (
    "\n\nThe company under analysis is named in the tools as it is named above: ask a tool for "
    "TARGET_EQUITY (its prices, its figures, its annual report) and the tool reads the company."
)

# Sent, with no tools, to a step call that used every tool round and wrote no
# answer (llm_router, 2026-10-25): the fetched results are in its session.
ANSWER_NOW_NOTE = (
    "You have used every round of tool calls this step allows. Do not call any more tools. Answer now, from "
    "the inputs and what you have fetched, in exactly the JSON format the step asked for; put what you could "
    "not fetch in data_wanted."
)


INDUSTRY_EVIDENCE_ENV = "HOMM_INDUSTRY_EVIDENCE"
INDUSTRY_EVIDENCE_STEPS = frozenset({"factor 2", "factor 6"})


def industry_evidence_enabled() -> bool:
    """Factors 2 and 6 read the industry through the company's own filing; with this
    switch they get the tools and a line asking them to test that framing (2026-11-01,
    macro._shared.industry_evidence_note). Off by default until measured."""
    return (os.environ.get(INDUSTRY_EVIDENCE_ENV) or "").strip().lower() in {"1", "true", "on", "yes"}


def enabled_for(factor_id: str) -> bool:
    """Whether HOMM_STEP_TOOLS (unset: DEFAULT_STEPS) or, for Factors 2 and 6,
    HOMM_INDUSTRY_EVIDENCE or HOMM_DEMAND_FROM_TOOLS turns the tools on for this
    step. Under the second no industry word chooses their demand series
    (2026-11-25, dal.macro_regime.DEMAND_FROM_TOOLS_ENV): what the code no longer
    hands them, they fetch. Step 1 has them only under its own switch
    (HOMM_STEP1_EVIDENCE=tools), not under "all": it runs before the dossier,
    and its answer is read by every later step."""
    if factor_id.strip().lower() == STEP1.lower():
        from .prompts import step1_evidence
        return step1_evidence() == "tools"
    from ..dal.macro_regime import demand_from_tools_enabled
    if ((industry_evidence_enabled() or demand_from_tools_enabled())
            and factor_id.strip().lower() in INDUSTRY_EVIDENCE_STEPS):
        return True
    value = os.environ.get(ENV)
    raw = (DEFAULT_STEPS if value is None else value).strip()
    if raw.lower() in OFF:
        return False
    if raw.lower() == "all":
        return True
    return factor_id.strip().lower() in {s.strip().lower() for s in raw.split(",")}


def _folder() -> Path:
    base = Path(os.environ.get("AI_STOCK_ANALYST_CLI_CWD")
                or Path.home() / ".cache" / "ai_stock_analyst" / "cli_cwd") / "step_tools"
    base.mkdir(parents=True, exist_ok=True)
    return base


def session(as_of_date: str, factor_id: str, ticker: str = "") -> Tuple[str, str, List[str]]:
    """(the --mcp-config file, the call log it writes, the tool names to allow)
    for one step call. The fetch tools when HOMM_STEP_TOOLS names the step; a
    valuation bound for this step and company is written for the server, which
    then offers the DCF tool too; earlier steps bound for it, the earlier-step
    tool."""
    stamp = f"{as_of_date}_{factor_id.replace(' ', '')}_{time.time_ns()}"
    log_path = _folder() / f"calls_{stamp}.jsonl"
    args = ["-m", "src.router.step_tools", "--as-of", as_of_date, "--log", str(log_path)]
    fetch = enabled_for(factor_id)
    names = list(TOOL_NAMES) if fetch else []
    if not fetch:
        args.append("--no-fetch")
    base = _VALUATIONS.get(_valuation_key(factor_id, as_of_date, ticker))
    if base is not None:
        valuation_path = _folder() / f"valuation_{stamp}.json"
        valuation_path.write_text(json.dumps(base), encoding="utf-8")
        args += ["--valuation", str(valuation_path)]
        names.append(DCF_TOOL["name"])
    target = _TARGETS.get(_valuation_key(factor_id, as_of_date, ticker))
    if target is not None:
        target_path = _folder() / f"target_{stamp}.json"
        target_path.write_text(json.dumps(target), encoding="utf-8")
        args += ["--target", str(target_path)]
    filing = _FILINGS.get(_valuation_key(factor_id, as_of_date, ticker))
    if filing is not None and fetch:
        filing_path = _folder() / f"filing_{stamp}.json"
        filing_path.write_text(json.dumps(filing), encoding="utf-8")
        args += ["--filing", str(filing_path)]
    earlier = _EARLIER.get(_valuation_key(factor_id, as_of_date, ticker))
    if earlier:
        earlier_path = _folder() / f"earlier_{stamp}.json"
        earlier_path.write_text(json.dumps(earlier), encoding="utf-8")
        args += ["--earlier", str(earlier_path)]
        names.append(EARLIER_TOOL["name"])
    config = {"mcpServers": {SERVER: {
        "command": sys.executable,
        "args": args,
        "cwd": str(Path(__file__).resolve().parents[2]),
        "env": {"PYTHONPATH": str(Path(__file__).resolve().parents[2])},
    }}}
    config_path = _folder() / f"mcp_{stamp}.json"
    config_path.write_text(json.dumps(config), encoding="utf-8")
    return str(config_path), str(log_path), [f"mcp__{SERVER}__{n}" for n in names]


def read_calls(log_path: str) -> List[Dict[str, Any]]:
    """The calls a step made, in order, each with its whole result -- those of
    the last attempt only. A call the CLI asked again started a new server on
    the same log, and both attempts' fetches used to stay on the answer kept
    (2026-11-14: 37 calls, twice the fetches the answer rested on)."""
    try:
        with open(log_path, encoding="utf-8") as fh:
            entries = [json.loads(line) for line in fh if line.strip()]
    except (OSError, ValueError):
        return []
    starts = [i for i, e in enumerate(entries) if e.get("event") == SERVER_START]
    return [e for e in entries[(starts[-1] + 1 if starts else 0):] if e.get("event") != SERVER_START]


def fetched_text(calls: List[Dict[str, Any]]) -> str:
    """What the step fetched, as one text the check and the quote verifier read."""
    if not calls:
        return ""
    parts = ["=== FETCHED BY THE STEP'S OWN TOOLS (each as of the analysis date) ==="]
    for c in calls:
        args = ", ".join(f"{k}={v}" for k, v in (c.get("arguments") or {}).items())
        parts.append(f"--- {c.get('tool')}({args}){' [failed]' if c.get('error') else ''}\n{c.get('result', '')}")
    return "\n".join(parts)


# ----------------------------------------------------------------------------
# The tools. Each returns text that starts with where its answer comes from.
# ----------------------------------------------------------------------------

def _fred_series(as_of: str, series_id: str) -> str:
    from ..dal import alfred
    from ..dal import macro_regime as mr
    sid = series_id.strip().upper()
    # The day's vintage, whole (2026-10-25): nothing published later is in it,
    # and a projection keeps the years it projects, which lie after the day.
    vintage = alfred.projection_as_of(sid, as_of)
    if vintage:
        basis = "as published on the date (ALFRED)"
        eligible = sorted((d, v) for d, v in vintage.items() if d <= as_of)
        ahead = sorted((d, v) for d, v in vintage.items() if d > as_of)
    else:
        # No vintage that day: the engine's own rule for today's file, which
        # counts an observation only once its period had ended by the date.
        eligible = sorted(mr.get_point_in_time_fred_history(sid, as_of).items())
        basis = mr.fred_series_basis(as_of).get(sid, "today's FRED file, period-end rule")
        ahead = []
    if not eligible and not ahead:
        return f"FRED {sid}: UNAVAILABLE as of {as_of} ({basis})"
    text = f"FRED {sid}, {basis}, as of {as_of}"
    if eligible:
        rows = "; ".join(f"{d}: {v:g}" for d, v in eligible[-40:])
        text += (f": last {min(40, len(eligible))} observations (dated at the start of the period each one "
                 f"covers): {rows}")
    if ahead:
        text += ("; dated after the analysis date -- the projections of the periods they name, as published by "
                 "then: " + "; ".join(f"{d}: {v:g}" for d, v in ahead))
    return text


def _world_bank(as_of: str, indicator: str, country: str) -> str:
    from ..dal import macro_regime as mr
    code, iso = indicator.strip(), country.strip().upper()
    series = mr.fetch_world_bank_full_series(code, iso) or {}
    # A year is read as published from July of the next one -- the safe side:
    # it can hide a figure that was out, never show one that was not. The
    # engine's own elapsed-year rule (macro_regime.elapsed_world_bank_years)
    # takes a year as soon as it ends, a residual its docstring records; a tool
    # the model can point at any indicator does not inherit it.
    last = int(as_of[:4]) - (1 if as_of[5:7] >= "07" else 2)
    years = sorted(int(y) for y in series if y.isdigit() and int(y) <= last)
    if not years or last - years[-1] > mr.MAX_WORLD_BANK_AGE_YEARS:
        return f"World Bank {code} {iso}: UNAVAILABLE as of {as_of} (no recent year published by then)"
    rows = "; ".join(f"{y}: {series[str(y)]:g}" for y in years[-15:])
    return (f"World Bank {code} for {iso}, the years published by {as_of} (values from today's file, which "
            f"the source may have revised): {rows}")


_SECTION_HEADINGS = {"business": "Item 1: Business", "risk_factors": "Item 1A: Risk Factors",
                     "mdna": "Item 7: Management's Discussion and Analysis"}


def _parts(text: str, size: int = PART_CHARS) -> List[str]:
    """`text` in parts of at most `size`, each ending at a paragraph break where
    one is near, else a line break, a sentence's end or a space: a filing's
    whole text has few line breaks (Lockheed's 2020 10-K, 2026-10-25)."""
    out, i = [], 0
    while i < len(text):
        j = min(len(text), i + size)
        if j < len(text):
            for sep in ("\n\n", "\n", ". ", " "):
                cut = text.rfind(sep, i + size // 2, j)
                if cut != -1:
                    j = cut + len(sep)
                    break
        out.append(text[i:j])
        i = j
    return out or [""]


def _part_number(part: Any) -> int:
    try:
        return max(1, int(part or 1))
    except (TypeError, ValueError):
        return 1


def page(name: str, answer: str, part: Any = None) -> str:
    """The answer as one result: whole where it fits in PART_CHARS, else part k
    of n of its text under its first line, the line that says where it comes
    from (every tool's answer starts with it)."""
    if len(answer) <= PART_CHARS:
        return answer
    head, sep, body = answer.partition("\n")
    if not sep or len(head) > 1_000:
        head, body = f"{name}", answer
    pieces = _parts(body, PART_CHARS - len(head) - 100)
    k = min(_part_number(part), len(pieces))
    more = f"; part={k + 1} continues it" if k < len(pieces) else "; the last part"
    return f"{head.rstrip().rstrip(':')}, part {k} of {len(pieces)}{more}:\n{pieces[k - 1]}"


def _annual_report_section(as_of: str, company: str, section: str):
    """(text, the document it is -- quotable like the company's own filing)."""
    from ..dal.sec_text_fetcher import SECTextFetcher
    f = SECTextFetcher()
    who = company.strip().upper()
    filing = f.latest_filing(who, as_of)
    if not filing:
        return (f"{who}: UNAVAILABLE -- no annual report or prospectus filed on or before {as_of} was found "
                f"(a ticker is matched to SEC's current list; a company whose ticker has gone can be named by "
                f"its CIK)")
    secs = f.fetch_structured_filing_sections(who, as_of_date=as_of)
    name = secs.company_name or who
    document = f"{name} ({who}) {filing.get('form')} filed {filing.get('filed')}"
    if section == "full":
        text, heading = filing.get("text") or "", "Filing text"
    else:
        text = {"business": secs.item_1_business, "risk_factors": secs.item_1a_risk_factors,
                "mdna": secs.item_7_mda}.get(section, "")
        heading = _SECTION_HEADINGS.get(section, section)
    if not text:
        return (f"{document} was read, but its {heading} could not be located in the text "
                f"(section full returns the whole filing)")
    form = filing.get("form") or ""
    # The sections' own type when they were parsed; else read off the form.
    source_type = (secs.source_type() if secs.form_type
                   else "SEC_10K" if form.startswith("10-K") else "REGULATORY_FILING")
    meta = {"text": text, "document": document, "section": heading,
            "source_type": source_type, "source_url": filing.get("url")}
    return f"{document}, {heading}:\n{text}", meta


_FIN_CONCEPTS = {
    "revenue": ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet", "Revenue",
                "RevenueFromContractsWithCustomers"],
    "operating income": ["OperatingIncomeLoss", "ProfitLossFromOperatingActivities"],
    "net income": ["NetIncomeLoss", "ProfitLoss"],
}


def _company_financials(as_of: str, company: str) -> str:
    from datetime import date
    from ..dal.sec_edgar import SECEDGARFetcher
    ticker = company.strip().upper()
    facts = (SECEDGARFetcher().fetch_company_facts(ticker) or {}).get("facts") or {}
    name = ""
    lines = []
    for label, concepts in _FIN_CONCEPTS.items():
        best: Dict[str, Tuple[str, float, str, str]] = {}   # fiscal year end -> (filed, value, unit, concept)
        for taxonomy in ("us-gaap", "ifrs-full"):
            for concept in concepts:
                units = ((facts.get(taxonomy) or {}).get(concept) or {}).get("units") or {}
                for unit, rows in units.items():
                    for r in rows:
                        if r.get("form") not in ("10-K", "20-F", "40-F") or not r.get("start") or not r.get("end"):
                            continue
                        days = (date.fromisoformat(r["end"]) - date.fromisoformat(r["start"])).days
                        if not 350 <= days <= 380 or r["end"] > as_of or (r.get("filed") or "9999") > as_of:
                            continue
                        seen = best.get(r["end"])
                        if seen is None or r["filed"] > seen[0]:
                            best[r["end"]] = (r["filed"], float(r["val"]), unit, concept)
        if best:
            row = "; ".join(f"FY to {end}: {v / 1e6:,.1f}M {unit}" for end, (_, v, unit, _c) in sorted(best.items())[-6:])
            lines.append(f"{label}: {row}")
    if not lines:
        return f"{ticker}: UNAVAILABLE (no annual XBRL figures filed on or before {as_of} for this ticker)"
    return f"{ticker}, annual figures as filed by {as_of} (SEC EDGAR XBRL, latest filing per year):\n" + "\n".join(lines)


def _edgar_search(as_of: str, query: str, forms: Optional[str] = None) -> str:
    from datetime import date, timedelta
    from urllib.parse import urlencode
    from ..dal import http_breaker
    from ..dal.sec_edgar import _RATE_LIMITER, sec_headers
    start = (date.fromisoformat(as_of) - timedelta(days=365)).isoformat()
    params = {"q": query, "dateRange": "custom", "startdt": start, "enddt": as_of,
              "forms": forms or "10-K,20-F,40-F"}
    _RATE_LIMITER.wait()
    res = http_breaker.get("https://efts.sec.gov/LATEST/search-index?" + urlencode(params),
                           headers=sec_headers(), timeout=30)
    if res.status_code != 200:
        return f"EDGAR full-text search: UNAVAILABLE (HTTP {res.status_code})"
    hits = (res.json().get("hits") or {}).get("hits") or []
    seen, rows = set(), []
    for h in hits:
        s = h.get("_source") or {}
        if (s.get("file_date") or "9999") > as_of:     # the date is applied here too, never trusted alone
            continue
        key = (tuple(s.get("display_names") or []), s.get("adsh"))
        if key in seen:
            continue
        seen.add(key)
        rows.append(f"{s.get('file_date')} {s.get('form')} {'; '.join(s.get('display_names') or [])} "
                    f"(period {s.get('period_ending')}, SIC {','.join(s.get('sics') or [])})")
    if not rows:
        return f"EDGAR full-text search for {query!r} in {params['forms']} filed {start}..{as_of}: no filing"
    return (f"EDGAR full-text search for {query!r} in {params['forms']} filed {start}..{as_of}: "
            f"{len(rows)} filing(s), newest first as returned:\n" + "\n".join(rows[:40]))


def _fund_flow(as_of: str, fund: str) -> str:
    from ..dal import fund_flows as ff
    flow, prov = ff.fund_flow_on(fund.strip().upper(), as_of)
    if flow is None:
        return f"{fund.upper()} fund flow: UNAVAILABLE ({prov})"
    return ff.describe(flow)


def _fred_search(as_of: str, query: str) -> str:
    from ..dal import alfred
    day = as_of[:10]
    rows = alfred.search_as_of(query, day)
    if rows is None:
        why = "no FRED_API_KEY" if alfred.api_key() is None else "no search words, or the request failed"
        return f"FRED search for {query!r} as of {day}: UNAVAILABLE ({why})"
    lines = [f"{r['id']}: {r['title']} ({r['frequency_short']}, {r['units_short']}"
             + (f", {r['seasonal_adjustment_short']}" if r['seasonal_adjustment_short'] else "")
             + f"); observations {r['observation_start']}..{r['observation_end']}" for r in rows]
    # Only the catalogue of the day (2026-10-25): FRED's catalogue of today also
    # lists series created after the date, and some are back-filled to 1945
    # (the Fed's "COVID-19 Municipal Liquidity Facility" holdings), so neither a
    # start date nor a first vintage keeps their titles -- which name the
    # future -- out. A series FRED keeps without vintages (the ECB's rates) is
    # therefore found only by its id, read with fred_series.
    if not lines:
        return (f"FRED search for {query!r} as of {day}: no series in the catalogue of that day. FRED keeps some "
                f"series without vintages -- several central-bank rates among them -- and no dated catalogue lists "
                f"them: fred_series reads one by its id, under the period-end rule")
    return (f"FRED search for {query!r} in the catalogue as it stood on {day} (each series' metadata of that day; "
            f"a projection's observations are dated by the year they project), {len(rows)} found, most relevant "
            f"first -- read one with fred_series:\n" + "\n".join(lines))


# ENGINEERING JUDGMENT CALL (not course-cited): a window's return needs a close
# within this many days of the window's start, else the history is too short.
_RETURN_WINDOWS = (("1 month", 30), ("3 months", 91), ("6 months", 182), ("12 months", 365), ("3 years", 1095))
_WINDOW_TOLERANCE_DAYS = 10


def _closes(symbol: str, as_of: str) -> Optional[Any]:
    """The daily closes of `symbol` up to as_of (a date-indexed pandas Series,
    oldest first), from the engine's own price reader; None when fewer than
    five are found."""
    from datetime import date, timedelta
    import pandas as pd
    from ..dal.sqlite_cache import GLOBAL_DIRECT_FETCHER
    start = (date.fromisoformat(as_of) - timedelta(days=1095 + 45)).isoformat()
    df = GLOBAL_DIRECT_FETCHER.get_or_fetch_history(symbol, start, as_of)
    # The price store holds ten years back from the day it fetched a symbol, so
    # an early date's window can start late; a dated live fetch fills it, and
    # the closes then come from that one source alone.
    first = pd.DatetimeIndex(df.index)[0] if df is not None and not df.empty else None
    if first is None or (first.tz_convert(None) if first.tz is not None else first) > pd.Timestamp(start) + pd.Timedelta(days=15):
        live = GLOBAL_DIRECT_FETCHER.fetch_history_explicit_range(symbol, start, as_of)
        if live is not None and not live.empty and (df is None or df.empty or len(live) > len(df)):
            df = live
    if df is None or df.empty or "Close" not in df.columns:
        return None
    s = df["Close"].dropna().astype(float)
    idx = pd.DatetimeIndex(s.index)
    if idx.tz is not None:
        idx = idx.tz_convert(None)
    s.index = idx.normalize()
    s = s[~s.index.duplicated(keep="last")].sort_index()
    s = s[s.index <= pd.Timestamp(as_of)]
    return s if len(s) >= 5 else None


def _px(v: float) -> str:
    """A price or index level, readable at any size."""
    return f"{v:,.0f}" if abs(v) >= 1000 else (f"{v:,.2f}" if abs(v) >= 1 else f"{v:.4g}")


def _weekly_returns(s: Any) -> Any:
    return s.resample("W-FRI").last().pct_change().dropna()


def _share_basis_line(symbol: str, as_of: str, last: float) -> str:
    """Which share basis the closes are on, where a split followed the date
    (2026-11-14), as the dossier says beside its price
    (fundamentals_history.share_basis_note): the tool gave Oatly's 2021 close as
    312.60, on the basis of its 1:20 reverse split of 2025, where the date's own
    close was 15.63."""
    from ..dal import fundamentals_history as fh
    splits = fh._split_history_or_none(symbol)
    basis = fh.price_basis_date(symbol, as_of)
    if splits is None:
        return (f"SHARE BASIS: UNAVAILABLE -- the closes are split-adjusted to {basis}; whether a split came after "
                f"the analysis date could not be read")
    factor = fh._split_factor(splits, as_of, basis)
    if abs(factor - 1.0) < 1e-12:
        return ""
    after = "; ".join(f"{d}: {r:g} new shares per old" for d, r in splits if as_of < d <= basis)
    return (f"SHARE BASIS: these closes are on the share basis of {basis}, after the split(s) since the analysis date "
            f"({after}; a factor of {factor:g}). On the date's own basis the last close was {_px(last * factor)}; "
            f"per-share figures in the documents of the date are on that own basis.")


def _market_prices(as_of: str, symbol: str, compare_to: Optional[str] = None) -> str:
    import pandas as pd
    sym = symbol.strip().upper()
    s = _closes(sym, as_of)
    if s is None:
        return f"{sym}: UNAVAILABLE -- no daily closes up to {as_of} were found for this Yahoo symbol"
    last_day, last = s.index[-1], float(s.iloc[-1])
    lines = [f"{sym}, daily closes up to {as_of} (Yahoo; split-adjusted to the share basis of the day the closes "
             f"were fetched, so a later split rescales levels but not returns; price returns, no dividends):",
             f"last close {_px(last)} on {last_day.date()}"
             + (f" ({(pd.Timestamp(as_of) - last_day).days} days before the analysis date)"
                if (pd.Timestamp(as_of) - last_day).days > 5 else "")]
    basis_line = _share_basis_line(sym, as_of, last)
    if basis_line:
        lines.append(basis_line)
    rets = []
    for name, days in _RETURN_WINDOWS:
        past = s[s.index <= last_day - pd.Timedelta(days=days)]
        if past.empty or (last_day - pd.Timedelta(days=days) - past.index[-1]).days > _WINDOW_TOLERANCE_DAYS:
            rets.append(f"{name} n/a (history too short)")
        else:
            rets.append(f"{name} {(last / float(past.iloc[-1]) - 1) * 100:+.1f}%")
    lines.append("price returns to the last close: " + "; ".join(rets))
    year = s[s.index > last_day - pd.Timedelta(days=365)]
    lines.append(f"52-week range {_px(float(year.min()))} to {_px(float(year.max()))}")
    months = s.resample("ME").last().dropna().iloc[-24:]
    lines.append("month-end closes: " + "; ".join(f"{d.strftime('%Y-%m')} {_px(float(v))}" for d, v in months.items()))
    if compare_to:
        other = compare_to.strip().upper()
        t = _closes(other, as_of)
        if t is None:
            lines.append(f"compare_to {other}: UNAVAILABLE -- no daily closes up to {as_of}")
        else:
            a, b = _weekly_returns(s), _weekly_returns(t)
            joined = pd.concat([a, b], axis=1, join="inner").dropna()
            joined.columns = ["a", "b"]
            for name, weeks in (("1 year", 52), ("3 years", 156)):
                w = joined.iloc[-weeks:]
                if len(w) < weeks * 0.8:
                    lines.append(f"against {other} over {name}: n/a ({len(w)} common weeks)")
                    continue
                var_b = float(w["b"].var())
                beta = float(w["a"].cov(w["b"])) / var_b if var_b > 0 else float("nan")
                lines.append(f"against {other} over {name} ({len(w)} weekly returns): correlation "
                             f"{float(w['a'].corr(w['b'])):+.2f}, beta {beta:.2f}")
    return "\n".join(lines)


# The tool's arguments and the schedule's inputs they set, with the range a
# value must lie in to be a rate the schedule can use.
_DCF_ARGS: Dict[str, Tuple[str, float, float]] = {
    "initial_revenue_growth_pct": ("initial_revenue_growth_pct", -90.0, 300.0),
    "terminal_revenue_growth_pct": ("terminal_revenue_growth_pct", -90.0, 300.0),
    "operating_margin_pct": ("base_ebit_margin_pct", -100.0, 100.0),
    "tax_rate_pct": ("effective_tax_rate_pct", 0.0, 100.0),
    "capex_pct_of_revenue": ("capex_to_revenue_pct", 0.0, 100.0),
    "da_pct_of_revenue": ("da_to_revenue_pct", 0.0, 100.0),
    "operating_working_capital_pct_of_revenue": ("nwc_change_to_revenue_pct", -200.0, 300.0),
    "terminal_capex_floor_pct_of_revenue": ("terminal_capex_floor_pct", 0.0, 100.0),
    "wacc_pct": ("wacc_pct", 0.1, 50.0),
    "terminal_growth_pct": ("terminal_growth_pct", -10.0, 10.0),
}


def dcf_scenario(base: Dict[str, Any], a: Dict[str, Any]) -> Tuple[Any, List[str], Dict[str, Any], str]:
    """(the schedule or None, what the call set, the schedule's arguments, the
    label) for one scenario on the bound company's measured DCF inputs. Raises
    ValueError on an assumption outside its range. The schedule's arguments
    are build_10y_schedule's, less the price, share count, date and currency
    -- what Point 26's reverse DCF inverts when the scenario is the thesis's."""
    from ..analytics.dcf_engine import DCFEngine
    inputs = dict(base["inputs"])
    ccy = base.get("currency")
    label = str(a.get("label") or "scenario").strip()[:80]
    set_lines: List[str] = []
    for arg, (key, low, high) in _DCF_ARGS.items():
        if arg not in a:
            continue
        value = float(a[arg])
        if not low <= value <= high:
            raise ValueError(f"{arg}={value} is outside {low}..{high}")
        inputs[key] = value
        set_lines.append(f"{arg} {value:g}")
        if key == "effective_tax_rate_pct":
            inputs["tax_basis"] = None
        if key == "terminal_capex_floor_pct":
            inputs["terminal_capex_floor_basis"] = "set in this call"
    years = int(a.get("forecast_years") or base["forecast_years"])
    if "forecast_years" in a:
        set_lines.append(f"forecast_years {years}")
    growth = a.get("revenue_growth_pct_by_year")
    margins = a.get("operating_margin_pct_by_year")
    for name, path, low, high in (("revenue_growth_pct_by_year", growth, -90.0, 300.0),
                                  ("operating_margin_pct_by_year", margins, -100.0, 100.0)):
        if path is None:
            continue
        if len(path) != years or not all(low <= float(v) <= high for v in path):
            raise ValueError(f"{name} needs {years} values, each within {low}..{high}")
        set_lines.append(f"{name} {', '.join(f'{float(v):g}' for v in path)}")
    adjustment = a.get("net_debt_adjustment")
    if adjustment is not None:
        reason = str(a.get("net_debt_adjustment_reason") or "").strip()
        if not reason:
            raise ValueError("net_debt_adjustment needs net_debt_adjustment_reason")
        # Added to net debt: taken off the cash the bridge deducts.
        inputs["cash_and_equivalents"] = inputs["cash_and_equivalents"] - float(adjustment) * 1e6
        inputs["bridge_basis"] = f"{inputs.get('bridge_basis')}, plus {float(adjustment):,.0f}m ({reason})"
        set_lines.append(f"net debt + {float(adjustment):,.0f}m ({reason})")
    if inputs["wacc_pct"] <= inputs["terminal_growth_pct"]:
        raise ValueError("the WACC must exceed the terminal growth for a terminal value")
    schedule = dict(inputs, forecast_years=years,
                    revenue_growth_path=[float(v) for v in growth] if growth is not None else None,
                    ebit_margin_path=[float(v) for v in margins] if margins is not None else None)
    res = DCFEngine.build_10y_schedule(
        "THE COMPANY", current_price=base["price"], shares_outstanding=base["shares"],
        valuation_date=base["valuation_date"], currency=ccy, **schedule)
    return res, set_lines, schedule, label


def _dcf_valuation(base: Dict[str, Any], a: Dict[str, Any]) -> str:
    """One scenario on the bound company's measured DCF inputs."""
    from ..dal.fx import money
    ccy = base.get("currency")
    res, set_lines, _schedule, label = dcf_scenario(base, a)
    if res is None or res.implied_fair_value_per_share is None:
        why = res.macro_discount_rationale if res is not None else "the schedule could not be built"
        return f'DCF SCENARIO "{label}": no value per share -- {why}'
    tv_share = (res.pv_terminal_value / res.enterprise_value * 100.0
                if res.pv_terminal_value is not None and res.enterprise_value else None)
    rows = "; ".join(f"Y{p.year_index} {p.calendar_year}: revenue {p.revenue:,.0f}m ({p.revenue_growth_pct:+.1f}%), "
                     f"EBIT {p.ebit:,.0f}m, FCFF {p.free_cash_flow_to_firm:,.0f}m"
                     for p in res.projections_10y)
    return (f'DCF SCENARIO "{label}" -- the engine\'s own schedule on assumptions set in this call; a scenario, '
            f"not a measurement.\n"
            f"Value per share {money(res.implied_fair_value_per_share, ccy, '.2f')} against the price "
            f"{money(base['price'], ccy, '.2f')} ({res.upside_downside_pct:+.1f}%); enterprise value "
            f"{money(res.enterprise_value, ccy, ',.0f')}m"
            + (f", {tv_share:.0f}% of it the terminal value" if tv_share is not None else "") + ".\n"
            f"Set in this call: {'; '.join(set_lines) or 'nothing (the measured inputs as they are)'}.\n"
            f"Everything else as measured from the company's statements at the analysis date.\n"
            f"Schedule: {res.model_assumptions_summary}\nBy year: {rows}.")


_IMPL = {
    "fred_series": lambda as_of, a: _fred_series(as_of, a["series_id"]),
    "world_bank": lambda as_of, a: _world_bank(as_of, a["indicator"], a["country"]),
    "annual_report_section": lambda as_of, a: _annual_report_section(as_of, a["company"], a["section"]),
    "company_financials": lambda as_of, a: _company_financials(as_of, a["company"]),
    "edgar_search": lambda as_of, a: _edgar_search(as_of, a["query"], a.get("forms")),
    "fund_flow": lambda as_of, a: _fund_flow(as_of, a["fund"]),
    "fred_search": lambda as_of, a: _fred_search(as_of, a["query"]),
    "market_prices": lambda as_of, a: _market_prices(as_of, a["symbol"], a.get("compare_to")),
}


def call_tool(as_of: str, name: str, arguments: Dict[str, Any],
              valuation: Optional[Dict[str, Any]] = None,
              earlier: Optional[Dict[str, Dict[str, Any]]] = None,
              target: Optional[Dict[str, Any]] = None,
              filing: Optional[Dict[str, Any]] = None) -> Tuple[str, bool, Optional[Dict[str, Any]]]:
    """(the tool's answer, whether it failed, the document it returned if it is
    one a quote can come from). A failure is an answer the model reads, never a
    guess. With a masked company bound (`target`), the mask names it in the
    arguments, and its name and ticker are masked in the answer. With its filing
    bound (`filing`), annual_report_section answers for it from that document."""
    if target is None:
        return _call_tool(as_of, name, arguments, valuation, earlier, filing)
    from .masking import Mask
    mask = Mask(target.get("company_name"), target.get("ticker"), target.get("former_names") or ())
    text, failed, meta = _call_tool(as_of, name, _unmasked_arguments(arguments or {}, target), valuation, earlier,
                                    filing)
    return mask.apply(text), failed, meta


def _call_tool(as_of: str, name: str, arguments: Dict[str, Any],
               valuation: Optional[Dict[str, Any]] = None,
               earlier: Optional[Dict[str, Dict[str, Any]]] = None,
               filing: Optional[Dict[str, Any]] = None) -> Tuple[str, bool, Optional[Dict[str, Any]]]:
    try:
        if name == DCF_TOOL["name"] and valuation is not None:
            return _dcf_valuation(valuation, arguments or {}), False, None
        if name == EARLIER_TOOL["name"] and earlier is not None:
            return _earlier_step(earlier, arguments or {}), False, None
        if (name == "annual_report_section" and filing is not None
                and str((arguments or {}).get("company") or "").strip().upper() == filing["ticker"].strip().upper()):
            out = _bound_filing_section(filing, str((arguments or {}).get("section") or "full"))
            return (out[0], False, out[1]) if isinstance(out, tuple) else (out, False, None)
        if name not in _IMPL:
            raise ValueError(f"unknown tool {name}")
        out = _IMPL[name](as_of, arguments or {})
        if isinstance(out, tuple):
            return out[0], False, out[1]
        return out, False, None
    except Exception as exc:
        return f"{name} failed: {exc!r}", True, None


def documents(calls: List[Dict[str, Any]]) -> List[Any]:
    """The filing sections the step fetched, as documents a quote can be
    verified against and cited from -- each under its own filer, form and date."""
    from ..dal.sec_text_fetcher import QuotableDocument
    docs, seen = [], set()
    for c in calls:
        meta = c.get("document")
        if not meta or (meta["document"], meta["section"]) in seen:
            continue
        seen.add((meta["document"], meta["section"]))
        docs.append(QuotableDocument(text=meta["text"], section=f"Fetched by the step: {meta['section']}",
                                     document=meta["document"], source_type=meta["source_type"],
                                     source_url=meta.get("source_url")))
    return docs


def serve(as_of: str, log_path: str, valuation_path: Optional[str] = None,
          fetch: bool = True, earlier_path: Optional[str] = None, target_path: Optional[str] = None,
          filing_path: Optional[str] = None) -> None:
    """The MCP stdio loop. The protocol owns stdout; anything the engine's
    readers print is sent to stderr."""
    proto = sys.stdout
    sys.stdout = sys.stderr
    from .. import config_env  # noqa: F401  (FRED key, SEC contact)
    valuation: Optional[Dict[str, Any]] = None
    if valuation_path:
        with open(valuation_path, encoding="utf-8") as fh:
            valuation = json.load(fh)
    earlier: Optional[Dict[str, Dict[str, Any]]] = None
    if earlier_path:
        with open(earlier_path, encoding="utf-8") as fh:
            earlier = json.load(fh)
    target: Optional[Dict[str, Any]] = None
    if target_path:
        with open(target_path, encoding="utf-8") as fh:
            target = json.load(fh)
    filing: Optional[Dict[str, Any]] = None
    if filing_path:
        with open(filing_path, encoding="utf-8") as fh:
            filing = json.load(fh)
    offered =((TOOLS if fetch else []) + ([DCF_TOOL] if valuation is not None else [])
               + ([EARLIER_TOOL] if earlier else []))

    # One line per server start, so that the calls of an attempt the CLI asked
    # again can be told from the attempt kept (read_calls).
    with open(log_path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"event": SERVER_START, "as_of": as_of, "at": time.time()}) + "\n")

    def reply(msg_id, result=None, error=None):
        msg: Dict[str, Any] = {"jsonrpc": "2.0", "id": msg_id}
        if error is not None:
            msg["error"] = error
        else:
            msg["result"] = result
        proto.write(json.dumps(msg) + "\n")
        proto.flush()

    # A fetch repeated within one step call is answered from the first: the
    # model already has that result (Factor 3 for Lockheed asked for the same
    # three fund flows and Fed series twice on 2026-10-15). A long answer is
    # fetched once and served in parts (page): asking for another part fetches
    # nothing again, asking for the same part again is a repeat.
    answered: Dict[str, Tuple[str, Optional[Dict[str, Any]]]] = {}
    served: set[str] = set()

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            continue
        method, msg_id = msg.get("method"), msg.get("id")
        if msg_id is None:
            continue
        if method == "initialize":
            reply(msg_id, {"protocolVersion": (msg.get("params") or {}).get("protocolVersion", "2025-06-18"),
                           "capabilities": {"tools": {}}, "serverInfo": {"name": SERVER, "version": "1"}})
        elif method == "ping":
            reply(msg_id, {})
        elif method == "tools/list":
            reply(msg_id, {"tools": offered})
        elif method == "tools/call":
            params = msg.get("params") or {}
            name, given = params.get("name") or "", params.get("arguments")
            given = given if isinstance(given, dict) else {}
            args = {k: v for k, v in given.items() if k != "part"}
            key = json.dumps([name, args], sort_keys=True)
            page_key = json.dumps([name, args, _part_number(given.get("part"))], sort_keys=True)
            repeat = page_key in served
            t0 = time.time()
            meta = None
            if repeat:
                text, failed = (f"Already fetched earlier in this step: {name}"
                                f"({', '.join(f'{k}={v}' for k, v in given.items())}). "
                                f"The earlier result stands."), False
            elif key in answered:
                whole, failed = answered[key][0], False
                text = page(name, whole, given.get("part"))
            else:
                whole, failed, meta = call_tool(as_of, name, args, valuation, earlier, target, filing)
                if not failed:
                    answered[key] = (whole, meta)
                text = page(name, whole, given.get("part"))
            if not failed:
                served.add(page_key)
            # The document (its whole text, for the quote verifier) is logged
            # with the call that fetched it, not again with each later part.
            with open(log_path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps({"tool": name, "arguments": given, "as_of": as_of, "error": failed,
                                     "seconds": round(time.time() - t0, 1), "result": text,
                                     "document": meta, "repeat": repeat}) + "\n")
            reply(msg_id, {"content": [{"type": "text", "text": text}], "isError": failed})
        else:
            reply(msg_id, error={"code": -32601, "message": f"method not found: {method}"})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--as-of", required=True)
    ap.add_argument("--log", default=os.path.join(tempfile.gettempdir(), "step_tools_calls.jsonl"))
    ap.add_argument("--valuation", default=None)
    ap.add_argument("--no-fetch", action="store_true")
    ap.add_argument("--earlier", default=None)
    ap.add_argument("--target", default=None)
    ap.add_argument("--filing", default=None)
    a = ap.parse_args()
    serve(a.as_of, a.log, a.valuation, fetch=not a.no_fetch, earlier_path=a.earlier, target_path=a.target,
          filing_path=a.filing)
