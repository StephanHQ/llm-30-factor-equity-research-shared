"""
tests/test_rebuild_phases.py -- regression tests for the 2026-09-01 rebuild.

Each test pins a SPECIFIC defect that was measured before the change, so a
regression fails here with the reason attached rather than as an unexplained
score drift. Where a test asserts a scoring behaviour it drives the real
evaluator with constructed model objects rather than a full pipeline run, so
the suite stays fast and does not depend on network fetches.
"""

import json
import re
from pathlib import Path

import pytest

from src.dal.models import FinancialStatementData, MacroEconomicData, TickerMarketData
from src.router import cli_config, llm_steps
from src.router.llm_router import LLMRouter
from src.workflows import macro as macro_wf
from src.workflows import micro as micro_wf

ROOT = Path(__file__).resolve().parent.parent


def _cluster_source(rel: str) -> str:
    """All the source one cluster executes, however it is laid out on disk.

    The three clusters became packages in the 30-step split -- macro.py is now
    src/workflows/macro/step_01_sector_wind.py .. step_10_ideology_esg.py plus
    _shared.py and the package __init__ -- and the scaffolding all thirty steps
    run through (the citation builders and `synthesize_step`, which used to be
    copied into each cluster) lives once in src/workflows/_step_kit.py. These
    tests pin what a cluster DOES, not which file it is spelled in, so a
    directory argument reads the whole package and the kit behind it. Step files
    are globbed in sorted order, which is step order, so slicing between two
    consecutive evaluators still works. A path naming a plain module
    (src/router/prompts.py) is read as itself.
    """
    target = ROOT / rel
    if target.is_dir():
        parts = sorted(target.glob("*.py"), key=lambda q: q.name)
        parts.append(ROOT / "src/workflows/_step_kit.py")
        return "\n".join(q.read_text() for q in parts)
    return target.read_text()


# ---------------------------------------------------------------------------
# PHASE 0 -- the prompts must not contain the answer
# ---------------------------------------------------------------------------

def test_no_rubric_leaks_the_deterministic_score():
    """The single defect that made the whole LLM layer a no-op.

    Nine macro rubrics used to end "Deterministic reference score for this real
    signal: {score_base}/10. Defend why score is exactly {score_base}", and all
    30 static rubrics ended "Defend why score is exactly X." Measured on a real
    use_llm=True run, every one of the 9 leaking steps reproduced the
    deterministic score exactly, while 8 of the 11 non-leaking steps moved.
    """
    offenders = []
    for rel in ("src/workflows/macro/", "src/workflows/micro/",
                "src/workflows/verification/", "src/router/prompts.py"):
        text = _cluster_source(rel)
        for lineno, line in enumerate(text.splitlines(), 1):
            stripped = line.strip()
            if stripped.startswith("#"):
                continue          # discussion of the defect is allowed; emitting it is not
            if "Deterministic reference score" in line or "Defend why score is exactly" in line:
                offenders.append(f"{rel}:{lineno}: {stripped[:100]}")
    assert not offenders, "a rubric is leaking the deterministic score again:\n" + "\n".join(offenders)


def test_score_base_is_never_interpolated_into_a_rubric_string():
    """Belt-and-braces on the above: no rubric may interpolate the baseline score."""
    offenders = []
    for rel in ("src/workflows/macro/", "src/workflows/micro/", "src/workflows/verification/"):
        text = _cluster_source(rel)
        for lineno, line in enumerate(text.splitlines(), 1):
            if line.strip().startswith("#"):
                continue
            if "custom_rubric" in line.lower() and "{score_base}" in line:
                offenders.append(f"{rel}:{lineno}")
            # an f-string inside a rubric block that injects score_base
            if "{score_base}" in line and "Rate " in line:
                offenders.append(f"{rel}:{lineno}")
    assert not offenders, f"score_base interpolated into a rubric at: {offenders}"


def test_dependency_manifest_exists_and_lists_the_real_imports():
    """The manifest's absence is why the LLM layer silently disabled itself."""
    req = ROOT / "requirements.txt"
    assert req.exists(), "requirements.txt is missing again"
    body = req.read_text().lower()
    for pkg in ("pandas", "pydantic", "yfinance", "duckdb", "python-dotenv", "matplotlib", "openpyxl"):
        assert pkg in body, f"{pkg} is imported by src/ but absent from requirements.txt"


def test_env_loading_is_importable_from_anywhere():
    """load_dotenv() lived only in main.py, so every other entry point ran keyless."""
    from src import config_env
    assert config_env.PROJECT_ROOT == ROOT
    assert config_env.ENV_PATH == ROOT / ".env"


# ---------------------------------------------------------------------------
# PHASE 0 -- the CLI transport replaced the dead provider pair
# ---------------------------------------------------------------------------

def test_no_dead_provider_references_remain():
    for rel in ("src/router/llm_router.py", "src/router/forensic_auditor.py"):
        text = _cluster_source(rel)
        for token in ("groq_api_key", "gemini_api_key", "import google.generativeai", "from groq import"):
            live = [ln for ln in text.splitlines()
                    if token in ln and not ln.strip().startswith("#")]
            assert not live, f"{rel} still references {token}: {live[:2]}"


def test_no_dated_model_id_is_pinned():
    """A dated snapshot ID is what killed both previous providers, and the CLI
    rejects them outright. Only aliases or None are allowed."""
    text = (ROOT / "src/router/cli_config.py").read_text()
    assert re.search(r"CLAUDE_CLI_MODEL\s*:\s*Optional\[str\]\s*=\s*(None|\"[a-z]+\")", text), \
        "the model is a bare alias such as \"opus\", or None for the CLI's default"
    dated = re.findall(r"[\"'](claude-[a-z]+-[0-9]+-[0-9]{8})[\"']", text)
    assert not dated, f"a dated model ID is pinned: {dated}"


def test_router_reports_what_it_actually_did():
    """The old layer's defining failure was being indistinguishable from success."""
    summary = LLMRouter().run_summary()
    for key in ("llm_available", "calls_attempted", "calls_succeeded", "calls_failed", "cache_hits"):
        assert key in summary


def test_step_tiers_cover_all_thirty_steps():
    ids = [f"Factor {i}" for i in range(1, 21)] + [f"Point {i}" for i in range(21, 31)]
    missing = [s for s in ids if s not in llm_steps.STEP_TIERS]
    assert not missing, f"steps with no tier assignment: {missing}"
    assert set(llm_steps.STEP_TIERS.values()) <= {llm_steps.TIER_CHEAP, llm_steps.TIER_DEFAULT, llm_steps.TIER_DEEP}
    # Factor 13 (moat) is the one step a ratio provably cannot answer.
    assert llm_steps.STEP_TIERS["Factor 13"] == llm_steps.TIER_DEEP


