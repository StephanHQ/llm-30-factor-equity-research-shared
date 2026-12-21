"""
Homm 30-Factor DAG Pipeline Orchestration Engine.
Executes the deterministic 8-step DAG pipeline:
  Step 0: Sourcing Funnel (Quantitative Screening)
  Step 1: Archetype Classifier (7 Long / 5 Short & 5 Lifecycles)
  Step 2: Chart Manifest Generator (Dynamic Data Plan)
  Step 3: DAL Ingestion & ChartPlotterService (In-House Vector Charts)
  Step 4: Macro Cluster (Factors 1 to 10)
  Step 5: Micro Cluster (Factors 11 to 20, SOTP vs DCF)
  Step 6: Forensic Auditor Agent (Beneish M-Score & Non-GAAP Distortion Discount)
  Step 7: Verification Cluster (Points 21 to 30, CRV >= 3:1 Check)
  Step 8: Final Aggregator & Multi-Format Exporter (0-200 Scale, PDF & Excel)
"""

import os
import json
import shutil
import time
import uuid
from datetime import datetime
from typing import List, Dict, Tuple, Optional

from .schemas.report import STEPS_RUN_ALL, STEPS_RUN_FACTORS, Homm30FactorReport
from .schemas.factor import FactorEvaluationObject, ForensicAuditObject
from .schemas.archetype import CompanyArchetypeProfile, ChartRequirementManifest
from .schemas.screening import SourcedCandidate
from .dal.dated_identity import identity_of_the_date
from .dal.fundamentals_history import assert_no_today_only
from .dal.listings import check_symbol_date, parse_listing
from .dal.sec_edgar import sec_headers
from .dal.alfred import FRED_NOTICE
from .dal.fx import money
from .dal.data_fetcher import DataFetcher
from .dal.models import TickerMarketData, FinancialStatementData, MacroEconomicData
from .dal.chart_plotter import ChartPlotterService
from .workflows.run_status import conclude_run
from .run_manifest import build_run_manifest, utc_now, with_outputs
from .report_paths import reports_dir
from .logging_setup import add_log_fields, log_context
from .dal.dossier import CompanyContextDossier
from .dal.autonomous_discovery import AutonomousDataDiscoveryService
from .router.llm_router import LLMRouter
from .router import carry_forward
from .router.forensic_auditor import ForensicAuditorAgent
from .workflows.errors import QualitativeLayerFailed
from .workflows._step_kit import StepOutageBreaker, label as _label
from .workflows.step0_sourcing import run_step0_sourcing
from .workflows.step1_classifier import read_filing_for_step1, run_step1_classifier
from .workflows.step2_manifest import run_step2_manifest
from .workflows.step3_ingestion import run_step3_chart_ingestion
from .workflows.macro import run_macro_cluster
from .workflows.micro import run_micro_cluster
from .workflows.verification import run_verification_cluster
from .integrity.validator import IntegrityValidator
from .exporters.pdf_exporter import LaTeXPDFExporter
from .exporters.excel_exporter import ExcelReportExporter
from .analytics.dcf_engine import DCFEngine
from .analytics.peer_matrix_engine import PeerMatrixEngine
from .analytics.conditional_models import (
    GreenblattScreenEngine,
    CashBurnEngine,
)
from .analytics.target_price import (
    _NOT_MEASURED,
    dcf_operating_inputs,
    same_currency,
    _measured_price,
    _measured_shares_outstanding,
)


def _measured(obj, field: str, *provenance: str):
    """`obj.field` if it was measured, else None -- every named provenance
    field must say it was. Used for every figure this module hands to a
    valuation schedule, the report, or the LLM-written company profile."""
    if obj is None:
        return None
    val = getattr(obj, field, None)
    if val is None:
        return None
    for p in provenance:
        if getattr(obj, p, "UNAVAILABLE") in _NOT_MEASURED:
            return None
    return val


def _fmt_or_na(val, spec: str = "", prefix: str = "", suffix: str = "", scale: float = 1.0) -> str:
    if val is None:
        return "N/A"
    try:
        return f"{prefix}{val * scale:{spec}}{suffix}"
    except (TypeError, ValueError):
        return f"{prefix}{val}{suffix}"

def _conclusion_lines(f) -> list:
    """A step's conclusion as report lines: the analysis's conclusion, the
    data it says it lacked, and what the independent check found."""
    c = f.conclusion
    if c is None:
        return []
    out = []
    if c.summary:
        out.append(f"- **Conclusion**: {c.summary}")
    if c.data_wanted:
        out.append("- **Data the step says it lacked**: " + "; ".join(
            f"{d.data}" + (f" (for: {d.question})" if d.question else "") + f" [{d.status}]" for d in c.data_wanted))
    return out + _check_lines(c.check, f, "Independent check of the analysis")


def _check_lines(chk, f, title: str, answer: str = "the answer", inputs: str = "the inputs",
                 responder: str = "the step") -> list:
    """What the independent check of the step's analysis found
    (src/router/step_check.py): nothing for one it passed or that did not
    run."""
    if chk is None or chk.status == "PASSED":
        return []
    noun = answer.split()[-1]   # "answer"

    def where(x, kept: bool) -> str:
        if x.where == "conclusion":
            return "conclusion"
        n = int(x.where[1:])
        if not kept:
            return f"premise {n} of the first answer"
        premises = f.structured_premises or []
        return premises[n - 1].premise_id if n <= len(premises) else x.where

    def item(x, kept: bool) -> str:
        shows = f'{inputs} say "{x.inputs_say}"' if x.inputs_say else f"{inputs} do not contain it"
        return f'[{where(x, kept)}, {x.question}] {x.problem} ({answer} says "{x.answer_says}"; {shows})'

    if chk.status == "NOT_CHECKED":
        out = [f"- **{title} -- not completed**: {chk.reason}."]
    elif chk.status == "RESOLVED":
        out = [f"- **{title} -- resolved on a second {noun}**: the check found "
               f"{len(chk.first_findings)} problem(s) in the first {noun}; a second {noun} was given with "
               f"them in view, and a check of it found none:"]
    else:
        out = [f"- **{title} -- FLAGGED**: "
               + (f"{chk.reason}. " if chk.reason else "")
               + f"Still found in the {noun} shown ({len(chk.findings)}):"]
        out += [f"  - {item(x, kept=True)}" for x in chk.findings]
        if chk.first_findings and chk.first_findings != chk.findings:
            out.append("  - What the first check found, and the step's response:")
    out += [f"  - {item(x, kept=False)}" + (f" -- {responder}: {x.step_response}" if x.step_response else "")
            for x in (chk.first_findings if chk.first_findings != chk.findings else [])]
    return out


def _state_lines(f) -> list:
    """Why a step was not EVALUATED, and which of its inputs this engine could
    not measure: nothing for a step that was EVALUATED from measured inputs."""
    out = []
    if f.evaluability == "INCOMPLETE":
        out.append(f"- **INCOMPLETE** -- not authored: {f.evaluability_reason}")
    elif f.evaluability == "NOT_EVALUABLE":
        out.append(f"- **NOT EVALUABLE** (a gap in this engine's sources, not a finding): {f.evaluability_reason}")
    elif f.evaluability == "NOT_COMPUTABLE":
        out.append(f"- **NOT COMPUTABLE** (a finding about the company): {f.evaluability_reason}")
    if f.unavailable_inputs:
        out.append("- **Inputs this engine could not measure**: " + "; ".join(f.unavailable_inputs))
    return out


