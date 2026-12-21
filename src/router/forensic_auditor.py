"""
Forensic Short-Seller Auditor Agent, running on the Claude CLI via LLMRouter.
Performs deep 10-K audit checks for Non-GAAP earnings manipulation, debt distress, and goodwill traps.
"""

import json
import logging
from typing import Optional, Dict, Any, Sequence
from ..schemas.screening import BENEISH_MANIPULATION_THRESHOLD
from .llm_router import LLMRouter
from .masking import MASK_TICKER, Mask
from ..dal.models import TickerMarketData, FinancialStatementData
from ..dal.fx import money
from ..dal.sec_text_fetcher import FILING_TEXT_BEGIN, FILING_TEXT_END

logger = logging.getLogger(__name__)


class ForensicAuditorAgent:
    """Agent that performs AI forensic short-seller audits on SEC filing text and financials."""

    def __init__(self, router: Optional[LLMRouter] = None):
        self.router = router or LLMRouter()

    def audit_company(
        self,
        ticker: str,
        market: TickerMarketData,
        fin: FinancialStatementData,
        sec_text: Optional[str] = None,
        as_of_date: Optional[str] = None,
        anonymize: bool = False,
        former_names: Sequence[str] = (),
    ) -> Dict[str, Any]:
        """
        Executes deep AI forensic audit on company financial statements and SEC text.

        Its findings reach Points 21-30, so it is masked like them when the run
        is anonymised (src/router/masking.py), and cached like them
        (2026-10-07): until then it was the one model call of a run that was
        asked afresh every time, so a rerun from a warm cache still changed
        what the verification points read.

        Returns:
            Dict containing non_gaap_manipulation_detected (bool), accounting_red_flags
            (list) and audit_reasoning (list) -- findings, not a grade. Until 2026-10-18 it
            also asked the model for a 0-10 "Forensic Accounting Score", printed into
            every report: a grade, which the engine gives nowhere else (rule 3).
        """
        if not self.router.is_llm_available():
            return self._fallback_forensic_audit(fin, sec_text=sec_text)

        mask = Mask(getattr(market, "company_name", None), ticker, former_names, as_of_date=as_of_date) if anonymize else None
        v = _measured_inputs(fin)
        prompt = f"""You are Florian Homm's Senior Forensic Short-Seller Auditor.
Perform a strict forensic accounting audit for stock: {MASK_TICKER if mask else ticker}.

FINANCIAL METRICS PROVIDED (UNAVAILABLE = not measured for this filer/date; do not assume a value):
- Total Revenue: {_amount(v['revenue'], fin.amounts_currency)}
- Operating Income (GAAP): {_amount(v['operating_income'], fin.amounts_currency)}
- Net Income (GAAP): {_amount(v['net_income'], fin.amounts_currency)}
- Operating Cash Flow: {_amount(v['operating_cash_flow'], fin.amounts_currency)}
- Free Cash Flow: {_amount(v['free_cash_flow'], fin.amounts_currency)}
- Total Assets: {_amount(v['total_assets'], fin.amounts_currency)}
- Total Debt: {_amount(v['total_debt'], fin.amounts_currency)}
- Off-Balance-Sheet Debt / Leases: {_amount(v['off_balance_sheet_debt'], fin.amounts_currency)}
- Beneish M-Score: {_num(v['beneish'], '.2f')} (Manipulator threshold > -2.22, course-pdf-30 p.87)
- Non-GAAP EBITDA Add-Backs %: {_num(v['non_gaap'], '.1f', '%')}
- Retained Earnings: {_amount(v['retained_earnings'], fin.amounts_currency)}
- Operating Margin (consolidated, GAAP): {_num(v['operating_margin'], '.1f', '%')}
- ROIC: {_num(v['roic'], '.1f', '%')}
- Debt-to-Equity Ratio: {_num(v['debt_to_equity'], '.2f', 'x')}
- Cash-to-Debt Ratio: {_num(v['cash_to_debt'], '.2f', 'x')}

FORENSIC AUDIT INSTRUCTIONS:
1. Non-GAAP Earnings Manipulation Check: Check Beneish M-Score and non-GAAP add-backs. If M-Score > -2.22 or add-backs > 20%, set "non_gaap_manipulation_detected": true.
2. Solvency & Debt Distress Check: Compare Total Debt + Off-Balance-Sheet Debt vs Equity & Cash. If off-balance-sheet debt > 500M or Debt-to-Equity is high (above 2.0x), flag extreme debt distress in accounting_red_flags.
3. Capital Allocation Check: Is ROIC negative or consistently below cost of capital (WACC)?


Return ONLY strict JSON format with keys:
- "non_gaap_manipulation_detected": boolean
- "accounting_red_flags": list of strings
- "audit_reasoning": list of strings
"""

        if sec_text:
            payload = sec_text   # the whole filing; it used to be its first 40,000 characters
            # Between the dossier's markers: the router sends it as the same
            # system prompt the steps use, read from the prompt cache.
            prompt += (f"\n\nRAW SEC 10-K FILING TEXT PAYLOAD:{FILING_TEXT_BEGIN}"
                       f"{mask.apply(payload) if mask else payload}{FILING_TEXT_END}")

        # One CLI call at the default tier; a failure retries once at the cheap
        # tier rather than giving up, since a forensic read is short and
        # structured enough that the smaller model is a reasonable second pass.
        # Only a usable answer is cached, as for the steps.
        cache = self.router.step_cache
        res = cache.get(ticker, as_of_date, "Forensic", prompt)
        if _usable(res):
            self.router.cache_hits += 1
            self.router._log_step("Forensic", prompt, self.router.TIER_DEFAULT, "cache")
        else:
            tier = self.router.TIER_DEFAULT
            res = self.router._call_cli(
                prompt,
                "You are a forensic accounting analyst. Output valid JSON only.",
                tier=tier,
            )
            if not res:
                tier = self.router.TIER_CHEAP
                res = self.router._call_cli(
                    prompt,
                    "You are a forensic accounting analyst. Output valid JSON only.",
                    tier=tier,
                )
            usable = _usable(res)
            self.router._log_step("Forensic", prompt, tier, "model" if usable else "no_usable_answer")
            if usable and res is not None:
                cache.put(ticker, as_of_date, "Forensic", prompt, res)
        if mask and isinstance(res, dict):
            res = mask.restore_all(res)

        # A MEASURED manipulation signal overrides whatever the model returned.
        # It used to read the inputs through `getattr(..., -2.45)` /
        # `getattr(..., 0.0)` defaults.
        if _gt(v["beneish"], BENEISH_MANIPULATION_THRESHOLD) or _gt(v["non_gaap"], 20.0):
            if isinstance(res, dict):
                res["non_gaap_manipulation_detected"] = True

        if isinstance(res, dict) and _usable(res):
            res.pop("forensic_score", None)   # an answer cached before 2026-10-18 may carry one
            return res

        return self._fallback_forensic_audit(fin, sec_text=sec_text)

    def _fallback_forensic_audit(self, fin: FinancialStatementData, sec_text: Optional[str] = None) -> Dict[str, Any]:
        """Deterministic audit when the LLM is unavailable -- from measured inputs only.

        Each check is True / False / None (None = its input was not measured).
        It used to read every input raw or through `getattr(..., -2.45)` /
        `getattr(..., 0.0)` defaults and, finding no red flag in figures nobody
        measured, "confirm transparent accounting" at 8/10. Since 2026-10-18 it
        gives no score at all: its findings are the checks themselves.
        """
        v = _measured_inputs(fin)
        mention = bool(sec_text and "off-balance-sheet" in sec_text.lower())

        def _any(*parts):
            if any(p is True for p in parts):
                return True
            return None if any(p is None for p in parts) else False

        def _cmp(x, fn):
            return None if x is None else bool(fn(x))

        checks = {
            "Unprofitable operations with negative GAAP earnings.":
                _any(_cmp(v["operating_income"], lambda x: x < 0), _cmp(v["net_income"], lambda x: x < 0)),
            "Negative ROIC indicates shareholder Value Destroyer.": _cmp(v["roic"], lambda x: x < 0),
            "Operating cash flow lags reported net income (Low Cash Conversion).":
                (None if v["operating_cash_flow"] is None or v["net_income"] is None
                 else v["operating_cash_flow"] < v["net_income"]),
            "Beneish M-Score in manipulator zone (> -2.22) / aggressive non-GAAP EBITDA add-backs.":
                _any(_cmp(v["beneish"], lambda x: x > BENEISH_MANIPULATION_THRESHOLD), _cmp(v["non_gaap"], lambda x: x > 20.0)),
            "Off-balance-sheet debt liabilities detected in SEC text disclosures.":
                True if mention else _cmp(v["off_balance_sheet_debt"], lambda x: x > 0.0),
        }
        red_flags = [name for name, hit in checks.items() if hit is True]
        unevaluated = [name for name, hit in checks.items() if hit is None]

        is_manipulator = _gt(v["beneish"], BENEISH_MANIPULATION_THRESHOLD) or len(red_flags) >= 2

        # Fix-Design Phase 6 (open_insider_form4_data_gap.md adversarial-review
        # follow-up): the Form 4 count is reported only behind its provenance.
        f4_count = fin.form4_filings_count_last_12m if _is_measured(getattr(fin, "insider_activity_provenance", None)) else None
        f4_premise = (
            f"Premise 2 (Form 4 Filings): SEC Form 4 insider logs record {f4_count} submissions over trailing 12 months."
            if f4_count is not None
            else "Premise 2 (Form 4 Filings): SEC Form 4 insider filing data unavailable for this filer/date (never fabricated)."
        )
        if is_manipulator:
            synthesis = "Premise 4 (Synthesis): Forensic audit flags accounting manipulation risk."
        elif unevaluated:
            synthesis = (f"Premise 4 (Synthesis): {len(unevaluated)} of {len(checks)} checks could not be "
                         f"evaluated from measured data; {len(red_flags)} red flag(s) among the rest.")
        else:
            synthesis = (f"Premise 4 (Synthesis): Forensic audit finds "
                         f"{'no red flag in any of its checks' if not red_flags else f'{len(red_flags)} red flag(s)'}.")

        reasoning = [
            f"Premise 1 (Beneish M-Score): Forensic M-Score {_num(v['beneish'], '.2f')} (Threshold: -2.22).",
            f4_premise,
            f"Premise 3 (Non-GAAP Distortion): add-backs {_num(v['non_gaap'], '.1f', '%')} of operating earnings.",
            synthesis,
        ]

        return {
            "non_gaap_manipulation_detected": True if is_manipulator else (None if unevaluated else False),
            "accounting_red_flags": red_flags,
            "audit_reasoning": reasoning,
        }