def test_step_cache_key_changes_when_the_prompt_changes(tmp_path):
    """A changed rubric MUST miss the cache -- silently serving the previous
    wording's answer would be worse than having no cache at all."""
    cache = llm_steps.LLMStepCache(cache_dir=tmp_path)
    cache.put("LMT", "2021-02-11", "Factor 13", "prompt A", {"rating": "HIGH"})
    assert cache.get("LMT", "2021-02-11", "Factor 13", "prompt A") == {"rating": "HIGH"}
    assert cache.get("LMT", "2021-02-11", "Factor 13", "prompt B") is None   # rubric edited
    assert cache.get("LMT", "2019-01-01", "Factor 13", "prompt A") is None   # different date
    assert cache.get("CCJ", "2021-02-11", "Factor 13", "prompt A") is None   # different ticker


def test_step_cache_key_changes_when_the_cli_version_changes(tmp_path, monkeypatch):
    """The alias `opus` named claude-opus-4-7 under CLI 2.1.123 and claude-opus-5-5
    under 2.1.296 (2026-10-12). Keyed on the alias alone, an answer cached under
    the old CLI was replayed as the new model's."""
    cache = llm_steps.LLMStepCache(cache_dir=tmp_path)
    monkeypatch.setattr(llm_steps, "cli_version", lambda: "2.1.123 (Claude Code)")
    cache.put("LMT", "2021-02-11", "Factor 13", "prompt A", {"rating": "HIGH"})
    assert cache.get("LMT", "2021-02-11", "Factor 13", "prompt A") == {"rating": "HIGH"}
    monkeypatch.setattr(llm_steps, "cli_version", lambda: "2.1.296 (Claude Code)")
    assert cache.get("LMT", "2021-02-11", "Factor 13", "prompt A") is None


def test_session_reuse_pairs_are_consistent():
    for child, parent in llm_steps.STEP_SESSION_PARENT.items():
        assert parent in llm_steps.STEP_TIERS, f"{child} resumes an unknown step {parent}"
        assert parent not in llm_steps.STEP_SESSION_PARENT, "session chains must be one level deep"


# ---------------------------------------------------------------------------
# PHASE 1 -- the bugs
# ---------------------------------------------------------------------------

def _fin(**kw):
    base = dict(ticker="TST", fiscal_year=2021)
    base.update(kw)
    return FinancialStatementData(**base)


def _mkt(**kw):
    base = dict(ticker="TST", company_name="Test Co", sector="Industrials",
                industry="Aerospace & Defense", current_price=100.0)
    base.update(kw)
    return TickerMarketData(**base)


def test_beneish_m_score_is_not_a_factor_score_plus_a_sentinel():
    """Point 27's units bug: micro.py stored `M-score + F19's own 0-10 score`
    into MicroClusterContext.beneish_m_score, and verification.py tested that
    sum against -1.78. Sentinel-or-real plus a 0-10 score always clears it, so
    every LONG candidate got a fabricated manipulation flag and every SHORT
    passed -- `2 if is_long else 9`, with zero forensic content.
    """
    src = _cluster_source("src/workflows/micro/")
    live = [ln.strip() for ln in src.splitlines()
            if "beneish_m_score=" in ln and not ln.strip().startswith("#")]
    assert live, "expected a beneish_m_score assignment in the micro cluster context"
    for ln in live:
        assert "calculated_metrics" not in ln, (
            "beneish_m_score is being scraped out of a factor's calculated_output again: " + ln)
    assert 'f19_m = measured(financials, "beneish_m_score", "beneish_m_score_provenance")' in src, (
        "the M-score must be read from financials behind its own provenance gate")


def test_factor19_calc_is_dimensionally_coherent():
    """C15 used to be `m_score + score_base` -- an M-score added to a 0-10 score."""
    src = _cluster_source("src/workflows/micro/")
    assert 'applied_formula_text=f"{m_score:.2f} + {score_base}"' not in src
    assert "_BENEISH_TRIGGER" in src, "C15 should express the M-score's distance from the trigger"


def test_no_numeric_score_and_no_grade_in_any_step():
    """`llm_res.get("final_score") or baseline_score` once reverted a
    deliberate 0/10 to a baseline. Since 2026-09-27 there is no number at all,
    and since 2026-10-15 no grade or verdict in words either: no step reads or
    writes one."""
    for rel in ("src/workflows/macro/", "src/workflows/micro/", "src/workflows/verification/"):
        text = _cluster_source(rel)
        assert "final_score" not in text and "baseline_score" not in text, f"{rel} carries a numeric score again"
        for word in ("step_word", "synthesize_verdict", ".rating", "ratings_enabled"):
            assert word not in text, f"{rel} reads a grade again: {word}"


def _live_code(rel: str) -> str:
    """Source with comment-only lines stripped.

    These tests assert that a defect is GONE from the executing code. The
    comments that explain each removed defect necessarily quote it, so matching
    raw source finds the explanation and reports the bug as still present.
    """
    return "\n".join(ln for ln in _cluster_source(rel).splitlines()
                      if not ln.strip().startswith("#"))


def test_no_hardcoded_growth_or_peg_fallbacks_in_factor_14():
    src = _live_code("src/workflows/micro/")
    assert "eps_growth_3y_pct or 8.0" not in src, "F14's hardcoded 8% growth default is back"
    assert "peg = 2.5" not in src, "F14's fabricated PEG of 2.5 is back"


def test_no_hardcoded_margin_median_in_factor_20():
    src = _live_code("src/workflows/micro/")
    assert "historical_10y_operating_margin_median or 12.0" not in src, (
        "F20's hardcoded 12% median default is back -- it set the score for a company public 3 months")


def test_no_hardcoded_dollar_fallbacks_in_point_23():
    src = _live_code("src/workflows/verification/")
    for bad in ("or 6500000000.0", "or 6800000000.0", "or 4200000000.0", "or 105000000000.0"):
        assert bad not in src, f"Point 23's fabricated fallback {bad} is back"


def test_order_backlog_carries_provenance():
    """A 0.0 backlog used to be asserted as measured and then displayed as
    evidence: LMT defended a 9/10 citing "$0.0B" while its own fixture holds $147B."""
    m = _mkt()
    assert hasattr(m, "order_backlog_provenance")
    assert m.order_backlog_provenance == "UNAVAILABLE"