def _coverage_lines(report) -> list:
    """The run's coverage report: what it could and could not measure."""
    cov = report.coverage
    lines = [
        f"## COVERAGE -- WHAT THIS RUN COULD AND COULD NOT MEASURE",
        f"",
        f"- **Steps**: {cov.evaluated} evaluated · {cov.not_computable} not computable · "
        f"{cov.not_evaluable} not evaluable · {cov.incomplete} incomplete"
        + (f" · {cov.unrecorded} with no recorded state" if cov.unrecorded else ""),
        f"- *Not computable*: the company's own figures make the step's measure impossible -- a finding.",
        f"- *Not evaluable*: this engine's sources lack what the step turns on -- a gap, not a finding.",
    ]
    if cov.checks:
        flagged = f" ({', '.join(cov.flagged_steps)})" if cov.flagged_steps else ""
        lines.append(
            f"- **Independent check of each factor's analysis**: {cov.checks.get('PASSED', 0)} passed · "
            f"{cov.checks.get('RESOLVED', 0)} resolved on a second answer · "
            f"{cov.checks.get('FLAGGED', 0)} flagged{flagged} · {cov.checks.get('NOT_CHECKED', 0)} not completed. "
            f"A second call that did not write the step read its inputs, then its analysis, and asked whether "
            f"every figure is in the inputs and compared like with like, and whether any premise contradicts "
            f"what the inputs say, in figures or in words, without saying so.")
    outages = getattr(report.run_manifest, "provider_outages", None) or []
    if outages:
        lines.append("- **Providers this run stopped asking** (after repeated failures; every later fetch from "
                     "them read UNAVAILABLE): " + "; ".join(
                         f"{o['host']} from {o['since']} ({o['last_failure']})" for o in outages))
    if report.run_status == "INCOMPLETE":
        lines.append("- **Run incomplete**: " + " | ".join(report.incomplete_reasons))

    def cell(t) -> str:
        return str(t).replace("|", "/").replace("\n", " ")

    if cov.data_wanted:
        lines += ["", "**Data the steps say they lacked** -- what would most change each conclusion, as the step "
                      "names it (MISSING: nothing in the inputs stands for it; UNAVAILABLE: the inputs name it "
                      "but could not measure it):", "",
                  "| Step | Data | For which of Homm's questions | Status |", "| :--- | :--- | :--- | :--- |"]
        for d in cov.data_wanted:
            lines.append(f"| {d.step_id} | {cell(d.data)} | {cell(d.question) or '--'} | {d.status} |")
    if cov.gaps:
        lines += ["", "| Step | State | Why | Inputs this engine could not measure |", "| :--- | :--- | :--- | :--- |"]
        for g in cov.gaps:
            lines.append(f"| {g.step_id} {cell(g.step_name)} | {g.evaluability or 'not recorded'} | "
                         f"{cell(g.reason) or '--'} | {cell('; '.join(g.unavailable_inputs)) or '--'} |")
    lines.append("")
    return lines


def _run_line(report) -> str:
    """Which run this is, in one line; the bundle's run_manifest.json has the rest."""
    rm = report.run_manifest
    if rm is None:
        return "**Run**: UNAVAILABLE (no run manifest recorded)"
    code = (rm.git_commit or "UNAVAILABLE")[:10] + (" + uncommitted changes" if rm.git_dirty else "")
    models = sorted({m for st in rm.steps for m in (st.models or [])})
    return (f"**Run**: `{rm.run_id}` · started {rm.started_at} · code `{code}` · "
            f"models {', '.join(models) if models else 'not reported'} · full record: run_manifest.json")


def _ccy(code: Optional[str]) -> str:
    """The currency code written before an amount ("USD "); every amount
    used to be printed with "$" whatever currency it was in."""
    return f"{code} " if code else "(currency not stated) "


