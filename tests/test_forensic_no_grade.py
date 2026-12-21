"""The forensic audit reports findings, never a grade (rule 3; 2026-10-18).
Until then it asked the model for a 0-10 "Forensic Accounting Score" and printed it
into every report."""

from src.dal.models import FinancialStatementData, TickerMarketData
from src.router.forensic_auditor import ForensicAuditorAgent


class _Router:
    def __init__(self, answer):
        self.prompts, self._answer, self.cache_hits = [], answer, 0
        self.TIER_DEFAULT, self.TIER_CHEAP = "default", "cheap"

        class _Cache:
            def get(self, *a):
                return None

            def put(self, *a):
                pass
        self.step_cache = _Cache()

    def is_llm_available(self):
        return True

    def _call_cli(self, prompt, *a, **k):
        self.prompts.append(prompt)
        return dict(self._answer)

    def _log_step(self, *a, **k):
        pass


def test_the_prompt_asks_for_no_score_and_an_old_score_is_dropped():
    router = _Router({"forensic_score": 6, "non_gaap_manipulation_detected": False,
                      "accounting_red_flags": [], "audit_reasoning": ["clean"]})
    res = ForensicAuditorAgent(router).audit_company("XYZ", TickerMarketData(ticker="XYZ"),
                                                     FinancialStatementData(ticker="XYZ"))
    prompt = router.prompts[-1]
    assert "Forensic Accounting Score" not in prompt and "0 to 10" not in prompt and "forensic_score" not in prompt
    assert "forensic_score" not in res and res["audit_reasoning"] == ["clean"]