def test_rules_file_no_longer_contradicts_the_code_on_factor_12():
    rules = (ROOT / ".agents/rules/01-architectural-principles.md").read_text()
    # "NO WEIGHT PENALTY" until 2026-09-27: with ratings in words there are no
    # weights, and the Factor 19 flag -- the course's only one -- is a veto.
    assert "FACTOR 12 CARRIES NO RED FLAG" in rules
    src = _cluster_source("src/workflows/micro/")
    f12 = src[src.index("def evaluate_factor_12_value_creator"):src.index("def evaluate_factor_13_moat_margins")]
    assert "weight = 200" not in f12, "F12 escalated to a 200% weight the course does not support"


# ---------------------------------------------------------------------------
# PHASE 2 / 3 -- the rebuilds
# ---------------------------------------------------------------------------

def test_factor_4_is_signed_and_thesis_relative():
    """The old ladder averaged |correlation| and mapped low -> high
    unconditionally: MAE 3.67, bias +3.00, and exactly two distinct outputs
    across six companies. It also inverted Homm's own reasoning, who reads
    Lockheed's WEAK correlation as the position missing the tailwind.

    Updated 2026-09-16: the helper returns the measured tailwind itself rather
    than a 1..9 rung -- the rung went with the deterministic scorer. The
    guarantee under test is unchanged: signed, thesis-relative, symmetric
    between long and short, near zero on weak participation, and honestly
    degraded when either axis is missing.
    """
    assert not hasattr(macro_wf, "_f4_correlation_magnitude_tier"), "the magnitude ladder is back"
    tailwind = macro_wf._f4_thesis_relative_tailwind
    # Strong participation in a favourable backdrop: tailwind for a long, the
    # same magnitude against a short.
    long_tw, long_label = tailwind(0.8, 0.6, True)
    short_tw, _ = tailwind(0.8, 0.6, False)
    assert long_tw > 0 and short_tw < 0, (long_tw, short_tw)
    assert long_tw == -short_tw, "the measure must be symmetric about zero"
    assert "PARTICIPATES" in long_label
    # Weak participation lands near zero whatever the backdrop -- the LMT case.
    weak, label = tailwind(0.05, 0.6, True)
    assert abs(weak) < 0.10 and "WEAK_PARTICIPATION" in label
    # Honest degradation on either missing axis, each named for which one.
    assert tailwind(None, 0.6, True) == (None, "MACRO_CORRELATION_AXIS_UNAVAILABLE")
    assert tailwind(0.8, None, True) == (None, "MACRO_BACKDROP_UNAVAILABLE")


def test_factor_3_is_driven_by_real_liquidity_not_peer_valuation():
    """F3 answers "where is money flowing"; its score used to be carried by the
    company's peer-valuation premium, which is Factor 11's question.

    Updated 2026-09-16 for the current signature -- (label, composite), no rung.
    """
    tier = macro_wf._f3_liquidity_tier
    label, comp = tier(25.0, -1.0)          # QE: money expanding, policy easing
    assert comp == 26.0 and "INFLOW" in label
    label2, comp2 = tier(-1.0, 4.0)         # money flat, policy tightening hard
    assert comp2 < 0 and "DRAIN" in label2
    assert tier(None, None) == ("LIQUIDITY_AXIS_UNAVAILABLE", None)


def test_factor_18_can_disagree_with_the_position_direction():
    """`is_long` used to select the band BEFORE anything was measured -- 7-10 for
    a long, 1-3 for a short -- so the factor was structurally incapable of
    disagreeing with the direction it exists to test.

    Updated 2026-09-16: those two tables stopped being read when the
    deterministic scorer went, but they were still SITTING in the file, still
    disjoint, one wiring-up away from returning. They are deleted, and this now
    pins their absence plus the instruction that replaced them.
    """
    import src.workflows.micro.step_18_hedging_quality as f18mod
    for dead in ("_FACTOR18_LONG_BAND", "_FACTOR18_SHORT_BAND"):
        assert not hasattr(f18mod, dead), f"the disjoint direction table {dead} is back"
    src = _cluster_source("src/workflows/micro/")
    f18 = src[src.index("def evaluate_factor_18_hedging_quality"):]
    f18 = f18[:f18.index("def evaluate_factor_19_insider_transparency")]
    assert "band_low, band_high = 7, 10" not in f18 and "band_low, band_high = 1, 3" not in f18, (
        "the disjoint direction bands are back")
    # And the model is told the same thing the code now enforces: the
    # direction is part of the question, never a band (and, since 2026-10-07,
    # never a grade -- the grading call alone reads his grading).
    assert "Whether it is long or short is part of his" in f18


def test_unresolved_valuation_does_not_lift_a_short():
    """An unmodellable valuation scored a mid-band 5, which is honest about the
    data but not neutral about the verdict: on one case that lift alone crossed
    the Short/Hold boundary.

    Updated 2026-09-16: the helper returns the measured NOTE rather than a
    number. The guarantee survives the change of type -- an unresolved
    valuation must not read as a safety margin for a short.
    """
    long_note = micro_wf._factor17_margin_of_safety_note(0.0, "UNAVAILABLE", is_long=True)
    short_note = micro_wf._factor17_margin_of_safety_note(0.0, "UNAVAILABLE", is_long=False)
    assert "NO_REAL_VALUATION_AVAILABLE" in long_note
    assert short_note != long_note, "a short thesis reads an unmodellable valuation identically to a long"
    assert "must not read as one" in short_note or "not a measured safety margin" in short_note


def test_the_case_file_names_the_cases_and_holds_none_of_his_grading():
    """User decision 2026-10-15: the engine is compared with Homm's analysis by
    its content. The case file names each case -- listing, his own entry date,
    the PDF holding his analysis -- and none of his scores, totals or
    directions."""
    cases = json.loads((ROOT / "tests/data/homm_case_studies.json").read_text())["cases"]
    expected = {"LMT": ("LMT:XNYS", "2021-02-11"), "CCJ": ("CCJ:XNYS", "2019-12-01"),
                "M8G": ("BCK:XETR", "2018-06-09"), "SAX": ("SAX:XETR", "2019-05-28"),
                "OTLY": ("OTLY:XNAS", "2021-08-21"), "ATEC": ("ATEC:XNAS", "2021-10-20")}
    assert {k: (v["listing"], v["as_of_date"]) for k, v in cases.items()} == expected
    for case in cases.values():
        assert set(case) == {"ticker", "listing", "as_of_date", "company", "course_pdf"}
    spec = json.loads((ROOT / "src/router/data/homm_method_spec.json").read_text())["steps"]
    assert not any("scoring_bands_de" in step for step in spec.values())