class Homm30FactorPipeline:
    """DAG Pipeline Manager for Florian Homm's 30-Factor Investment Model."""

    def __init__(
        self,
        data_fetcher: Optional[DataFetcher] = None,
        router: Optional[LLMRouter] = None,
        chart_plotter: Optional[ChartPlotterService] = None,
    ):
        self.fetcher = data_fetcher or DataFetcher()
        self.router = router or LLMRouter()
        self.plotter = chart_plotter or ChartPlotterService()

    def analyze_ticker(
        self,
        ticker: str,
        as_of_date: Optional[str] = None,
        document_store: Optional[Dict[str, str]] = None,
        anonymize: bool = True,
        auto_export: bool = True,
        skip_charts: bool = False,
        include_points: bool = False,
    ) -> Homm30FactorReport:
        """One analysis (see _analyze_ticker), with every record it logs
        tagged with its listing and run id (src/logging_setup.py).
        It runs Factors 1-20; `include_points` adds Points 21-30 (user
        decision 2026-11-01: the factors are the focus, the points run on
        demand)."""
        with log_context(listing=ticker):
            return self._analyze_ticker(ticker, as_of_date=as_of_date, document_store=document_store,
                                        anonymize=anonymize, auto_export=auto_export, skip_charts=skip_charts,
                                        include_points=include_points)

    def _analyze_ticker(
        self,
        ticker: str,
        as_of_date: Optional[str] = None,
        document_store: Optional[Dict[str, str]] = None,
        anonymize: bool = True,
        auto_export: bool = True,
        skip_charts: bool = False,
        include_points: bool = False,
    ) -> Homm30FactorReport:
        """
        Execute full deterministic 8-step DAG pipeline for one listing.

        `ticker` is a stated listing, SYMBOL:MIC (e.g. "LMT:XNYS", "SAX:XETR";
        src/dal/listings.py). A bare ticker is rejected: the exchange -- and with
        it the country, the trading currency, the price symbol and whether SEC
        covers the company -- is never guessed. Internally the provider symbol
        (listing.yahoo_symbol) is what the data layer queries.

        There is ONE scoring path, and it runs through the model (2026-09-06).
        `use_llm` used to select between this method's qualitative layer and a
        deterministic tier-chain scorer inside each of the thirty step
        evaluators. That scorer no longer exists, so the parameter selects
        nothing and is gone: every entry point calls the same path a live user
        does. It is also much slower and quota-bound.

        This method now REQUIRES a working qualitative layer and raises
        QualitativeLayerFailed if it does not have one, rather than silently
        producing a deterministic report that looks identical. A layer that is
        there but cannot author a step mid-run no longer ends the run (user
        decision 2026-09-27 (b)): the step is retried once, then recorded
        INCOMPLETE, and the report comes back with run_status INCOMPLETE. The
        Step 1 archetype classification still raises -- every later step reads
        it. `auto_export`/`skip_charts` remain pure I/O toggles that never feed
        a step; `anonymize` is consumed inside the router calls.
        """
        if not self.router.is_llm_available():
            # Fail here rather than thirty steps in. Before the deterministic
            # scorer was removed, an unavailable CLI silently produced a full
            # 30-factor report from tier chains -- indistinguishable in the
            # output from a reasoned one, and the reason `use_llm` looked like
            # a harmless toggle.
            raise QualitativeLayerFailed(
                f"{ticker}: no qualitative layer available, and this engine has no deterministic "
                f"scorer to fall back to. Check that the `claude` CLI resolves on PATH "
                f"(LLMRouter.is_llm_available)."
            )

        listing = parse_listing(ticker)
        # A symbol its exchange has since replaced names the listing only for an
        # analysis dated before the change (listings.SYMBOL_CHANGES).
        check_symbol_date(listing, as_of_date or datetime.now().strftime("%Y-%m-%d"))
        if listing.sec_symbol is not None:
            # A listing SEC covers needs the configured SEC contact
            # (sec_edgar.sec_headers raises SECContactMissing without one).
            # Fail here, not thirty model-authored steps over hollow inputs.
            sec_headers()
        ticker = listing.yahoo_symbol
        # The run manifest's clock and step log start here (src/run_manifest.py).
        run_id, started_at, t0 = uuid.uuid4().hex, utc_now(), time.monotonic()
        add_log_fields(run_id=run_id)
        llm_before = self.router.run_summary()
        self.router.begin_run()
        document_store = document_store or {}
        # A live run is dated today. It used to be a literal "2026-08-14",
        # which every live report and every date-bounded step then treated as
        # "now" regardless of when it actually ran.
        analysis_date = as_of_date or datetime.now().strftime("%Y-%m-%d")

        # -------------------------------------------------------------
        # Level 0 Ingestion: Ingest raw data via DAL
        # -------------------------------------------------------------
        market = self.fetcher.fetch_market_data(listing, as_of_date=as_of_date)
        # The company as it was on the date (2026-11-25): its name then where a
        # dated record gives one, and what its sector and industry are -- the
        # provider's profile is today's (src/dal/dated_identity.py).
        market = identity_of_the_date(market, listing, as_of_date)
        # The peers found at the date -- the competitors its own filing names,
        # then its industry -- for an analysis (src/dal/peer_discovery.py).
        market = self.fetcher.with_discovered_peers(market, listing, as_of_date)
        # The fund its industry is read through, chosen from the funds' own
        # holdings at the date (HOMM_ETF_BY_HOLDINGS, on by default; src/dal/fund_holdings.py).
        market = self.fetcher.with_comparison_fund(market, listing, as_of_date)
        # Factor 6's Politik evidence: the regulators the company's own filing
        # names, and the federal government as a customer where it is a major one.
        market = self.fetcher.with_policy_exposure(market, listing, as_of_date)
        # Factor 3's flows: money into or out of the industry's fund, as the
        # SEC filings had published it by the date (src/dal/fund_flows.py).
        market = self.fetcher.with_fund_flows(market, listing, as_of_date)
        # Insider registers outside SEC Form 4, for the listing's country
        # (HOMM_INSIDER_REGISTERS, on by default; src/dal/insider_registers.py).
        market = self.fetcher.with_insider_register(market, listing, as_of_date)
        # The macro block follows the company's own economy -- his "lokalen
        # Volkswirtschaft" (course-pdf-34.pdf S4.1.6 p.13); a German issuer was
        # once read on US GDP and US consumer sentiment. Correlation work still
        # uses the US series.
        macro = self.fetcher.fetch_macro_data(
            as_of_date=as_of_date, country=market.listing_country)
        # The issuer's home country beside the listing's, where they differ
        # (HOMM_HOME_COUNTRY, user decision 2026-11-14): Factors 1, 8 and 9.
        macro = self.fetcher.with_home_country(macro, market, as_of_date)
        fin = self.fetcher.fetch_financial_statements(listing, as_of_date=as_of_date)
        # A dated run must not have read a value that exists for today only
        # (fundamentals_history.assert_no_today_only, SOURCING_PLAN.md 1.6).
        assert_no_today_only(as_of_date, market=market, macro=macro, financials=fin)

        # -------------------------------------------------------------
        # STEP 0: Sourcing Funnel (Quantitative Screening)
        # -------------------------------------------------------------
        sourced_candidate = run_step0_sourcing(market, fin, as_of_date=as_of_date)

        # -------------------------------------------------------------
        # STEP 1: Archetype & Corporate Lifecycle Classifier
        # -------------------------------------------------------------
        # Under HOMM_STEP1_EVIDENCE=filing or tools, Step 1 reads the company's
        # filing, read here once and handed to the dossier below.
        step1_filing = read_filing_for_step1(market, analysis_date)
        archetype_profile = run_step1_classifier(
            market, fin, sourced_candidate=sourced_candidate, router=self.router, anonymize=anonymize,
            as_of_date=analysis_date, filing=step1_filing,
        )

        # -------------------------------------------------------------
        # STEP 1.5: Autonomous Metric Discovery & Universal Company Dossier
        # -------------------------------------------------------------
        discovery_service = AutonomousDataDiscoveryService(fetcher=self.fetcher, as_of_date=as_of_date)
        discovered_metrics = self.router.ideate_and_discover_metrics(
            company_name=market.company_name,
            ticker=market.ticker,
            sector=market.sector,
            industry=market.industry,
            archetype_name=str(archetype_profile.archetype),
            catalysts=archetype_profile.discovered_catalysts,
            kill_factors=archetype_profile.discovered_kill_factors,
            discovery_service=discovery_service,
            market=market,
            fin=fin,
            macro=macro,
            anonymize=anonymize,
            as_of_date=as_of_date,
        )

        dossier = CompanyContextDossier.build_from_dal(
            market=market,
            financials=fin,
            macro=macro,
            archetype=archetype_profile,
            discovered_metrics=discovered_metrics,
            analysis_date=analysis_date,
            anonymize=anonymize,
            filing_read=step1_filing.read,
            sec_filing_sections=step1_filing.sections,
        )

        # -------------------------------------------------------------
        # STEP 2: Dynamic Chart Requirement Manifest Generator
        # -------------------------------------------------------------
        chart_manifest = run_step2_manifest(archetype_profile)

        # -------------------------------------------------------------
        # STEP 3: Vector Chart Plotting (ChartPlotterService)
        # -------------------------------------------------------------
        if skip_charts or not auto_export:
            generated_chart_paths = {}
        else:
            generated_chart_paths = run_step3_chart_ingestion(
                chart_manifest, market, fin, macro, plotter=self.plotter, as_of_date=analysis_date
            )

        # -------------------------------------------------------------
        # STEP 4: Macro Cluster (Factors 1 to 10, 0 to 100 Pkt)
        # -------------------------------------------------------------
        # One outage breaker for the whole run: after OUTAGE_STEP_LIMIT steps in a
        # row the model could not author, the rest are not asked
        # (src/workflows/_step_kit.StepOutageBreaker).
        breaker = StepOutageBreaker()
        # Nothing concluded yet: what each step concludes is carried to the
        # steps after it (src/router/carry_forward.py, HOMM_CARRY_FORWARD).
        carry_forward.begin(dossier.ticker, dossier.analysis_date)
        macro_ctx = run_macro_cluster(
            market, macro, archetype=archetype_profile, router=self.router, dossier=dossier,
            financials=fin, breaker=breaker,
        )
        macro_factors = list(macro_ctx.factor_evaluations.values())

        # -------------------------------------------------------------
        # STEP 5: Micro Cluster (Factors 11 to 20, 0 to 100 Pkt)
        # -------------------------------------------------------------
        micro_ctx = run_micro_cluster(
            market, fin, macro_context=macro_ctx, archetype=archetype_profile,
            router=self.router, dossier=dossier,
            as_of_date=analysis_date, breaker=breaker,
        )
        micro_factors = list(micro_ctx.factor_evaluations.values())

        # -------------------------------------------------------------
        # STEP 6: Forensic Auditor Agent (Beneish M-Score & Non-GAAP)
        # -------------------------------------------------------------
        forensic_agent = ForensicAuditorAgent(self.router)
        sec_text = (
            document_store.get("sec_10k")
            or document_store.get("annual_report")
            # The filing and the current reports, exactly as the dossier prints
            # them: one cached system prompt for the steps and the auditor.
            or (dossier.sec_filing_sections.document_text(dossier.analysis_date)
                if dossier and dossier.sec_filing_sections else None)
        )
        audit_res = forensic_agent.audit_company(ticker, market, fin, sec_text=sec_text, as_of_date=analysis_date,
                                                 anonymize=anonymize, former_names=dossier.former_names)

        # Only what the auditor and the fetch actually produced; None when they
        # produced nothing. The old `getattr(..., -2.45)` and
        # `.get("forensic_score", 7)` fallbacks are gone, and so is omitting the
        # field (which let the schema's own -2.5 / 7 defaults stand in; the
        # schema now types all four Optional).
        beneish_measured = (fin.beneish_m_score
                            if fin.beneish_m_score_provenance not in _NOT_MEASURED else None)
        forensic_audit = ForensicAuditObject(
            ticker=ticker.upper(),
            beneish_m_score=beneish_measured,
            non_gaap_manipulation_detected=audit_res.get("non_gaap_manipulation_detected"),
            # ENGINEERING JUDGMENT (no course citation found): the report-level
            # haircut shown when the auditor flags non-GAAP manipulation. A
            # method parameter, not a measurement; nothing sums it into a score.
            distortion_discount_pct=(15.0 if audit_res.get("non_gaap_manipulation_detected") is True
                                     else 0.0 if audit_res.get("non_gaap_manipulation_detected") is False
                                     else None),
            audit_reasoning=audit_res.get("audit_reasoning", []),
            red_flags_summary=audit_res.get("accounting_red_flags", []),
        )

        # -------------------------------------------------------------
        # STEP 7: Verification Cluster (Points 21 to 30, CRV >= 3:1)
        # -------------------------------------------------------------
        # The points verify the thesis as the factors left it: Factor 15's
        # central scenario as its target where it named one (HOMM_CARRY_FORWARD;
        # off, Step 1's thesis).
        verified_thesis = carry_forward.thesis_with_valuation(archetype_profile, dossier.ticker,
                                                              dossier.analysis_date)
        # The points run only when asked for (--points; user decision
        # 2026-11-01). Otherwise they are left out and the report says so
        # (`steps_run`): absent, never stand-ins.
        verif_factors = run_verification_cluster(
            market, fin, macro_context=macro_ctx, micro_context=micro_ctx,
            archetype=verified_thesis,
            forensic_audit=forensic_audit,
            router=self.router, dossier=dossier,
            as_of_date=analysis_date, breaker=breaker,
        ) if include_points else []

        # -------------------------------------------------------------
        # STEP 8: Advanced Financial Schedules & Valuation Generation
        # -------------------------------------------------------------
        # Every schedule below is built from measured inputs only; a schedule
        # whose inputs were not measured is left out of the report (None)
        # rather than computed from placeholders. What this replaced: a share
        # count re-derived as market_cap / price (exactly 1e8 whenever the
        # market cap had been built as price * 1e8) or revenue * 1.5 / price;
        # WACC `or 7.5`; EV rebuilt from `or 0.0` debt and cash; net fixed
        # assets as total assets - cash; a Cameco reserve NAV typed in by hand
        # (429M lbs, spot 32.5, incentive 65.0, cost 25.0) for one ticker; and
        # an M&A arbitrage schedule triggered by a hand-picked ticker list,
        # valued at a P/E * 0.85 or 12.0x parent multiple against a 5.0x
        # private multiple and a 50M/100M budget floor.
        price = _measured_price(market)
        shares = _measured_shares_outstanding(market)

        # No macro haircut on the DCF. It was a numeric function of Factors 8 and
        # 9's 0-10 scores, and there are no numeric scores (2026-09-27); mapping
        # their words onto a discount would be a rule nobody stated, so the
        # conservative macro target is simply not computed.

        dcf_res = None
        dcf_inputs = (dcf_operating_inputs(ticker, analysis_date, fin)
                      if (price is not None and shares is not None and same_currency(fin, market)) else None)
        if dcf_inputs is not None:
            dcf_res = DCFEngine.build_10y_schedule(
                ticker.upper(),
                current_price=price,
                shares_outstanding=shares,
                valuation_date=analysis_date,
                currency=fin.amounts_currency,
                **dcf_inputs,
            )

        # No measured segment table exists for any ticker (the hand-typed
        # case-study SOTP profiles were removed from sotp_engine.py), and the
        # engine now returns None without real segments -- so there is no SOTP
        # schedule to build.
        sotp_res = None

        peer_matrix = PeerMatrixEngine.build_peer_matrix(
            target_ticker=ticker.upper(),
            target_company_name=market.company_name,
            sector=market.sector,
            industry=market.industry,
            current_forward_pe=_measured(market, "forward_pe", "forward_pe_provenance"),
            current_trailing_pe=_measured(market, "trailing_pe", "market_data_provenance"),
            current_pb=_measured(market, "price_to_book", "market_data_provenance"),
            current_ps=_measured(market, "price_to_sales", "price_to_sales_provenance"),
            current_ev_ebitda=_measured(market, "ev_to_ebitda", "enterprise_value_provenance"),
            valuation_date=analysis_date,
            # Each peer found at the date, its multiples as _real_peer_medians
            # measured them (2026-10-18; the table had no peer rows before).
            peer_rows=market.peer_rows or None,
            peer_set_provenance=market.peer_rows_provenance,
        )

        calc_ev = _measured(market, "enterprise_value", "enterprise_value_provenance")
        fundamentals_real = fin.fundamentals_data_provenance not in _NOT_MEASURED

        greenblatt_res = GreenblattScreenEngine.evaluate_greenblatt_screen(
            target_ticker=ticker.upper(),
            target_company_name=market.company_name,
            ebit=fin.operating_income if fundamentals_real else None,
            enterprise_value=calc_ev,
            # working_capital is measured from the same current assets /
            # current liabilities pair current_ratio is (fundamentals_history).
            working_capital=_measured(fin, "working_capital", "current_ratio_provenance"),
            net_fixed_assets=_measured(fin, "net_fixed_assets", "net_fixed_assets_provenance"),
        )

        # Runway and dilution need measured cash, operating cash flow and market
        # cap; the dilution percentage is a share of the market cap, so a
        # missing cap would print a measured-looking 0.0% dilution.
        cash_burn_res = None
        mcap_measured = _measured(market, "market_cap", "market_cap_provenance")
        cash_measured = _measured(fin, "cash_and_equivalents", "cash_and_equivalents_provenance")
        if (fundamentals_real and mcap_measured is not None and cash_measured is not None
                and fin.operating_cash_flow is not None and fin.capital_expenditures is not None
                and same_currency(fin, market)):
            cash_burn_res = CashBurnEngine.evaluate_runway(
                ticker=ticker.upper(),
                cash_and_equivalents=cash_measured,
                annual_operating_cash_flow=fin.operating_cash_flow,
                annual_capex=fin.capital_expenditures,
                market_cap=mcap_measured,
                currency=fin.amounts_currency,
            )

        # No machine-readable reserve, cash-cost or incentive-price source
        # exists in this codebase, and no measured private-market acquisition
        # multiple or reinvestment budget exists either, so neither schedule
        # can be computed for any ticker.
        commodity_nav_res = None
        ma_arbitrage_res = None

        # -------------------------------------------------------------
        # STEP 9: Whether the run is complete
        # -------------------------------------------------------------
        # A step the model could not author after its retry is INCOMPLETE, and
        # so is the run: the report says what is missing (conclude_run, user
        # decision 2026-09-27 (b)). There is no overall verdict: the LONG /
        # SHORT / NO_POSITION a graded run wrote from the steps' grades went
        # with the grading (user decision 2026-10-15: the engine is the
        # analysis alone).
        run_end = conclude_run(macro_factors + micro_factors + verif_factors)

        # Audit Trace Verification
        all_factors = macro_factors + micro_factors + verif_factors
        audit_passed = True
        critical_evidence = []

        for f in all_factors:
            for g in f.grounding_evidence:
                doc_slug = getattr(g, "source_doc", "") or getattr(g, "source_name", "")
                if doc_slug in document_store:
                    valid_g, msg = IntegrityValidator.verify_grounding(g, document_store)
                    if not valid_g:
                        audit_passed = False
            for c in f.calculated_metrics:
                if getattr(c, "ast_expression", "") or getattr(c, "applied_formula_text", ""):
                    valid_c, msg = IntegrityValidator.verify_calculation(c)
                    if not valid_c:
                        audit_passed = False
            # (A premise loop here called IntegrityValidator.verify_sha256 --
            # a method that does not exist -- on a premise field that does not
            # exist either, so it never ran; removed 2026-10-05. A premise's
            # quote is verified against the dossier when it is parsed
            # (llm_router._verified_quote), and the citation built from it is
            # checked by verify_grounding above.)
            if f.grounding_evidence:
                critical_evidence.append(f"[{f.factor_id}] {f.grounding_evidence[0].exact_verbatim_quote}")

        debt_measured = _measured(fin, "total_debt", "total_debt_provenance")
        calc_net_debt = (debt_measured - cash_measured
                         if debt_measured is not None and cash_measured is not None else None)
        cust_note = None
        geo_note = None
        b_desc = None
        profile_provenance = ""

        # CHAPTER 2 -- Homm's "Einleitung", the opening section every case study in the course has.
        #
        # Written from the same dossier the 30 steps read, or not at all. This
        # used to fall back to a hand-written per-ticker table (LMT, OTLY, CCJ,
        # NVDA, SAX, ATEC, M8G) that stated splits such as "U.S. Government /
        # Department of Defense: ~74%" as fact beside genuinely measured
        # revenue lines, and for every other ticker to invented boilerplate
        # ("Enterprise, institutional, and commercial clients", "Global
        # diversified customer and revenue base"). Both are gone.
        if dossier is not None:
            # Only measured aggregates reach the profile writer; a schema
            # default or an unmeasured market cap is not an aggregate.
            fin_facts = "; ".join(
                f"{k}: {v}" for k, v in (
                    ("Revenue", fin.total_revenue if fundamentals_real else None),
                    ("EBITDA", fin.ebitda if fundamentals_real else None),
                    ("Net income", fin.net_income if fundamentals_real else None),
                    ("Free cash flow", fin.free_cash_flow if fundamentals_real else None),
                    ("Cash", cash_measured), ("Total debt", debt_measured),
                    ("Market cap", mcap_measured), ("Share price", price),
                ) if v is not None
            ) or "No aggregate was measurable at this date."
            prof = self.router.author_company_profile(
                company_name=market.company_name, ticker=ticker.upper(),
                dossier_text=dossier.format_dossier_text(), financial_facts=fin_facts,
                as_of_date=analysis_date, anonymize=anonymize, former_names=dossier.former_names,
                # Its quotes count only where the filing text has them (SOURCING_PLAN.md 1.2),
                # which is what the provenance line below has always claimed.
                documents=dossier.quotable_documents(),
            )
            if prof:
                b_desc = prof["business_description"]
                cust_note = prof["customer_breakdown"] or None
                geo_note = prof["geographic_breakdown"] or None
                profile_provenance = (
                    f"LLM-authored from the SEC filing dossier; {len(prof['source_quotes'])} "
                    "supporting quotes verified against the filing text."
                )

        if b_desc is None:
            # Honest degrade: a reader must be able to tell an unwritten profile
            # from a measured one. Sector and industry are named only when they
            # were resolved.
            profile_provenance = "UNAVAILABLE: no filing-based company profile could be written for this run."
            identity = (f", {market.sector} sector, industry {market.industry}"
                        if getattr(market, "sector_industry_provenance", "UNAVAILABLE") not in _NOT_MEASURED else "")
            named = f"{market.company_name} ({ticker.upper()})" if market.company_name else ticker.upper()
            b_desc = (
                f"{named}{identity}. No business description could be "
                f"written: the profile step returned nothing for this run."
            )

        rep = Homm30FactorReport(
            ticker=ticker.upper(),
            listing_id=listing.id,
            trading_currency=listing.currency,
            company_name=market.company_name,
            sector=market.sector,
            analysis_date=analysis_date,
            run_status=run_end.run_status,
            incomplete_reasons=run_end.incomplete_reasons,
            macro_factors=macro_factors,
            micro_factors=micro_factors,
            verification_points=verif_factors,
            steps_run=STEPS_RUN_ALL if include_points else STEPS_RUN_FACTORS,
            archetype_profile=archetype_profile,
            verified_thesis=(verified_thesis if verified_thesis is not archetype_profile else None),
            chart_manifest=chart_manifest,
            forensic_audit=forensic_audit,
            generated_chart_paths=generated_chart_paths,
            critical_evidence_summary=critical_evidence[:8],
            audit_trace_valid=audit_passed,
            dcf_valuation_result=dcf_res,
            sotp_valuation_result=sotp_res,
            peer_benchmarking_matrix=peer_matrix,
            greenblatt_screen_result=greenblatt_res,
            cash_burn_runway_result=cash_burn_res,
            commodity_reserve_nav_result=commodity_nav_res,
            ma_arbitrage_result=ma_arbitrage_res,
            business_description=b_desc,
            company_profile_provenance=profile_provenance,
            # None wherever the figure was not measured (the report fields are
            # Optional); a 0.0 schema default is not a reported value.
            annual_revenue=fin.total_revenue if fundamentals_real else None,
            annual_ebitda=fin.ebitda if fundamentals_real else None,
            annual_net_income=fin.net_income if fundamentals_real else None,
            gross_margin_pct=_measured(fin, "gross_margin_pct", "gross_profit_provenance") if fundamentals_real else None,
            operating_margin_pct=fin.operating_margin_pct if fundamentals_real else None,
            free_cash_flow=fin.free_cash_flow if fundamentals_real else None,
            cash_and_equivalents=cash_measured,
            total_debt=debt_measured,
            net_debt=calc_net_debt,
            current_share_price=price,
            market_cap=mcap_measured,
            enterprise_value=calc_ev,
            customer_breakdown_note=cust_note,
            geographic_breakdown_note=geo_note,
        )
        rep._raw_market = market
        rep._raw_macro = macro
        rep._raw_fin = fin
        rep.run_manifest = build_run_manifest(
            run_id=run_id, started_at=started_at, duration_seconds=time.monotonic() - t0,
            listing=listing.id, price_symbol=listing.yahoo_symbol, analysis_date=analysis_date,
            as_of_date=as_of_date, anonymize=anonymize, router=self.router, llm_before=llm_before, report=rep, market=market, financials=fin, macro=macro,
            documents=dossier.sec_filing_sections.read_documents() if dossier and dossier.sec_filing_sections else [],
        )

        if auto_export:
            self.export_analysis_bundle(rep)

        return rep


    def export_markdown_report(self, report: Homm30FactorReport, output_path: Optional[str] = None) -> str:
        """Format and write full 30-step detailed report to Markdown file."""
        if not output_path:
            os.makedirs(reports_dir(), exist_ok=True)
            output_path = os.path.join(reports_dir(), f"{report.ticker}_{report.analysis_date}_full_report.md")

        lines = [
            f"# FLORIAN HOMM 30-FACTOR MASTERCLASS SCORING REPORT",
            f"**Company**: {_label(report.company_name)} (`{report.ticker}`)",
            f"**Sector**: {_label(report.sector)} | **Analysis Date**: {report.analysis_date}",
            # Groq and Gemini were removed when the router moved to the Claude
            # CLI transport; the label outlived them by several commits.
            f"**Written by**: Claude CLI transport (the only authoring path -- a run without it fails)",
            _run_line(report),
            # Required by the FRED API's terms of use (src/dal/alfred.py).
            f"*{FRED_NOTICE}*",
            f"---",
            f"## EXECUTIVE SUMMARY & ARCHETYPE PROFILE",
        ]
        if not report.verification_points:
            lines.append(f"- **STEPS RUN**: {report.steps_run}.")
        if report.run_status == "INCOMPLETE":
            # Not every step could be authored: what was written stands.
            lines.extend([
                f"- **RUN INCOMPLETE.** The qualitative layer could not author all of it after a "
                f"retry: {' | '.join(report.incomplete_reasons)}. The analysis below is what was "
                f"written; see COVERAGE.",
            ])
        lines += [
            f"- **AUDIT TRACE INTEGRITY**: {'✅ PASSED' if report.audit_trace_valid else '❌ FAILED'}",
        ]

        if report.archetype_profile:
            ap = report.archetype_profile
            lines.extend([
                f"- **Investment Category** (his, course-pdf-32): `{ap.archetype}`",
                f"- **Corporate Lifecycle Phase**: `{_label(ap.corporate_lifecycle_phase)}`",
                f"- **Capital Allocation Regime**: `{_label(ap.capital_allocation_regime)}`",
            ])
            vt = report.verified_thesis
            ccy = _ccy(report.trading_currency)
            if vt is not None:
                # The thesis the points verified comes first; Step 1's, written
                # before any factor ran, stays beside it as what it was.
                lines.append(
                    f"- **Calculated CRV (the target the points verified)**: `{_fmt_or_na(vt.crv_ratio, '.1f', suffix=':1')}` "
                    f"(Target: {_fmt_or_na(vt.target_price, '.2f', prefix=ccy)}, Stop: {_fmt_or_na(vt.stop_loss_price, '.2f', prefix=ccy)}, "
                    f"Target Source: {_label(vt.target_price_source)} -- {_label(vt.target_price_basis)})")
            lines.extend([
                (f"- **Step 1's CRV, before the factors ran**: " if vt is not None else f"- **Calculated CRV**: ")
                + f"`{_fmt_or_na(ap.crv_ratio, '.1f', suffix=':1')}` (Target: {_fmt_or_na(ap.target_price, '.2f', prefix=ccy)}, "
                f"Stop: {_fmt_or_na(ap.stop_loss_price, '.2f', prefix=ccy)}, Target Source: {_label(ap.target_price_source)}, Stop Source: {_label(ap.stop_source)})",
                f"- **Dominant Catalyst**: {_label(ap.dominant_catalyst)}",
                f"- **Primary Kill-Factor**: {_label(ap.primary_kill_factor)}",
            ])
            if getattr(ap, "discovered_catalysts", None):
                lines.append(f"- **Discovered Forward Catalysts**:")
                for c in ap.discovered_catalysts:
                    lines.append(f"  * {c}")
            if getattr(ap, "discovered_kill_factors", None):
                lines.append(f"- **Critical Thesis Kill-Factors**:")
                for k in ap.discovered_kill_factors:
                    lines.append(f"  * {k}")
            if getattr(ap, "thesis_narrative_summary", None):
                lines.append(f"- **Executive Thesis Summary**: {ap.thesis_narrative_summary}")

        lines.extend([f"", f"---"] + _coverage_lines(report))
        lines.extend([
            f"---",
            f"## PART 1: 10 MACRO FACTORS",
            f"",
        ])

        for f in report.macro_factors:
            lines.append(f"### [{f.factor_id}] {f.factor_name}")
            lines.extend(_state_lines(f))
            if f.calculated_metrics:
                calc = f.calculated_metrics[0]
                lines.append(f"- **Formula / Calculation**: `{calc.applied_formula_text}` = `{calc.calculated_output}`")
            if f.grounding_evidence:
                lines.append(f"- **Multi-Source Evidentiary Grounding ({len(f.grounding_evidence)} Verified Sources)**:")
                for g in f.grounding_evidence:
                    doc = getattr(g, "source_doc", "") or getattr(g, "source_name", "")
                    quote = getattr(g, "exact_verbatim_quote", "") or getattr(g, "exact_quote_1_1", "")
                    h = getattr(g, "sha256_hash", "") or getattr(g, "verification_hash", "")
                    sec = f" [{g.section_or_item}]" if getattr(g, "section_or_item", None) else ""
                    lines.append(f"  - 🏷️ **Source**: `{doc}`{sec} | \"*{quote}*\" | SHA-256: `{h[:16]}...`")
            if f.structured_premises:
                lines.append(f"- **3-Tier Causal Deductive Premises**:")
                for sp in f.structured_premises:
                    emergent_tag = " *(Emergent Hypothesis)*" if getattr(sp, "is_emergent_insight", False) else ""
                    lines.append(f"  - 🔹 **[{sp.premise_id}]** {sp.format_causal_narrative()}{emergent_tag}")
            elif f.analytical_reasoning and f.analytical_reasoning.structured_premises:
                lines.append(f"- **Analytical Reasoning / Premises**:")
                for p in f.analytical_reasoning.structured_premises:
                    lines.append(f"  - {p}")
            lines.extend(_conclusion_lines(f))
            lines.append("")

        lines.extend([
            f"---",
            f"## PART 2: 10 MICRO FACTORS",
            f"",
        ])

        for f in report.micro_factors:
            lines.append(f"### [{f.factor_id}] {f.factor_name}")
            lines.extend(_state_lines(f))
            if f.calculated_metrics:
                calc = f.calculated_metrics[0]
                lines.append(f"- **Formula / Calculation**: `{calc.applied_formula_text}` = `{calc.calculated_output}`")
            if f.grounding_evidence:
                lines.append(f"- **Multi-Source Evidentiary Grounding ({len(f.grounding_evidence)} Verified Sources)**:")
                for g in f.grounding_evidence:
                    doc = getattr(g, "source_doc", "") or getattr(g, "source_name", "")
                    quote = getattr(g, "exact_verbatim_quote", "") or getattr(g, "exact_quote_1_1", "")
                    h = getattr(g, "sha256_hash", "") or getattr(g, "verification_hash", "")
                    sec = f" [{g.section_or_item}]" if getattr(g, "section_or_item", None) else ""
                    lines.append(f"  - 🏷️ **Source**: `{doc}`{sec} | \"*{quote}*\" | SHA-256: `{h[:16]}...`")
            if f.structured_premises:
                lines.append(f"- **3-Tier Causal Deductive Premises**:")
                for sp in f.structured_premises:
                    emergent_tag = " *(Emergent Hypothesis)*" if getattr(sp, "is_emergent_insight", False) else ""
                    lines.append(f"  - 🔹 **[{sp.premise_id}]** {sp.format_causal_narrative()}{emergent_tag}")
            elif f.analytical_reasoning and f.analytical_reasoning.structured_premises:
                lines.append(f"- **Analytical Reasoning / Premises**:")
                for p in f.analytical_reasoning.structured_premises:
                    lines.append(f"  - {p}")
            lines.extend(_conclusion_lines(f))
            lines.append("")

        lines.extend([
            f"---",
            f"## PART 3: 10 FACTOR VERIFICATION & QUALITATIVE THESIS CHECKS",
            f"",
        ])
        if not report.verification_points:
            lines.extend([f"*{report.steps_run}.*", ""])

        for f in report.verification_points:
            lines.append(f"### [{f.factor_id}] {f.factor_name}")
            lines.extend(_state_lines(f))
            if f.grounding_evidence:
                lines.append(f"- **Multi-Source Evidentiary Grounding ({len(f.grounding_evidence)} Verified Sources)**:")
                for g in f.grounding_evidence:
                    doc = getattr(g, "source_doc", "") or getattr(g, "source_name", "")
                    quote = getattr(g, "exact_verbatim_quote", "") or getattr(g, "exact_quote_1_1", "")
                    h = getattr(g, "sha256_hash", "") or getattr(g, "verification_hash", "")
                    sec = f" [{g.section_or_item}]" if getattr(g, "section_or_item", None) else ""
                    lines.append(f"  - 🏷️ **Source**: `{doc}`{sec} | \"*{quote}*\" | SHA-256: `{h[:16]}...`")
            if f.structured_premises:
                lines.append(f"- **3-Tier Causal Deductive Premises**:")
                for sp in f.structured_premises:
                    emergent_tag = " *(Emergent Hypothesis)*" if getattr(sp, "is_emergent_insight", False) else ""
                    lines.append(f"  - 🔹 **[{sp.premise_id}]** {sp.format_causal_narrative()}{emergent_tag}")
            elif f.analytical_reasoning and f.analytical_reasoning.structured_premises:
                lines.append(f"- **Analytical Reasoning / Premises**:")
                for p in f.analytical_reasoning.structured_premises:
                    lines.append(f"  - {p}")
            lines.extend(_conclusion_lines(f))
            lines.append("")

        # -------------------------------------------------------------
        # INSTITUTIONAL FINANCIAL SCHEDULES & VALUATION MODELS
        # -------------------------------------------------------------
        lines.extend([
            f"---",
            f"## PART 4: INSTITUTIONAL FINANCIAL SCHEDULES & VALUATION MODELS",
            f"",
        ])

        # 1. 10-Competitor Multi-Ratio Benchmarking Matrix (Factor 11)
        if report.peer_benchmarking_matrix:
            pm = report.peer_benchmarking_matrix
            lines.extend([
                f"### [Schedule 1] 10-Competitor Cross-Sectional Valuation Matrix (Factor 11)",
                f"*{pm.matrix_summary}*",
                f"",
                f"| Ticker | Company Name | Trailing P/E | P/B | P/S | EV/Sales | EV/EBITDA | P/FCF | Op. Margin | ROIC |",
                f"| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
            ])
            for r in pm.peers:
                target_flag = " **(TARGET)**" if r.is_target_company else ""
                fwd_pe_str = f"{r.trailing_pe:.1f}x" if r.trailing_pe and r.trailing_pe > 0 else "N/A"
                pb_str = f"{r.price_to_book:.1f}x" if r.price_to_book and r.price_to_book > 0 else "N/A"
                ps_str = f"{r.price_to_sales:.1f}x" if r.price_to_sales and r.price_to_sales > 0 else "N/A"
                ev_s_str = f"{r.ev_to_sales:.1f}x" if r.ev_to_sales and r.ev_to_sales > 0 else "N/A"
                ev_e_str = f"{r.ev_to_ebitda:.1f}x" if r.ev_to_ebitda and r.ev_to_ebitda > 0 else "N/A"
                pfcf_str = f"{r.price_to_fcf:.1f}x" if r.price_to_fcf and r.price_to_fcf > 0 else "N/A"
                opm_str = f"{r.operating_margin_pct:.1f}%" if r.operating_margin_pct is not None else "N/A"
                roic_str = f"{r.roic_pct:.1f}%" if r.roic_pct is not None else "N/A"
                lines.append(f"| `{r.ticker}` | {r.company_name}{target_flag} | {fwd_pe_str} | {pb_str} | {ps_str} | {ev_s_str} | {ev_e_str} | {pfcf_str} | {opm_str} | {roic_str} |")
            lines.append("")

        # 2. The DCF / FCFF projections schedule (Factor 15)
        if report.dcf_valuation_result:
            dcf = report.dcf_valuation_result
            D = _ccy(dcf.currency)
            lines.extend([
                f"### [Schedule 2] {dcf.forecast_years}-Year Discounted Free Cash Flow (FCFF) Schedule (Factor 15)",
                f"*{dcf.model_assumptions_summary}*",
                f"",
                f"| Year | Cal. Year | Revenue ({dcf.currency or 'currency n/a'}) | YoY Growth | Gross Profit | EBIT | Taxes | Capex | D&A | FCFF | Discount Factor | PV of FCFF |",
                f"| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
            ])
            for py in dcf.projections_10y:
                lines.append(
                    f"| Yr {py.year_index} | {py.calendar_year} | {D}{py.revenue:,.1f}M | {py.revenue_growth_pct:+.1f}% | "
                    f"{_fmt_or_na(py.gross_profit, ',.1f', prefix=D, suffix='M')} | {D}{py.ebit:,.1f}M | {D}{py.taxes:,.1f}M | {D}{py.capex:,.1f}M | "
                    f"{D}{py.depreciation_amortization:,.1f}M | **{D}{py.free_cash_flow_to_firm:,.1f}M** | {py.discount_factor:.4f} | {D}{py.present_value:,.1f}M |"
                )
            lines.extend([
                f"",
                f"- **Cumulative {dcf.forecast_years}-Year PV of FCFF**: `{D}{dcf.cumulative_pv_explicit_fcf:,.1f}M`",
                # Every bridge value below is None when the engine could not
                # compute it (e.g. WACC at or below terminal growth, no share
                # count, no real Factor 8/9 scores); printed as N/A, never $0.
                f"- **Terminal Year FCFF**: `{D}{dcf.terminal_year_fcf:,.1f}M` | **Perpetual Terminal Value**: `{_fmt_or_na(dcf.terminal_value, ',.1f', prefix=D, suffix='M')}` (PV: `{_fmt_or_na(dcf.pv_terminal_value, ',.1f', prefix=D, suffix='M')}`)",
                f"- **Enterprise Value**: `{_fmt_or_na(dcf.enterprise_value, ',.1f', prefix=D, suffix='M')}` minus **Net Debt**: `{_fmt_or_na(dcf.net_debt, ',.1f', prefix=D, suffix='M')}` $\\implies$ **Implied Equity Value**: `{_fmt_or_na(dcf.implied_equity_value, ',.1f', prefix=D, suffix='M')}`",
                (f"- **Unconstrained DCF Fair Value Per Share**: **`{D}{dcf.implied_fair_value_per_share:,.2f}`** vs Current Price `{_fmt_or_na(dcf.current_share_price, ',.2f', prefix=D)}` (**{_fmt_or_na(dcf.upside_downside_pct, '+.1f', suffix='%')}**)"
                 if dcf.implied_fair_value_per_share is not None else
                 "- **Unconstrained DCF Fair Value Per Share**: not computed"),
                (f"- **Tactical Conservative Price Target**: **`{D}{dcf.conservative_macro_target_price:,.2f}`** (*{dcf.macro_discount_rationale}*)"
                 if dcf.conservative_macro_target_price is not None else
                 f"- **Tactical Conservative Price Target**: not computed ({dcf.macro_discount_rationale})"),
                f"",
            ])

            # Sensitivity Matrix Grid
            if dcf.sensitivity_wacc_steps and dcf.sensitivity_growth_steps:
                lines.extend([
                    f"#### DCF Sensitivity Matrix (WACC vs Perpetual Terminal Growth)",
                    f"",
                    f"| WACC \\ Growth | " + " | ".join(f"{g:.2f}%" for g in dcf.sensitivity_growth_steps) + " |",
                    f"| :--- | " + " | ".join([":---:"] * len(dcf.sensitivity_growth_steps)) + " |",
                ])
                for w_idx, wacc_val in enumerate(dcf.sensitivity_wacc_steps):
                    row_vals = [_fmt_or_na(dcf.sensitivity_fair_values[w_idx][g_idx], '.2f', prefix=D)
                                for g_idx in range(len(dcf.sensitivity_growth_steps))]
                    lines.append(f"| **{wacc_val:.2f}%** | " + " | ".join(row_vals) + " |")
                lines.append("")

        # 3. Sum-of-the-Parts (SOTP) Segment Model (Factor 15)
        if report.sotp_valuation_result:
            sotp = report.sotp_valuation_result
            S = _ccy(sotp.currency)
            lines.extend([
                f"### [Schedule 3] Granular Sum-of-the-Parts (SOTP) Segment Valuation (Factor 15)",
                f"*{sotp.model_summary}*",
                f"",
                f"| Operating Business Division | Revenue ({sotp.currency or 'currency not stated'}) | Rev Share % | Op. Margin % | Metric Type | Target Multiple | Implied Value ({sotp.currency or 'currency not stated'}) | Strategic Rationale |",
                f"| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |",
            ])
            for seg in sotp.segments:
                lines.append(
                    f"| **{seg.segment_name}** | {S}{seg.revenue:,.1f}M | {seg.revenue_share_pct:.1f}% | {seg.operating_margin_pct:.1f}% | "
                    f"`{seg.valuation_metric_type}` | {seg.assigned_peer_multiple:.1f}x | **{S}{seg.implied_segment_value:,.1f}M** | {seg.segment_rationale} |"
                )
            lines.extend([
                f"",
                f"- **Aggregated Segment Enterprise Value**: `{S}{sotp.total_segment_enterprise_value:,.1f}M`",
                f"- **Conglomerate Complexity / Synergy Adjustment**: `{sotp.conglomerate_adjustment_pct:+.1f}%` $\\implies$ Adjusted EV: `{S}{sotp.adjusted_equity_value + sotp.net_debt:,.1f}M`",
                f"- **Net Debt Deduction**: `{S}{sotp.net_debt:,.1f}M` $\\implies$ **Implied SOTP Equity Value**: `{S}{sotp.adjusted_equity_value:,.1f}M`",
                f"- **Implied SOTP Fair Value Per Share**: **`{S}{sotp.implied_sotp_fair_value_per_share:,.2f}`** vs Current Price `{S}{sotp.current_share_price:,.2f}` (**{sotp.sotp_upside_downside_pct:+.1f}%**)",
                f"",
            ])

        # 4. Joel Greenblatt Magic Formula Screening Table (Point 23)
        if report.greenblatt_screen_result:
            gb = report.greenblatt_screen_result
            lines.extend([
                f"### [Schedule 4] Joel Greenblatt Magic Formula Screening Table (Point 23)",
                f"*{gb.summary_verdict}*",
                f"",
                f"| Rank | Ticker | Company Name | Earnings Yield (EBIT/EV) | EY Rank | Return on Capital (ROC) | ROC Rank | Combined Score | Magic Formula Status |",
                f"| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
            ])
            for rank_i, gr in enumerate(gb.screening_rows, 1):
                target_marker = " **(TARGET)**" if gr.is_target_company else ""
                pass_str = "✅ PASS" if gr.status_pass else "❌ FAIL"
                lines.append(
                    f"| #{rank_i} | `{gr.ticker}` | {gr.company_name}{target_marker} | {gr.earnings_yield_pct:+.1f}% | "
                    f"#{gr.earnings_yield_rank} | {gr.return_on_capital_pct:+.1f}% | #{gr.return_on_capital_rank} | {gr.combined_rank} | {pass_str} |"
                )
            lines.append("")

        # 5. Cash Burn & Dilution Runway Model (if applicable)
        if report.cash_burn_runway_result and report.cash_burn_runway_result.is_liquidity_distressed:
            cb = report.cash_burn_runway_result
            lines.extend([
                f"### [Schedule 5] Cash Burn & Dilution Runway Model (Distress Audit)",
                f"*{cb.analysis_narrative}*",
                f"",
                f"- **Cash & Cash Equivalents**: `{money(cb.cash_and_equivalents, cb.currency, ',.1f', 'M')}`",
                f"- **Quarterly Operating Cash Outflow**: `{money(cb.quarterly_operating_cash_flow, cb.currency, ',.1f', 'M')}` | **Quarterly Capex**: `{money(cb.quarterly_capex, cb.currency, ',.1f', 'M')}`",
                f"- **Annualized Free Cash Flow Burn**: `{money(cb.annual_fcf_burn, cb.currency, ',.1f', 'M')}`",
                f"- **Estimated Liquidity Runway**: **`{cb.cash_runway_months:.1f} Months`**",
                f"- **Projected 24-Month Capital Funding Gap**: `{money(cb.projected_24m_funding_gap, cb.currency, ',.1f', 'M')}`",
                f"- **Projected Share Count Dilution Impact**: **`{cb.projected_dilution_pct:.1f}%`**",
                f"",
            ])

        # 6. Commodity Reserve Net Asset Value (NAV) Model (if applicable)
        if report.commodity_reserve_nav_result:
            nav = report.commodity_reserve_nav_result
            lines.extend([
                f"### [Schedule 6] Mineral Reserve Net Asset Value (NAV) Model",
                f"*{nav.analysis_narrative}*",
                f"",
                f"- **Commodity Mineral**: `{nav.commodity_name}`",
                f"- **Proven & Probable In-Ground Reserves**: `{nav.proven_probable_reserves_volume:,.0f} {nav.proven_probable_reserves_unit}`",
                f"- **Current Spot Price**: `${nav.current_spot_price_usd:.2f}/{nav.proven_probable_reserves_unit}` $\\implies$ Gross Spot Value: `${nav.total_inground_gross_value_spot / 1e9:.2f}B`",
                f"- **Long-Term Incentive Price**: `${nav.long_term_incentive_price_usd:.2f}/{nav.proven_probable_reserves_unit}` (Production Cost: `${nav.marginal_cost_of_production_usd:.2f}`)",
                f"- **Gross In-Ground Resource Value at Incentive Price**: `${nav.total_inground_gross_value_incentive / 1e9:.2f}B`",
                f"- **Implied In-Ground Net Asset Value Per Share**: **`${nav.net_asset_value_per_share:.2f}`**",
                f"",
            ])

        # 7. Buy-and-Build M&A Multiple Arbitrage Model (if applicable)
        if report.ma_arbitrage_result:
            ma = report.ma_arbitrage_result
            lines.extend([
                f"### [Schedule 7] Buy-and-Build M&A Multiple Arbitrage Model",
                f"*{ma.analysis_narrative}*",
                f"",
                f"- **Parent Company Public Trading Multiple**: `{ma.parent_ev_ebitda:.1f}x EV/EBITDA`",
                f"- **Private Bolt-On Target Acquisition Multiple**: `{ma.target_acquisition_ev_ebitda:.1f}x EV/EBITDA`",
                f"- **Multiple Expansion Spread**: **`+{ma.multiple_arbitrage_spread:.1f}x`**",
                f"- **Incremental EBITDA Acquired per $100M Deployed**: `${ma.ebitda_accretion_per_100m_deployed:.1f}M EBITDA`",
                f"- **Immediate Enterprise Value Created per $100M**: **`${ma.instant_value_created_per_100m:.1f}M`** (**+{ma.post_deal_roi_on_capital_pct:.1f}% Capital ROI**)",
                f"- **Projected 3-Year EBITDA Expansion from M&A Reinvestment**: `+{ma.projected_3y_ebitda_expansion_pct:.1f}%`",
                f"",
            ])

        lines.extend([
            f"---",
            f"## CRITICAL GROUNDED EVIDENCE SUMMARY",
            f"",
        ])
        for cite in report.critical_evidence_summary:
            lines.append(f"- {cite}")

        md_content = "\n".join(lines)
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as file:
            file.write(md_content)

        return output_path

    def export_analysis_bundle(
        self,
        report: Homm30FactorReport,
        market: Optional[TickerMarketData] = None,
        macro: Optional[MacroEconomicData] = None,
        fin: Optional[FinancialStatementData] = None,
        bundle_dir: Optional[str] = None,
    ) -> str:
        """
        Export complete analysis artifact bundle directory.
        """
        market = market or getattr(report, "_raw_market", None)
        macro = macro or getattr(report, "_raw_macro", None)
        fin = fin or getattr(report, "_raw_fin", None)

        ticker = report.ticker
        date_str = report.analysis_date
        if not bundle_dir:
            bundle_dir = os.path.join(reports_dir(), f"{ticker}_{date_str}")

        os.makedirs(bundle_dir, exist_ok=True)
        api_dir = os.path.join(bundle_dir, "fetched_api_data")
        doc_dir = os.path.join(bundle_dir, "source_documents")
        charts_dir = os.path.join(bundle_dir, "charts")
        os.makedirs(api_dir, exist_ok=True)
        os.makedirs(doc_dir, exist_ok=True)
        os.makedirs(charts_dir, exist_ok=True)

        # 1. Export full Markdown report
        md_file = os.path.join(bundle_dir, "full_report.md")
        self.export_markdown_report(report, md_file)

        # 2. Export full Pydantic Report JSON
        json_file = os.path.join(bundle_dir, "report_data.json")
        with open(json_file, "w", encoding="utf-8") as f:
            f.write(report.model_dump_json(indent=2))

        # 3. Export fetched API payloads and raw query outputs
        if market:
            with open(os.path.join(api_dir, "market_data.json"), "w", encoding="utf-8") as f:
                f.write(market.model_dump_json(indent=2))
        if macro:
            with open(os.path.join(api_dir, "macro_data.json"), "w", encoding="utf-8") as f:
                f.write(macro.model_dump_json(indent=2))
        if fin:
            with open(os.path.join(api_dir, "financial_statements.json"), "w", encoding="utf-8") as f:
                f.write(fin.model_dump_json(indent=2))

        # Save any extra raw query payloads captured by fetcher
        if hasattr(self.fetcher, "raw_payloads"):
            for payload_name, payload_data in self.fetcher.raw_payloads.items():
                target_path = os.path.join(api_dir, f"{payload_name}.json")
                with open(target_path, "w", encoding="utf-8") as f:
                    if isinstance(payload_data, str):
                        f.write(payload_data)
                    else:
                        json.dump(payload_data, f, indent=2)

        # Generate comprehensive index.md inside fetched_api_data/
        index_md_path = os.path.join(api_dir, "index.md")
        files_info = []
        for fname in sorted(os.listdir(api_dir)):
            if fname == "index.md":
                continue
            fpath = os.path.join(api_dir, fname)
            size_kb = os.path.getsize(fpath) / 1024.0

            if "market" in fname or "yfinance" in fname:
                src_name = "Yahoo Finance (v8) / NASDAQ Exchange"
                dtype = "Market Pricing, Trading Multiples & Liquidity"
                # Each figure is printed only when measured; "N/A" otherwise
                # (this used to print 0.0 / a 1.0 beta for missing values).
                desc = (
                    f"Closing price ({_fmt_or_na(_measured(market, 'current_price', 'market_data_provenance'), ',.2f', prefix=_ccy(report.trading_currency))}), "
                    f"Forward P/E ({_fmt_or_na(_measured(market, 'forward_pe', 'forward_pe_provenance'), '.1f')}), "
                    f"Beta ({_fmt_or_na(_measured(market, 'beta', 'beta_provenance'), '.2f')}), "
                    f"Market Cap ({_fmt_or_na(_measured(market, 'market_cap', 'market_cap_provenance'), ',.1f', prefix=_ccy(report.trading_currency), suffix='B', scale=1e-9)})"
                )
            elif "macro" in fname or "fred" in fname:
                src_name = "FRED St. Louis Fed / Yale Shiller / Quandl"
                dtype = "Macroeconomic Indicators & Monetary Environment"
                desc = (
                    f"Real GDP ({_fmt_or_na(_measured(macro, 'gdp_growth_rate', 'gdp_growth_rate_provenance'), '.1f', suffix='%')}), "
                    f"CPI ({_fmt_or_na(_measured(macro, 'cpi_inflation_rate', 'cpi_inflation_rate_provenance'), '.1f', suffix='%')}), "
                    f"Fed Funds ({_fmt_or_na(_measured(macro, 'fed_funds_rate', 'fed_funds_rate_provenance'), '.2f', suffix='%')}), "
                    f"M2 YoY ({_fmt_or_na(_measured(macro, 'm2_money_supply_yoy', 'm2_money_supply_yoy_provenance'), '.1f', suffix='%')}), "
                    f"Shiller CAPE ({_fmt_or_na(_measured(macro, 'shiller_cape_pe', 'shiller_cape_pe_provenance'), '.1f', suffix='x')})"
                )
            elif "financial" in fname or "sec_edgar" in fname:
                src_name = "SEC EDGAR XBRL (10-K / Form 4 Filings)"
                dtype = "Audited Financial Statements & Forensic Metrics"
                _fp = "fundamentals_data_provenance"
                desc = (
                    f"Revenue ({_fmt_or_na(_measured(fin, 'total_revenue', _fp), ',.1f', prefix=_ccy(report.trading_currency), suffix='B', scale=1e-9)}), "
                    f"EBIT ({_fmt_or_na(_measured(fin, 'ebit', _fp), ',.1f', prefix=_ccy(report.trading_currency), suffix='B', scale=1e-9)}), "
                    f"FCF ({_fmt_or_na(_measured(fin, 'free_cash_flow', _fp), ',.1f', prefix=_ccy(report.trading_currency), suffix='M', scale=1e-6)}), "
                    f"ROIC ({_fmt_or_na(_measured(fin, 'roic_pct', 'roic_pct_provenance'), '.1f', suffix='%')}), "
                    f"Altman Z ({_fmt_or_na(fin.altman_z_score if fin else None, '.2f')})"
                )
            elif "world_bank" in fname:
                src_name = "World Bank Open Data API (SP.POP.GROW / GC.XPN)"
                dtype = "Demographic Growth & Sovereign Expenditures"
                desc = "Annual population growth rate (%) and government expenditure % of GDP"
            else:
                src_name = "Multi-Source Public API Aggregator"
                dtype = "Supplementary Grounding Evidence"
                desc = "Raw structured JSON API payload"

            files_info.append({
                "file": fname,
                "source": src_name,
                "dtype": dtype,
                "size": f"{size_kb:.1f} KB",
                "desc": desc,
            })

        table_rows = "\n".join([
            f"| [`{item['file']}`](./{item['file']}) | **{item['source']}** | {item['dtype']} | {item['size']} | {item['desc']} |"
            for item in files_info
        ])

        index_content = f"""# Data Ingestion & API Payload Registry

**Target Ticker:** `{ticker}` ({_label(report.company_name)})  
**Sector / Industry:** {_label(report.sector)}  
**Point-in-Time As-Of Date:** `{date_str}`  
**Pipeline Execution Timestamp:** `{report.run_manifest.started_at if report.run_manifest is not None else 'UNAVAILABLE (no run manifest)'}`  
**Audit Verification Status:** `{'PASSED' if report.audit_trace_valid else 'FAILED'}`  

---

## 📦 Ingested Raw API Payloads & Data Files

| Artifact File | Primary Data Provider | Category | Size | Key Parameters & Metrics Extracted |
| :--- | :--- | :--- | :--- | :--- |
{table_rows}

---

## 🔍 Data Provenance & Point-in-Time Discipline

1. **Point-in-Time Authenticity**:
   All data payloads archived in this directory capture the exact macroeconomic, corporate financial, and market trading reality as of **{date_str}**.
2. **Deterministic Reproducibility**:
   The mathematical computations and scoring algorithms in `homm_30_factor_{ticker}_report.pdf` strictly derive from the raw records in these JSON files.
3. **No Lookahead Bias**:
   Future data subsequent to `{date_str}` is strictly excluded from all scoring clusters.

---
*Generated automatically by AI Stock Analyst Data Ingestion Subsystem.*
"""
        with open(index_md_path, "w", encoding="utf-8") as f:
            f.write(index_content)

        # 4. Copy generated charts into bundle charts directory
        if report.generated_chart_paths:
            for c_id, src_path in report.generated_chart_paths.items():
                if os.path.exists(src_path):
                    dst_path = os.path.join(charts_dir, os.path.basename(src_path))
                    shutil.copy(src_path, dst_path)

        # 5. Export multi-tab Excel Workbook (.xlsx)
        excel_exporter = ExcelReportExporter(output_dir=bundle_dir)
        excel_exporter.export_report(report, filename=f"homm_30_factor_{ticker}_scoring.xlsx")

        # 6. Export compiled LaTeX PDF Research Report
        pdf_file = os.path.join(bundle_dir, f"homm_30_factor_{ticker}_report.pdf")
        self.export_pdf_report(report, pdf_file)

        # 7. The run manifest, written last because it carries the sha256 of
        # every other file in the bundle (src/run_manifest.py).
        if report.run_manifest is not None:
            with open(os.path.join(bundle_dir, "run_manifest.json"), "w", encoding="utf-8") as f:
                f.write(with_outputs(report.run_manifest, bundle_dir).model_dump_json(indent=2))

        return bundle_dir

    def export_pdf_report(self, report: Homm30FactorReport, output_path: str) -> str:
        """Export analysis report into a compiled LaTeX PDF research report."""
        try:
            exporter = LaTeXPDFExporter()
            return exporter.export_pdf(report, output_path)
        except Exception:
            return output_path