def _usable(res: Any) -> bool:
    """An answer the run can use: it carries the findings (the manipulation flag
    and the red flags), never a grade."""
    return isinstance(res, dict) and "non_gaap_manipulation_detected" in res and "accounting_red_flags" in res

_FP = "fundamentals_data_provenance"
_NOT_MEASURED = frozenset({None, "", "UNAVAILABLE", "COURSE_CASE_STUDY_FIXTURE", "STALE_CARRIED_FORWARD"})


def _is_measured(provenance: Optional[str]) -> bool:
    return provenance not in _NOT_MEASURED


def _val(obj: Any, field: str, *provenance: str) -> Optional[float]:
    """obj.field when every named provenance field that exists on obj says measured, else None."""
    val = getattr(obj, field, None)
    if val is None:
        return None
    for p in provenance:
        if hasattr(obj, p) and not _is_measured(getattr(obj, p)):
            return None
    return val


def _measured_inputs(fin: FinancialStatementData) -> Dict[str, Optional[float]]:
    """Every figure the audit reads, None where it was not measured. A field
    with a dedicated `<field>_provenance` is gated on it, else on the
    statement-level flag; fields with no companion at all (non-GAAP add-backs,
    off-balance-sheet debt) are measured exactly when a fetcher set them."""
    def _f(field: str, fallback: Optional[str] = _FP) -> Optional[float]:
        dedicated = f"{field}_provenance"
        if hasattr(fin, dedicated):
            return _val(fin, field, dedicated)
        return _val(fin, field, fallback) if fallback else _val(fin, field)

    return {
        "revenue": _f("total_revenue"),
        "operating_income": _f("operating_income"),
        "net_income": _f("net_income"),
        "operating_cash_flow": _f("operating_cash_flow"),
        "free_cash_flow": _f("free_cash_flow"),
        "total_assets": _f("total_assets"),
        "total_debt": _f("total_debt"),
        "retained_earnings": _f("retained_earnings"),
        "off_balance_sheet_debt": _f("off_balance_sheet_debt", None),
        "non_gaap": _f("non_gaap_addbacks_pct", None),
        "beneish": _val(fin, "beneish_m_score", "beneish_m_score_provenance"),
        "operating_margin": _f("operating_margin_pct"),
        "roic": _val(fin, "roic_pct", "roic_pct_provenance"),
        "debt_to_equity": (None if getattr(fin, "debt_to_equity_ratio_provenance", None) == "NEGATIVE_EQUITY_REAL"
                           else _val(fin, "debt_to_equity_ratio", "debt_to_equity_ratio_provenance")),
        "cash_to_debt": _val(fin, "cash_to_debt_ratio", "cash_to_debt_ratio_provenance"),
    }


def _gt(x: Optional[float], threshold: float) -> bool:
    return x is not None and x > threshold


def _amount(x: Optional[float], currency: Optional[str]) -> str:
    return money(x, currency, ",.0f")


def _num(x: Optional[float], spec: str, suffix: str = "") -> str:
    return f"{x:{spec}}{suffix}" if x is not None else "UNAVAILABLE"