@pytest.mark.parametrize("tier", ["cheap", "default", "deep"])
def test_every_tier_is_opus_at_extra_high_effort(tier):
    """User decision 2026-10-06: no step on a smaller model or at lower effort."""
    router = LLMRouter()
    model, effort, price_in, price_out = router._TIERS[tier]
    assert (model, effort) == ("opus", "xhigh")
    assert price_in > 0 and price_out > 0
    assert not re.match(r"^claude-[a-z]+-\d+-\d{8}$", model), "an alias, never a dated ID"


# ---------------------------------------------------------------------------
# HOMM'S OWN METHOD AS THE RUBRIC (2026-09-01)
# ---------------------------------------------------------------------------

def test_homm_method_spec_covers_all_thirty_steps():
    """The rubric is now built from Homm's own methodology, not the codebase's
    paraphrase of it. His Factor 1 asks about GDP, central-bank policy, money
    supply, inflation, unemployment, inventories, profit margins, the credit
    cycle, order books and consumer expectations; the rubric that replaced it
    read "Rate sector tailwinds 0-10. Beta < 1.1 with stable GDP growth (>2.0%)
    scores 7-10." A model asked the narrower question cannot give the broader
    answer -- which is why only 15 of 120 scored cells agreed with him on the
    reasoning.
    """
    from src.router import homm_method as hm
    for i in range(1, 31):
        step = f"Factor {i}" if i <= 20 else f"Point {i}"
        m = hm.method_for(step)
        assert m, f"no method entry for {step}"
        assert m["analyst_questions_de"], f"{step} has no analyst questions"


def test_method_rubric_never_leaks_a_score():
    """The rubric carries Homm's bands -- his instruction -- but must never tell
    the model what THIS company scores. Nine rubrics used to end "Deterministic
    reference score ... Defend why score is exactly N", and on a measured run all
    nine reproduced that number exactly."""
    from src.router.homm_method import build_method_rubric
    r = build_method_rubric("Factor 13", computed_inputs="REAL: gross margin 13.2%")
    assert r
    for banned in ("Deterministic reference score", "Defend why score is exactly",
                   "reference score for this"):
        assert banned not in r, f"the method rubric is leaking a score: {banned}"


def test_method_rubric_carries_homms_questions_and_the_real_values():
    from src.router.homm_method import build_method_rubric
    r = build_method_rubric("Factor 13", computed_inputs="REAL_OPERATING_MARGIN: 13.2%")
    # Porter's five forces, which no margin band can answer -- the exact gap
    # that left Factor 13 rated 0/6 on reasoning alignment.
    assert "Burggr" in r or "Substitute" in r, "Homm's moat questions are missing"
    assert "REAL_OPERATING_MARGIN: 13.2%" in r, "measured values must reach the model"
    assert "could not answer" in r, "the honest-gap instruction is missing"


def test_method_spec_is_free_of_pdf_page_furniture():
    """Extraction artefacts leaked running headers into questions, e.g.
    'Immaterielle Vermoegenswerte (Intangible Assets) 20 HOMM. FLORIAN
    HOMM-SCORING-MODELL'."""
    from src.router import homm_method as hm
    for i in range(1, 31):
        step = f"Factor {i}" if i <= 20 else f"Point {i}"
        for q in hm.analyst_questions(step):
            assert "HOMM." not in q, f"{step} question carries page furniture: {q[:80]}"


def test_factor_6_carries_all_five_momentum_categories():
    """Section 4.1.6 asks which of FIVE named categories carries the industry's
    momentum -- Industrie, Branche, Land, Politik, Waehrung. The two-column
    extraction kept only the first, so the model was asked "one of the following
    factors?" and handed a list of one. Measured 2026-09-15 across the six
    cases: reasoning aligned 1/6, and the three cases Homm decides on Politik,
    Land or Waehrung were all divergent.
    """
    from src.router import homm_method as hm
    qs = hm.analyst_questions("Factor 6")
    for cat in ("Industrie", "Branche", "Land", "Politik", "W\u00e4hrung"):
        assert cat in qs, f"Factor 6 lost Homm's momentum category {cat}"
    r = hm.build_method_rubric("Factor 6")
    assert "Politik" in r and "W\u00e4hrung" in r, "the categories do not reach the model"
    # The framing paragraph carries the timing axis, which caps the band.
    assert "wann es als Investor am g\u00fcnstigsten ist" in r, (
        "Homm's own framing for 4.1.6 is not reaching the model")


def test_no_case_study_fixture_table_remains(monkeypatch):
    """Five hand-written tables used to be keyed to the six case studies and
    reached scored factors; a measured preset-free run showed three of six cases
    were load-bearing on them (M8G 125 -> 80, SAX 59 -> 86, OTLY 72 -> 91,
    direction 3/6 -> 1/6), and HOMM_DISABLE_FIXTURES=1 switched them off. The
    tables are deleted (2026-09-26). What this pins instead: none of them exists,
    nothing can switch fixtures back on, and each engine that read one gives a
    case-study ticker exactly what it gives a ticker it has never heard of."""
    import importlib

    # 1. The tables are gone -- as module attributes and as class attributes.
    for mod_name, name in (("src.dal.data_fetcher", "HISTORICAL_PRESETS"),
                           ("src.dal.sec_text_fetcher", "CASE_STUDY_SEC_CORPORA")):
        assert not hasattr(importlib.import_module(mod_name), name), f"{mod_name}.{name} is back"
    from src.analytics.peer_matrix_engine import PeerMatrixEngine
    from src.analytics.sotp_engine import SOTPEngine
    from src.analytics.conditional_models import GreenblattScreenEngine
    assert not hasattr(PeerMatrixEngine, "CASE_STUDY_PEER_SETS")
    assert not hasattr(SOTPEngine, "CASE_STUDY_SOTP_PROFILES")
    assert not hasattr(GreenblattScreenEngine, "CASE_STUDY_GREENBLATT_SETS")
    from src.dal.multi_asset_engine import COMMODITY_METRIC_REGISTRY
    typed_in = {"global_cash_cost", "incentive_price", "cycle_peak", "cycle_trough", "default_spot"}
    for key, meta in COMMODITY_METRIC_REGISTRY.items():
        assert not typed_in & set(meta), f"commodity {key} carries typed-in price levels again"

    # 2. Nothing can switch them back on. The switch is either gone or a shim
    #    that reports fixtures disabled whatever the environment says.
    from src import config_env
    switch = getattr(config_env, "fixtures_disabled", None)
    for env in (None, "0", "1"):
        if env is None:
            monkeypatch.delenv("HOMM_DISABLE_FIXTURES", raising=False)
        else:
            monkeypatch.setenv("HOMM_DISABLE_FIXTURES", env)
        assert switch is None or switch() is True

    # 3. Ticker-invariance: no engine that read a table knows who LMT is.
    balance = dict(current_price=339.14, shares_outstanding=279_000_000, total_debt=1.2e10,
                   cash_and_equivalents=3e9, total_revenue=6.54e10, total_operating_income=8.6e9,
                   valuation_date="2021-02-11")
    assert SOTPEngine.evaluate_sotp(ticker="LMT", **balance) is None
    assert SOTPEngine.evaluate_sotp(ticker="ZZZZ", **balance) is None

    def _peer(t):
        m = PeerMatrixEngine.build_peer_matrix(t, "Name", "Industrials", "Aerospace & Defense",
                                               current_forward_pe=14.0, valuation_date="2021-02-11")
        return ([p.model_dump(exclude={"ticker"}) for p in m.peers],
                m.model_dump(exclude={"target_ticker", "peers", "matrix_summary"}))
    assert _peer("LMT") == _peer("ZZZZ")

    def _greenblatt(t):
        g = GreenblattScreenEngine.evaluate_greenblatt_screen(
            t, "Name", ebit=8.6e9, enterprise_value=1.05e11, working_capital=4.2e9,
            net_fixed_assets=6.8e9)
        return g.model_dump(exclude={"target_ticker", "summary_verdict"})
    assert _greenblatt("LMT") == _greenblatt("ZZZZ")

    from src.dal.sec_text_fetcher import SECTextFetcher
    fetcher = SECTextFetcher()
    monkeypatch.setattr(fetcher, "_fetch_live_sec_text", lambda ticker, as_of_date=None: None)
    for t in ("LMT", "CCJ", "OTLY", "ATEC", "SAX.DE", "M8G.DE"):
        s = fetcher.fetch_structured_filing_sections(t, as_of_date="2021-02-11")
        assert s.model_dump(exclude={"ticker"}) == \
            fetcher.fetch_structured_filing_sections("ZZZZ", as_of_date="2021-02-11").model_dump(exclude={"ticker"})


# ---------------------------------------------------------------------------
# GROUNDED CITATIONS -- a citation a reader can actually check
#
# Measured before this change: 0 of 90 evidence citations on a full LLM run
# carried a locator, on a run whose premises were quoting real 10-K sentences
# in their own text. Two separate defects: the model's quote was parsed only in
# evaluate_factor_structured (the no-dossier fallback that the pipeline never
# takes), and the citation objects were built from the engine's own metric
# strings rather than from the premise.
# ---------------------------------------------------------------------------

_HAY = (
    "Item 1. Business. The F-35 program is our largest program, generating 28% of "
    "our total consolidated net sales in 2020. We are a global security and "
    "aerospace company. In 2020, we delivered 120 aircraft, including 46 to "
    "international customers."
)


def test_verified_quote_accepts_a_real_sentence_and_rejects_an_invented_one():
    from src.router.llm_router import _verified_quote
    real = "The F-35 program is our largest program, generating 28% of our total consolidated net sales"
    assert _verified_quote(real, _HAY) == real
    assert _verified_quote("The F-35 program generates 92% of consolidated net sales", _HAY) == ""


def test_verified_quote_normalises_whitespace_but_nothing_else():
    """The dossier is assembled from stripped HTML, so line breaks land
    differently than in the model's echo of the same sentence."""
    from src.router.llm_router import _verified_quote
    assert _verified_quote("We are a global security\n   and aerospace company.", _HAY)
    assert _verified_quote("We are a global security and defense company.", _HAY) == ""


def test_verified_quote_accepts_an_elided_quote_only_when_every_span_is_real():
    """Models routinely join two genuine sentences with an ellipsis; 45 of 112
    quotes on a measured LMT run were rejected and most were this shape. Each
    span is checked separately and the ellipsis is preserved in the result, so
    the citation never claims the spans were contiguous."""
    from src.router.llm_router import _verified_quote
    out = _verified_quote(
        "We are a global security and aerospace company...we delivered 120 aircraft, "
        "including 46 to international customers.", _HAY)
    assert " ... " in out and "global security" in out and "120 aircraft" in out

    # One real span does not launder a fabricated one.
    assert _verified_quote(
        "We are a global security and aerospace company...we delivered 900 aircraft "
        "to undisclosed customers.", _HAY) == ""
    # A span too short to be a locator fails the whole quote.
    assert _verified_quote("We are a global security and aerospace company...In 2020,", _HAY) == ""


def test_dossier_parser_carries_the_verified_quote_onto_the_premise(monkeypatch):
    """The pipeline takes evaluate_universal_dossier_factor, NOT
    evaluate_factor_structured. Carrying the quote only in the latter left
    grounded citations at 0.00 while the reasoning itself was genuinely
    drawn from the filing."""
    router = LLMRouter()
    monkeypatch.setattr(router, "is_llm_available", lambda: True)
    monkeypatch.setattr(router.step_cache, "enabled", False)
    monkeypatch.setattr(router, "_call_cli", lambda *a, **k: {
        "rating": "HIGH",
        "structured_premises": [
            {"empirical_fact": "F-35 concentration", "economic_mechanism": "m",
             "decision_implication": "d", "source_section": "Item 1 Business",
             "source_quote": "The F-35 program is our largest program, generating 28% of our total consolidated net sales"},
            {"empirical_fact": "invented", "economic_mechanism": "m",
             "decision_implication": "d", "source_section": "Item 1 Business",
             "source_quote": "The F-35 program was cancelled in 2020 by the Department of Defense"},
            # Three is the minimum a step can use; see the terse-answer test below.
            {"empirical_fact": "third", "economic_mechanism": "m",
             "decision_implication": "d", "source_quote": ""},
        ],
        "evaluability": "EVALUATED",
        "conclusion": {"summary": "s", "why_not_higher": "c", "why_not_lower": "f"},
    })
    res = router.evaluate_universal_dossier_factor(
        factor_id="Factor 13", factor_name="Moat", company_name="Lockheed Martin",
        ticker="LMT", dossier_text=_HAY, premise_ids=["P1", "P2", "P3"],
        default_datasets=["OPERATING_MARGIN"], as_of_date="2021-02-11",
    )
    prem = res["structured_premises"]
    assert prem[0].source_quote.startswith("The F-35 program is our largest")
    assert prem[0].source_section == "Item 1 Business"
    # The hallucinated one is dropped, not passed through: a citation that
    # looks checkable and is not is worse than no citation.
    assert prem[1].source_quote == ""
    assert prem[1].source_section == ""


def test_citation_for_premise_is_grounded_only_when_the_premise_quotes_a_document():
    from src.schemas.core import StructuredPremise
    quoted = StructuredPremise(
        premise_id="P1", premise_category="MACRO_TAILWIND", empirical_fact="f",
        economic_mechanism="m", decision_implication="d",
        source_quote="The F-35 program is our largest program", source_section="Item 1 Business",
        citation_ids=["X"], calculation_ids=[])
    bare = StructuredPremise(
        premise_id="P2", premise_category="MACRO_TAILWIND", empirical_fact="f",
        economic_mechanism="m", decision_implication="d",
        citation_ids=["X"], calculation_ids=[])

    # Was looped over macro_wf and micro_wf, which each carried a byte-identical
    # copy of this helper. The 30-step split left one copy in _step_kit, which
    # every one of the thirty steps imports, so there is nothing left to diverge.
    from src.workflows._step_kit import citation_for_premise

    g = citation_for_premise("LMT 2020 Form 10-K", quoted)
    assert g.exact_verbatim_quote == "The F-35 program is our largest program"
    assert g.page_or_coordinate, "a grounded citation must carry a locator"
    d = citation_for_premise("LMT 2020 Form 10-K", bare)
    # An honest derived-metric record, NOT a self-hash dressed as a quote.
    assert d.exact_verbatim_quote == ""
    assert not (d.verification_hash or "").strip()


# ---------------------------------------------------------------------------
# CHAPTER 2 -- Homm's Einleitung, written from the filing rather than typed in
# ---------------------------------------------------------------------------

def test_company_profile_prompt_forbids_inventing_an_undisclosed_split():
    from src.router.prompts import build_company_profile_prompt
    p = build_company_profile_prompt(
        company_name="Cameco", ticker="CCJ", as_of_date="2021-02-11",
        dossier_text="Item 1. Business. Cameco is a uranium producer.",
        financial_facts="Revenue: 1350000000")
    assert "Not disclosed in the filing" in p
    assert "do NOT estimate" in p.lower() or "Do NOT estimate" in p
    # It must not ask for a score: Chapter 2 frames the company, the 30 steps judge it.
    assert "final_score" not in p


def test_author_company_profile_verifies_its_quotes_and_degrades_honestly(monkeypatch):
    router = LLMRouter()
    hay = "Item 1. Business. Cameco is one of the largest global providers of uranium fuel."
    monkeypatch.setattr(router, "is_llm_available", lambda: True)
    monkeypatch.setattr(router.step_cache, "enabled", False)
    monkeypatch.setattr(router, "_call_cli", lambda *a, **k: {
        "business_description": "Cameco is a uranium producer.",
        "customer_breakdown": "Not disclosed in the filing",
        "geographic_breakdown": "North America 62%",
        "source_quotes": [
            "Cameco is one of the largest global providers of uranium fuel",
            "Cameco sells 62% of its uranium into North America",   # not in the dossier
        ],
    })
    prof = router.author_company_profile(
        company_name="Cameco", ticker="CCJ", dossier_text=hay,
        financial_facts="Revenue: 1350000000", as_of_date="2021-02-11")
    assert prof["source_quotes"] == ["Cameco is one of the largest global providers of uranium fuel"]

    # No description at all is a failure, not a half-written profile.
    monkeypatch.setattr(router, "_call_cli", lambda *a, **k: {"business_description": "  "})
    assert router.author_company_profile(
        company_name="Cameco", ticker="CCJ", dossier_text=hay,
        financial_facts="", as_of_date="2021-02-11") is None


def test_pdf_exporter_no_longer_credits_note_22_for_typed_in_splits():
    """The customer and geographic splits were hand-written per ticker in
    src/pipeline.py, and the export credited them to "segment reporting
    disclosures in Note 22 / MD&A" -- a filing coordinate for text no filing
    ever contained."""
    src = (ROOT / "src" / "exporters" / "pdf_exporter.py").read_text()
    body = "\n".join(ln for ln in src.splitlines() if not ln.strip().startswith("#"))
    assert "Note 22" not in body
    assert "company_profile_provenance" in body


def test_no_hand_written_company_profile_remains_in_the_pipeline():
    """UPDATED 2026-09-26. This used to check that every hand-written Chapter 2
    profile (LMT, OTLY, CCJ, NVDA, SAX, ATEC, M8G -- customer and geographic
    splits typed in as fact) was at least labelled as a fixture. The profiles
    are gone: the chapter is written from the filing dossier or says it could
    not be written. No ticker-keyed branch and no fixture list may come back."""
    import src.pipeline as pipeline_mod
    assert not hasattr(pipeline_mod, "_PROFILE_FIXTURE_TICKERS")
    src = (ROOT / "src" / "pipeline.py").read_text()
    # Code only: the comment recording what was removed may quote it.
    code = "\n".join(ln for ln in src.splitlines() if not ln.strip().startswith("#"))
    branch_tickers = set(re.findall(r'"([A-Z0-9]{2,12})" in t_clean', code))
    assert not branch_tickers, f"ticker-keyed profile branches are back: {sorted(branch_tickers)}"
    assert "Department of Defense: ~74%" not in code and "Global diversified customer" not in code


def test_a_terse_model_answer_degrades_instead_of_crashing_the_run(monkeypatch):
    """All 30 evaluators build grounding_evidence from premises[0..2] by
    position. Two premises used to raise IndexError and lose the entire run,
    which at ~50 minutes of live calls per ticker is expensive."""
    router = LLMRouter()
    monkeypatch.setattr(router, "is_llm_available", lambda: True)
    monkeypatch.setattr(router.step_cache, "enabled", False)
    two = {
        "rating": "HIGH",
        "structured_premises": [
            {"empirical_fact": "a", "economic_mechanism": "m", "decision_implication": "d"},
            {"empirical_fact": "b", "economic_mechanism": "m", "decision_implication": "d"},
        ],
        "evaluability": "EVALUATED",
        "conclusion": {"summary": "s", "why_not_higher": "c", "why_not_lower": "f"},
    }
    monkeypatch.setattr(router, "_call_cli", lambda *a, **k: two)
    assert router.evaluate_universal_dossier_factor(
        factor_id="Factor 1", factor_name="Sektor Wind", company_name="X", ticker="X",
        dossier_text=_HAY, premise_ids=["P1", "P2", "P3"], default_datasets=["D"]) is None

    three = dict(two)
    three["structured_premises"] = two["structured_premises"] + [
        {"empirical_fact": "c", "economic_mechanism": "m", "decision_implication": "d"}]
    monkeypatch.setattr(router, "_call_cli", lambda *a, **k: three)
    res = router.evaluate_universal_dossier_factor(
        factor_id="Factor 1", factor_name="Sektor Wind", company_name="X", ticker="X",
        dossier_text=_HAY, premise_ids=["P1", "P2", "P3"], default_datasets=["D"])
    assert res and len(res["structured_premises"]) == 3


# ---------------------------------------------------------------------------
# LOOK-AHEAD IN THE CATALYST LIST
#
# The Step 1 classifier is handed ratios and asked for forward catalysts, with
# no date and no filing text, and its answer is embedded in the dossier every
# one of the 30 steps reads. Measured on 2026-09-02: LMT analysed at
# 2021-02-11 came back with "FY26/27 defense budget uplift" and "F-35 TR-3/
# Block 4 delays"; CCJ at 2019-12-01 with "post-Russian enrichment ban" and
# "spot below $50/lb". All postdate the analysis by two to five years.
# ---------------------------------------------------------------------------

def _archetype_stubs():
    """Minimal market/financials stand-ins carrying every field
    build_archetype_prompt reads, so these stay unit tests rather than
    network-dependent pipeline runs."""
    class _M:
        ticker, company_name, sector, industry = "LMT", "Lockheed Martin", "Industrials", "Aerospace"
        forward_pe = trailing_pe = 14.0
        price_to_book = 20.0
        market_cap = 9.5e10
        order_backlog_usd = 1.47e11

    class _F:
        roic_pct, wacc_pct = 25.0, 8.0
        gross_margin_pct = operating_margin_pct = 13.2
        debt_to_equity, altman_z_score, beneish_m_score = 2.6, 3.1, -2.5
        forward_eps_growth_3yr = 5.0
        eps_growth_3y_pct = 5.0
        forward_eps_growth_3yr_provenance = "SEC_XBRL"
        free_cash_flow = 6.4e9
        patent_citations_count = 100

    return _M(), _F()


def test_archetype_prompt_pins_the_analysis_date():
    from src.router.prompts import build_archetype_prompt

    _M, _F = _archetype_stubs()

    p = build_archetype_prompt(_M, _F, as_of_date="2021-02-11")
    assert "TODAY IS 2021-02-11" in p
    assert "later than 2021-02-11" in p
    # Until 2026-10-16 this pinned "Under Homm's own ruling a recurring backlog
    # is NOT a catalyst" -- one held-out case's reading, which left Factor 16's
    # rubric on 2026-10-07. The prompt states his section's definition instead.
    assert "own ruling" not in p and "backlog is NOT a catalyst" not in p
    assert "course-pdf-34 S4.2.6) a catalyst is an event that moves the price" in p


def test_archetype_result_is_cached_so_a_rerun_is_reproducible(monkeypatch, tmp_path):
    """This was the only uncached LLM call in the pipeline, and its output is
    embedded in all 30 prompts -- so resampling it made every step miss cache
    and resample too (`cache=0h/31m`, 14 of 30 step scores moved)."""
    router = LLMRouter()
    monkeypatch.setattr(router, "is_llm_available", lambda: True)
    monkeypatch.setattr(router.step_cache, "dir", tmp_path)
    monkeypatch.setattr(router.step_cache, "enabled", True)
    calls = []

    def _once(*a, **k):
        calls.append(1)
        return {"archetype": "AVERAGE_GROWERS", "dominant_catalyst": "c"}

    monkeypatch.setattr(router, "_call_cli", _once)

    _M, _F = _archetype_stubs()

    a = router.classify_archetype_and_catalysts(_M, _F, as_of_date="2021-02-11")
    b = router.classify_archetype_and_catalysts(_M, _F, as_of_date="2021-02-11")
    assert a == b and len(calls) == 1, "the archetype call must hit the step cache on a rerun"


def test_dossier_labels_the_classifier_hypotheses_as_unverified():
    """Unlabelled, the catalyst lines read exactly like the measured lines
    above them -- and they are the one part of the dossier no filing backs."""
    src = (ROOT / "src" / "dal" / "dossier.py").read_text()
    assert "HYPOTHESES generated by this" in src
    assert "never quote them as a source" in src


# ---------------------------------------------------------------------------
# RE-AUDIT FIXES (2026-09-06)
#
# The two-axis re-audit found reasoning alignment flat at 20/120 and named
# three concrete defects. These pin the two that were fixed, plus the
# single-scoring-path change.
# ---------------------------------------------------------------------------

def test_factor_1_hands_the_model_the_measured_cycle_phase_and_homms_band():
    """LMT @ 2021-02-11: the model declared the market "unambiguously in a
    late-expansion/Boom phase per Homm's own analytical framework" and applied
    the Boom band (5-6) to rule out 7-8, scoring 6 against Homm's 8. This
    engine's own classifier returns EXPANSION for that date, and so does Homm
    ("mittleren expansiven Zyklus"); Expansion's course band is 7-10. The
    measured phase never reached the model because Factor 1 was the last macro
    factor still passing custom_rubric=None."""
    import inspect
    src = inspect.getsource(macro_wf.evaluate_factor_1_sector_wind)
    assert "factor1_custom_rubric" in src
    assert "custom_rubric=factor1_custom_rubric" in src
    assert "MEASURED CYCLE PHASE" in src
    assert "Do NOT silently reclassify" in src
    # It must carry Homm's reading of the phase, and must NOT carry a score --
    # not this company's, and since 2026-09-16 not his point bands either. His
    # ORDERING is the part of the rule that survives without a scale: expansion
    # most favourable, boom cautious, recession least.
    assert "course-cited reading" in src.lower()
    assert "expansion most favourable" in src.lower()
    for banned in ("Deterministic reference score", "Defend why score is exactly",
                   "Expansion 7-10", "Boom 5-6", "Rezession 1-3", "Recession 1-3"):
        assert banned not in src, f"Factor 1 is handing the model a point band: {banned}"


@pytest.mark.live
def test_the_macro_regime_classifier_agrees_with_homm_on_the_case_dates():
    """The deterministic classifier was RIGHT and the qualitative layer
    overrode it. Pin that, so a future change to the regime thresholds cannot
    quietly reintroduce the disagreement."""
    from src.dal.macro_regime import classify_macro_regime, REGIME_EXPANSION
    # This reads four live series per date (VIX, CPI, the 10Y-2Y spread, the
    # recession indicator). Under suite contention one of them intermittently
    # comes back empty and the regime flips -- which is a provider outage, not
    # the threshold regression this test exists to catch, and the two must not
    # look alike. A genuinely missing input SKIPS and names itself; a complete
    # read that disagrees FAILS.
    for date in ("2021-02-11", "2019-12-01"):          # Homm: mid-expansion, both
        snap = classify_macro_regime(date, "US")
        missing = [name for name, value in (
            ("vix_index", snap.vix_index),
            ("cpi_yoy_pct", snap.cpi_yoy_pct),
            ("yield_spread_10y_2y", snap.yield_spread_10y_2y),
            ("recession_indicator", snap.recession_indicator),
            # CAPE rules out BOOM; without it the classifier names no regime
            # (it used to default to EXPANSION), so it is a required input too.
            ("shiller_cape_pe", snap.shiller_cape_pe),
        ) if value is None]
        if missing:
            pytest.skip(f"{date}: live inputs unavailable ({', '.join(missing)}) -- "
                        f"provider outage, not a classifier disagreement")
        assert snap.regime == REGIME_EXPANSION, (
            f"{date} classified {snap.regime} on a complete read: {snap.rationale}")


def test_cross_sector_hedge_search_does_not_go_through_the_same_sector_wrapper():
    """pairs_engine.find_hedge_candidates filters long_pool to
    `sector == short_sector` BY CONTRACT ("Never returns a cross-sector or
    low-correlation coincidental pairing"). Routing a cross-sector pool through
    it returns empty every time, silently -- which is how the first version of
    this fix looked like it worked while finding nothing. It must use the
    correlation primitive directly and leave that guarantee intact."""
    import inspect
    src = inspect.getsource(micro_wf._factor18_cross_sector_hedge_search)
    code = "\n".join(ln for ln in src.splitlines() if not ln.strip().startswith("#"))
    assert "_pe_compute_price_correlation" in code
    assert "_pe_find_hedge_candidates" not in code

    from src.analytics.pairs_engine import find_hedge_candidates
    pool = [{"ticker": "KO", "sector": "Consumer Defensive"}]
    assert find_hedge_candidates(lambda *a, **k: None, "LMT", "Industrials", pool, "2021-02-11") == []


def test_factor_18_surfaces_the_cross_sector_search_to_the_model():
    """Homm's Alphatec hedge is a long in Ansell Ltd -- deliberately outside the
    sector. A same-sector-only search cannot find that kind of pair, which is
    why Factor 18 scored 0 aligned and 6 divergent across all six cases."""
    import inspect
    src = inspect.getsource(micro_wf.evaluate_factor_18_hedging_quality)
    assert "_factor18_cross_sector_hedge_search" in src
    assert "CROSS-SECTOR SEARCH" in src
    assert "CROSS_SECTOR_HEDGE_SEARCH" in src   # reaches raw_metric_facts too


# The three `_synthesize_*` helpers this used to parametrise over turned out to
# be the same 98-line function under three names, differing only in a
# `premise_category` default no caller ever used; the 30-step split collapsed
# them into _step_kit.synthesize_step, which Points 21-30 go through too.
@pytest.mark.parametrize("id_kwarg", ["Factor 3", "Factor 13", "Factor 20"])
def test_a_live_run_never_falls_back_to_a_deterministic_score(id_kwarg):
    """SINGLE SCORING PATH. A step whose LLM call fails used to drop through to
    the deterministic scorer and be reported beside the authored ones with
    nothing in the score to mark it -- measured on OTLY Point 26, one
    deterministic step inside an otherwise fully-authored 30-step run."""
    from src.workflows.errors import QualitativeLayerFailed
    from src.workflows._step_kit import synthesize_step as synth

    class DeadRouter:
        def is_llm_available(self):
            return True
        def evaluate_factor_unconstrained(self, **kw):
            return None
        def evaluate_factor_structured(self, **kw):
            return None

    kwargs = dict(
        factor_id=id_kwarg, factor_name="x", data_context="ctx",
        premise_ids=["P1"], default_datasets=["S1"], raw_metric_facts=["M: 1"],
        baseline_score=5, floor_param="f", ceiling_param="c",
        router=DeadRouter(), dossier=None,
    )
    sig = __import__("inspect").signature(synth).parameters
    kwargs = {k: v for k, v in kwargs.items() if k in sig}
    with pytest.raises(QualitativeLayerFailed):
        synth(**kwargs)

    # There is no offline deterministic path any more (removed 2026-09-06), so
    # router=None raises too. (This used to expect a deterministic score and had
    # failed ever since -- the router=None family.)
    kwargs["router"] = None
    with pytest.raises(QualitativeLayerFailed):
        synth(**kwargs)


# ---------------------------------------------------------------------------
# THE ANALYSIS HAS TO SURVIVE THE ROUTER
#
# Both router surfaces parse a step's answer, but only `evaluate_factor_structured`
# used to RETURN all of it, and the pipeline takes
# `evaluate_universal_dossier_factor`. So on a live run the model answered SAX
# Point 21 with a valid verdict, the key was dropped on the way out, and the step
# raised on the None -- ending the run at step 21 of 30, after the twenty live
# calls that came before it. (Points 21-30 carried a verdict then; since
# 2026-10-15 no step carries a word at all.)
#
# No test caught it because MeasuringRouter returned the key, so every test
# exercised a double that was strictly more capable than the real thing. These
# assert on the real router with only its transport stubbed.
# ---------------------------------------------------------------------------

# The model writes a verdict and grade defences unasked; none of it is read.
_POINT_RESPONSE = {
    "verdict": "QUALIFIES",
    "structured_premises": [
        {"empirical_fact": f"fact {i}", "economic_mechanism": "m",
         "decision_implication": "d"} for i in range(3)],
    "evaluability": "EVALUATED",
    "conclusion": {"summary": "s", "why_not_higher": "c", "why_not_lower": "f"},
}


@pytest.mark.parametrize("surface", ["evaluate_universal_dossier_factor",
                                     "evaluate_factor_structured"])
def test_both_router_surfaces_return_the_conclusion_they_parsed_and_no_word(monkeypatch, surface):
    router = LLMRouter()
    monkeypatch.setattr(router, "is_llm_available", lambda: True)
    monkeypatch.setattr(router.step_cache, "enabled", False)
    monkeypatch.setattr(router, "_call_cli", lambda *a, **k: dict(_POINT_RESPONSE))

    common = dict(factor_id="Point 21", factor_name="CRV", premise_ids=["P1", "P2", "P3"],
                  default_datasets=["D"])
    if surface == "evaluate_universal_dossier_factor":
        res = router.evaluate_universal_dossier_factor(
            company_name="X", ticker="X", dossier_text=_HAY, **common)
    else:
        res = router.evaluate_factor_structured(data_context="ctx", **common)

    assert res is not None and res["conclusion"] is not None, f"{surface} dropped the conclusion it parsed"
    assert res["conclusion"].summary == "s" and len(res["structured_premises"]) == 3
    assert "verdict" not in res and "rating" not in res
