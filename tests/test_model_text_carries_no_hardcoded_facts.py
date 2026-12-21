"""What reaches the model must be measured or say UNAVAILABLE, and must not
name the held-out case studies.

Found 2026-09-26, after three sweeps (d30ee0d, 3c00b9f, d57e532) had cleared the
step files: the archetype prompt, which runs on every analysis and feeds the
dossier all thirty steps read, illustrated its look-ahead warning with two case
studies by name and date -- and with the later events they must not mention.
Factor 2's measured inputs quoted one case's own score. The no-dossier rubric
table carried four case answers. The sweeps had walked the thirty step files and
nothing else. These tests walk every module whose strings reach the model, and
they test string VALUES through the AST, because several of those phrases were
assembled from implicitly concatenated literals and never existed in the source
as one line.

The second half pins the honest-degrade contract of the same surfaces: an
unmeasured value prints as UNAVAILABLE, never as a model default or a literal
fallback.
"""
import ast
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"

# Every module whose string values can reach the model: prompt builders, the
# method rubric, the step evaluators and their measured inputs, and the DAL
# modules that format text for them.
MODEL_TEXT_FILES = sorted(
    list((SRC / "router").rglob("*.py"))
    + list((SRC / "workflows").rglob("*.py"))
    + [SRC / "dal" / name for name in (
        "macro_regime.py", "dossier.py", "autonomous_discovery.py",
        "industry_momentum.py", "policy_momentum.py", "peer_discovery.py", "sec_segments.py",
        "federal_exposure.py",
    )]
)

# The six held-out case studies: company names, tickers as whole words, the
# course's own analysis dates (ISO and German), and the case-study PDFs.
CASE_IDENTIFIER = re.compile(
    r"lockheed|cameco|oatly|str(?:ö|oe|o)er|alphatec|blockescence|media\s*(?:&|and)\s*games"
    r"|\b(?:LMT|CCJ|OTLY|SAX|ATEC|M8G)\b"
    r"|2021-02-11|2019-12-01|2018-06-09|2019-05-28|2021-08-21|2021-10-20"
    r"|11\.02\.2021|01\.12\.2019|17\.09\.2021|28\.05\.2019|21\.08\.2021|20\.10\.2021"
    r"|course-pdf-(?:3[6-9]|4[01])",
    re.IGNORECASE,
)
# A score: a number out of ten, or Homm's points vocabulary WITH a number
# ("Punktzahl von 1", "Punktzahl (7-10)", "5-6 Punkte"). Forbidden in the step
# rubric sources only: the forensic auditor keeps its own 0-10 scale, and the
# structured prompt names "a neutral 5/10" as an example of what an implication
# must NOT say.
#
# Narrowed 2026-09-28 from any "Punktzahl" / "Punkte" at all. Since 2026-09-27
# a step is graded in Homm's own WORDS -- HIGH / NEUTRAL / LOW, his "hohe /
# neutrale / niedrige Punktzahl" -- and homm_method.py maps the two for the
# model with ratings on (with ratings off test_word_ratings bans the whole
# vocabulary from every prompt). A grade word is not a score; a number is.
SCORE_TEXT = re.compile(
    r"\b\d{1,2}(?:\.\d)?\s*/\s*10\b"
    r"|Punktzahl(?:en)?\s+(?:von\s+)?\(?\s*\d"
    r"|\b\d{1,2}(?:\s*-\s*\d{1,2})?\s+Punkte\b"
)


def _string_values(path: Path):
    """(lineno, value) for every non-docstring string VALUE in a module. The
    parser has already joined implicitly concatenated literals; f-string holes
    show as {}."""
    tree = ast.parse(path.read_text(), filename=str(path))
    docstrings = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            body = node.body
            if (body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant)
                    and isinstance(body[0].value.value, str)):
                docstrings.add(id(body[0].value))
    parts_of_fstrings = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.JoinedStr):
            parts_of_fstrings.update(id(v) for v in node.values)
    for node in ast.walk(tree):
        if id(node) in docstrings or id(node) in parts_of_fstrings:
            continue
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            yield node.lineno, node.value
        elif isinstance(node, ast.JoinedStr):
            yield node.lineno, "".join(
                v.value if isinstance(v, ast.Constant) else "{}" for v in node.values)


def _json_strings(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from _json_strings(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _json_strings(v, f"{path}[{i}]")
    elif isinstance(obj, str):
        yield path, obj


def test_no_model_text_module_names_a_case_study():
    hits = []
    for path in MODEL_TEXT_FILES:
        for lineno, value in _string_values(path):
            for m in CASE_IDENTIFIER.finditer(value):
                context = value[max(0, m.start() - 50):m.end() + 50].replace("\n", " ")
                hits.append(f"{path.relative_to(ROOT)}:{lineno}: ...{context}...")
    assert not hits, "held-out case studies named in model-visible text:\n" + "\n".join(hits)


# A rule justified by the held-out cases is an answer by another route: the
# Factor 3, 5 and 18 prompts each cited the case studies for a rule ("the
# course's own case-study rule", "this engine's own case-study-verified
# calibration", "his own worked examples") until 2026-10-07. Each now cites the
# method chapter or the theory chapter that states the rule.
# "worked cases" and "his practice" since 2026-10-07: Factor 1 told the model
# that "every one of his own worked cases" anticipates the next phase, and
# "where his text and his practice disagree, follow the practice".
CASE_JUSTIFICATION = re.compile(
    r"worked (?:examples?|cases?)|case[- ]stud(?:y|ies)[- ](?:rule|convention|verified|calibrat\w*|anchor)"
    r"|own case[- ]stud|calibrat\w*|course-pdf-(?:3[6-9]|4[01])\b|(?:his|homm's) (?:own )?practice"
    # "under Homm's own ruling" carried one held-out case's reading into the
    # archetype prompt and Factor 16's focus line until 2026-10-16.
    r"|(?:his|homm's) (?:own )?ruling",
    re.IGNORECASE)


def test_no_model_text_justifies_a_rule_by_the_case_studies():
    hits = []
    for path in MODEL_TEXT_FILES:
        for lineno, value in _string_values(path):
            for m in CASE_JUSTIFICATION.finditer(value):
                context = value[max(0, m.start() - 60):m.end() + 40].replace("\n", " ")
                hits.append(f"{path.relative_to(ROOT)}:{lineno}: ...{context}...")
    assert not hits, "a rule justified by the held-out cases in model-visible text:\n" + "\n".join(hits)


# Case answers that reached model-visible text in English, unnamed, and that the
# name, score, quotation and justification scans above all passed: found by the
# two-reader evaluation of 2026-11-24 and the audit that followed it (Rule 2).
# Each was one held-out case's conclusion, reading or conduct, stated as a rule
# or attributed to Homm. The comments that record their removal are not strings.
WITHDRAWN_CASE_READINGS = (
    "almost none of the tailwind",          # Factor 4: one case's reading of a weak correlation
    "Capital Preservation",                 # Factor 12: one case's value preservation, by industry word
    "preserving value at a trough",         # Factor 12's focus line, the same reading
    "Homm himself makes",                   # Factor 15: a pre-profit rule his method does not state
    "his stated reason",
    "value it relatively",                  # Factor 15's focus line, the same rule
    "records this himself",                 # Point 29: what he did in the cases
    "records his own gaps",                 # Step 1: the same conduct
    "could not reach an operator",          # every step's rubric: what his team did in the cases
    "challenger category",                  # Factor 2: what he cites in one case
    "outdoor-advertising market",           # Factor 2: one case's industry as the example
)


def test_no_model_text_carries_a_withdrawn_case_reading():
    hits = []
    for path in MODEL_TEXT_FILES:
        for lineno, value in _string_values(path):
            for phrase in WITHDRAWN_CASE_READINGS:
                if phrase.lower() in value.lower():
                    hits.append(f"{path.relative_to(ROOT)}:{lineno}: {phrase!r}")
    assert not hits, "a withdrawn case reading in model-visible text:\n" + "\n".join(hits)


def test_method_spec_names_no_case_study():
    spec = json.loads((SRC / "router" / "data" / "homm_method_spec.json").read_text())
    hits = [f"{p}: {s[:120]}" for p, s in _json_strings(spec) if CASE_IDENTIFIER.search(s)]
    assert not hits, "\n".join(hits)


def test_step_rubric_sources_carry_no_score_text():
    files = sorted((SRC / "workflows").rglob("step_*.py")) + [
        SRC / "workflows" / "measured.py", SRC / "workflows" / "_step_kit.py",
        SRC / "router" / "homm_method.py",
    ]
    hits = []
    for path in files:
        for lineno, value in _string_values(path):
            for m in SCORE_TEXT.finditer(value):
                context = value[max(0, m.start() - 50):m.end() + 40].replace("\n", " ")
                hits.append(f"{path.relative_to(ROOT)}:{lineno}: ...{context}...")
    assert not hits, "score text in a step rubric source:\n" + "\n".join(hits)


# ---------------------------------------------------------------------------
# The no-dossier path reads Homm's method, not the retired paraphrase table.
# ---------------------------------------------------------------------------

def test_structured_prompt_uses_the_method_rubric_and_the_paraphrase_table_is_gone():
    from src.router import prompts

    assert not hasattr(prompts, "FACTOR_RUBRICS")
    prompt = prompts.build_factor_prompt("Factor 9", "Government Involvement", "DATA")
    assert "Florian Homm's own analytical step Factor 9" in prompt
    assert not CASE_IDENTIFIER.search(prompt)


def test_archetype_prompt_states_the_look_ahead_rule_without_examples():
    from src.router.prompts import ARCHETYPE_CLASSIFIER_PROMPT

    assert "later than {as_of_date}" in ARCHETYPE_CLASSIFIER_PROMPT
    for later_event in ("enrichment ban", "FY26/27", "TR-3", "Block 4"):
        assert later_event not in ARCHETYPE_CLASSIFIER_PROMPT


# ---------------------------------------------------------------------------
# Unmeasured values print as UNAVAILABLE, never as a default.
# ---------------------------------------------------------------------------

def _bare_models():
    from src.dal.models import FinancialStatementData, MacroEconomicData, TickerMarketData

    market = TickerMarketData(ticker="XYZ", company_name="XYZ Corp", current_price=10.0)
    return market, FinancialStatementData(), MacroEconomicData()


def test_dossier_prints_unmeasured_values_as_unavailable():
    from src.dal.dossier import CompanyContextDossier

    market, fin, macro = _bare_models()
    # A price is present but the market record's provenance says it was not
    # measured; nothing on the statements side was measured at all.
    dossier = CompanyContextDossier(
        ticker="XYZ", company_name="XYZ Corp", sector="Technology", industry="Software",
        analysis_date="2021-01-04", market=market, macro=macro, financials=fin)
    text = dossier.format_dossier_text()
    facts = "\n".join(dossier.get_all_metric_facts())

    for line in ("Current Price: UNAVAILABLE", "Market Cap: UNAVAILABLE",
                 "Short Interest % of Float: UNAVAILABLE", "Current Ratio: UNAVAILABLE",
                 "Beneish M-Score: UNAVAILABLE", "Total Revenue: UNAVAILABLE"):
        assert line in text, line
    for fact in ("CURRENT_STOCK_PRICE: UNAVAILABLE", "SHORT_INTEREST_FLOAT_PCT: UNAVAILABLE",
                 "PEER_MEDIAN_PE: UNAVAILABLE", "BENEISH_M_SCORE: UNAVAILABLE"):
        assert fact in facts, fact
    # The literal that used to stand in for a missing short interest.
    assert "1.2%" not in text


def test_dossier_filing_headings_name_no_case_fact():
    from src.dal.dossier import CompanyContextDossier
    from src.dal.sec_text_fetcher import SECFilingSections

    market, fin, macro = _bare_models()
    dossier = CompanyContextDossier(
        ticker="XYZ", company_name="XYZ Corp", sector="Technology", industry="Software",
        analysis_date="2021-01-04", market=market, macro=macro, financials=fin,
        sec_filing_sections=SECFilingSections(ticker="XYZ", item_1_business="We sell software."))
    text = dossier.format_dossier_text()
    assert "[Item 1: Business]" in text
    for steer in ("Co-Packer", "Offtake", "Cash Burn", "Liquidity Runway"):
        assert steer not in text


def test_dossier_without_a_date_is_dated_today_not_a_fixed_day(monkeypatch):
    from datetime import date
    from src.dal import dossier as dossier_module
    from src.dal import foreign_filing_fetcher

    monkeypatch.setattr(foreign_filing_fetcher, "fetch_structured_filing_sections",
                        lambda *a, **k: None)
    market, fin, macro = _bare_models()

    class _NoFilings:
        def fetch_structured_filing_sections(self, ticker, as_of_date=None):
            return None

    d = dossier_module.CompanyContextDossier.build_from_dal(
        market=market, financials=fin, macro=macro, analysis_date=None,
        sec_text_fetcher=_NoFilings())
    assert d.analysis_date == date.today().isoformat()


def test_archetype_prompt_prints_unmeasured_values_as_unavailable():
    from src.router.prompts import build_archetype_prompt

    market, fin, _ = _bare_models()
    prompt = build_archetype_prompt(market, fin, as_of_date="2021-01-04")
    profile = prompt[prompt.index("INPUT COMPANY PROFILE"):prompt.index("INSTRUCTIONS")]
    for field in ("Market Cap: UNAVAILABLE", "Altman Z-Score: UNAVAILABLE",
                  "Beneish M-Score: UNAVAILABLE", "Debt-to-Equity: UNAVAILABLE",
                  "Gross Margin: UNAVAILABLE", "Trailing 3Y EPS Growth (filed results, not a forecast): UNAVAILABLE"):
        assert field in profile, field
    assert "Market Cap: $0" not in profile


def test_unresolved_identity_reads_unavailable_not_a_placeholder():
    """A failed identity lookup leaves company name, sector and industry None.
    They used to reach the model as the "General" / ticker-string sentinels,
    and after the model went None-safe, as the word "None"."""
    from src.dal.dossier import CompanyContextDossier
    from src.dal.models import TickerMarketData
    from src.router import prompts

    _, fin, macro = _bare_models()
    # A sector string the lookup did not vouch for is not a sector.
    market = TickerMarketData(ticker="XYZ", sector="General", industry="General")
    dossier = CompanyContextDossier(
        ticker="XYZ", company_name=None, sector=None, industry=None,
        analysis_date="2021-01-04", market=market, macro=macro, financials=fin)
    texts = [
        dossier.format_dossier_text(),
        prompts.build_archetype_prompt(market, fin, as_of_date="2021-01-04"),
        prompts.build_archetype_prompt(market, fin, anonymize=True, as_of_date="2021-01-04"),
        prompts.build_metric_ideation_prompt("XYZ", None, None, None, "summary"),
        prompts.build_unconstrained_factor_prompt("Factor 9", "Government", None, "XYZ", "DOSSIER"),
        prompts.build_company_profile_prompt(None, "XYZ", "2021-01-04", "DOSSIER", "FACTS"),
    ]
    for text in texts:
        m = re.search(r"\bNone\b|\bGeneral\b", text)
        assert not m, text[max(0, m.start() - 150):m.end() + 50]
    assert "Sector: UNAVAILABLE | Industry: UNAVAILABLE" in texts[0]


def test_dossier_prints_no_setup_the_target_resolver_did_not_produce():
    """Without a target source, step1 pins target and stop to the price and the
    CRV to 1.0, and the schema defaults are a 3.0 CRV at a $0.00 target."""
    from src.dal.dossier import CompanyContextDossier
    from src.dal.sec_text_fetcher import SECFilingSections
    from src.schemas.archetype import CompanyArchetypeProfile

    market, fin, macro = _bare_models()
    ap = CompanyArchetypeProfile(archetype="NEUTRAL_MARKET_PERFORMER", is_long_candidate=True, ticker="XYZ", crv_ratio=1.0, target_price=10.0,
                                 stop_loss_price=10.0, target_price_source="UNAVAILABLE")
    text = CompanyContextDossier(
        ticker="XYZ", company_name="XYZ Corp", sector=None, industry=None,
        analysis_date="2021-01-04", market=market, macro=macro, financials=fin, archetype=ap,
        sec_filing_sections=SECFilingSections(ticker="XYZ")).format_dossier_text()
    assert "CRV Setup: UNAVAILABLE (Target: UNAVAILABLE, Stop: UNAVAILABLE" in text
    assert "Dominant Catalyst: UNAVAILABLE" in text
    # A filing that was not obtained reads UNAVAILABLE under each Item, not blank.
    assert "[Item 1: Business]\nUNAVAILABLE" in text
    assert "Filing source: UNAVAILABLE" in text


def test_dossier_short_interest_is_scaled_from_the_fraction_it_is_stored_as():
    from src.dal.dossier import CompanyContextDossier
    from src.dal.models import TickerMarketData

    _, fin, macro = _bare_models()
    market = TickerMarketData(ticker="XYZ", short_percent_of_float=0.012,
                              market_data_provenance="YAHOO_PRICE_HISTORY")
    dossier = CompanyContextDossier(
        ticker="XYZ", company_name="XYZ Corp", sector=None, industry=None,
        analysis_date="2021-01-04", market=market, macro=macro, financials=fin)
    assert "SHORT_INTEREST_FLOAT_PCT: 1.2%" in dossier.get_all_metric_facts()


def test_a_step_without_a_method_entry_has_no_stand_in_rubric():
    from src.router import prompts

    with pytest.raises(ValueError, match="no Homm method entry"):
        prompts.build_factor_prompt("Factor 99", "Unknown", "DATA", custom_rubric="MEASURED")
    with pytest.raises(ValueError, match="no Homm method entry"):
        prompts.build_unconstrained_factor_prompt("Factor 99", "Unknown", "X", "X", "DOSSIER")


def test_judgment_focus_lines_carry_no_worked_figures():
    """Factor 7's focus line illustrated the asymmetry with one held-out case
    study's own scenario moves and probabilities, verbatim from its scoring
    paragraph, in every company's Factor 7 prompt."""
    from src.router.homm_method import QUALITATIVE_FOCUS

    hits = {k: v for k, v in QUALITATIVE_FOCUS.items() if re.search(r"\d+(?:\.\d+)?\s*%", v)}
    assert not hits, hits


# ---------------------------------------------------------------------------
# Discovery: figures come from the source, on the analysis date, or not at all.
# ---------------------------------------------------------------------------

def test_stated_figure_takes_the_figure_not_the_year_and_keeps_ranges():
    from src.dal.autonomous_discovery import _stated_figure

    assert _stated_figure("In 2021, approximately 76% of our volume was co-packed.") == (76.0, "%")
    assert _stated_figure("Our total backlog was $147.1 billion at year end.") == (147.1, "$B")
    assert _stated_figure("Runway is estimated at 10 to 14 months.") == ("10 to 14", " months")
    assert _stated_figure("We employed 12,500 people in 2020.") is None


def test_sec_text_discovery_quotes_the_filing_on_the_analysis_date():
    from src.dal.autonomous_discovery import AutonomousDataDiscoveryService
    from src.dal.sec_text_fetcher import SECFilingSections

    service = AutonomousDataDiscoveryService(as_of_date="2021-01-04")
    seen = {}
    sentence = "Our three largest customers accounted for 38% of our net sales in 2020."

    def _sections(ticker, as_of_year=None, as_of_date=None):
        seen["as_of_date"] = as_of_date
        return SECFilingSections(ticker=ticker, item_1_business=f"We make widgets. {sentence} We ship worldwide.")

    service.sec_text_fetcher.fetch_structured_filing_sections = _sections
    res = service._fetch_sec_contract_or_text_metric("customer_concentration", "XYZ")
    assert res is not None
    val, quote, _url, unit, _src = res
    assert seen["as_of_date"] == "2021-01-04"
    assert (val, unit) == (38.0, "%")
    assert quote == sentence

    # A topic the filing states no figure for is unavailable -- not the first
    # sentence of Item 1 with a value of 1.0, as it used to be.
    assert service._fetch_sec_contract_or_text_metric("uranium_contract_floor", "XYZ") is None


def test_discovery_providers_without_a_source_return_nothing():
    from src.dal.autonomous_discovery import AutonomousDataDiscoveryService

    market, fin, _ = _bare_models()
    service = AutonomousDataDiscoveryService(as_of_date="2021-01-04")
    assert service._fetch_cboe_index_metric("^VIX") is None
    for query in ("analyst_upside", "insider_ownership", "days_to_cover", "current_ratio",
                  "return_on_equity", "return_on_assets"):
        assert service._fetch_yfinance_extended_metric(query, "XYZ", market, fin) is None, query


def test_world_bank_values_come_only_from_years_that_had_ended(monkeypatch):
    from src.dal import macro_regime
    from src.dal.autonomous_discovery import AutonomousDataDiscoveryService

    series = {"2018": 1.0, "2019": 2.0, "2020": 3.0, "2021": 4.0}
    assert macro_regime.elapsed_world_bank_years(series, "2021-02-11") == [2020, 2019, 2018]

    monkeypatch.setattr(macro_regime, "fetch_world_bank_full_series", lambda code, country: series)
    assert macro_regime.get_point_in_time_world_bank_value("X", "US", "2021-02-11") == 3.0

    res = AutonomousDataDiscoveryService(as_of_date="2021-02-11")._fetch_world_bank_metric("SP.POP.GROW", "US")
    assert res is not None
    val, quote, _url, _unit = res
    assert val == 3.0 and "2020" in quote

    monkeypatch.setattr(macro_regime, "fetch_world_bank_full_series", lambda code, country: {})
    assert AutonomousDataDiscoveryService(as_of_date="2021-02-11")._fetch_world_bank_metric("SP.POP.GROW", "US") is None


def test_demand_driver_trend_note_quotes_no_case():
    from src.dal.macro_regime import format_demand_driver_trend

    note = format_demand_driver_trend("defense", {
        "available": True, "now": 3.1, "history": {"3y_ago": 4.0, "5y_ago": 5.2},
        "change": -2.1, "direction": "DECELERATING"})
    assert "saturat" in note.lower()
    assert not CASE_IDENTIFIER.search(note) and not SCORE_TEXT.search(note)


def test_top_down_steps_are_not_shown_the_companys_valuation_target():
    """2026-10-06: Factor 7, a purely top-down risk-reward, took Lockheed's DCF
    target (+186.8%) from this block as its upside scenario. Factors 1-10 judge
    the market and the industry; the company steps still see the target."""
    from src.dal.dossier import CompanyContextDossier
    from src.schemas.archetype import CompanyArchetypeProfile
    from src.workflows._step_kit import TOP_DOWN_STEPS

    market, fin, macro = _bare_models()
    archetype = CompanyArchetypeProfile(
        ticker="XYZ", archetype="AVERAGE_GROWERS", is_long_candidate=True,
        has_multiple_operating_segments=False, 
        target_price=972.53, stop_loss_price=305.23, crv_ratio=18.7, target_price_source="DCF")
    dossier = CompanyContextDossier(
        ticker="XYZ", company_name="XYZ Corp", sector="Industrials", industry="Aerospace & Defense",
        analysis_date="2021-02-11", market=market, macro=macro, financials=fin, archetype=archetype)
    assert "Target Source: DCF" in dossier.format_dossier_text()
    top_down = dossier.format_dossier_text(top_down=True)
    assert "972" not in top_down and "Target Source" not in top_down
    assert "not shown to this step" in top_down and "AVERAGE_GROWERS" in top_down
    assert TOP_DOWN_STEPS == {f"Factor {n}" for n in range(1, 11)}


def test_a_step_sees_only_the_parts_of_the_thesis_its_question_is_about():
    """2026-10-15: shown to every step, the target, the stop and the Step 1
    catalyst and kill-factor hypotheses were tested again in nearly every one.
    A step whose question is not the company's value against its price, or not
    the thesis's catalyst, timing or invalidation, is told they are withheld."""
    from src.dal.dossier import CompanyContextDossier
    from src.schemas.archetype import CompanyArchetypeProfile
    from src.workflows._step_kit import THESIS_STEPS, VALUATION_STEPS

    market, fin, macro = _bare_models()
    archetype = CompanyArchetypeProfile(
        ticker="XYZ", archetype="AVERAGE_GROWERS", is_long_candidate=True,
        has_multiple_operating_segments=False, 
        target_price=972.53, stop_loss_price=305.23, crv_ratio=18.7, target_price_source="DCF",
        dominant_catalyst="A budget vote", primary_kill_factor="A programme cut",
        discovered_catalysts=["A budget vote"], discovered_kill_factors=["A programme cut"])
    dossier = CompanyContextDossier(
        ticker="XYZ", company_name="XYZ Corp", sector="Industrials", industry="Aerospace & Defense",
        analysis_date="2021-02-11", market=market, macro=macro, financials=fin, archetype=archetype)
    full = dossier.format_dossier_text()
    assert "Target Source: DCF" in full and "A budget vote" in full and "A programme cut" in full
    neither = dossier.format_dossier_text(valuation=False, thesis=False)
    for withheld in ("972", "305.23", "Target Source", "A budget vote", "A programme cut", "HYPOTHESES"):
        assert withheld not in neither, withheld
    assert "its question is not this company's value against its price" in neither
    assert "its question is not the thesis's catalyst" in neither
    assert "AVERAGE_GROWERS" in neither
    assert VALUATION_STEPS == {"Factor 15", "Factor 17", "Point 21", "Point 22", "Point 25", "Point 26", "Point 27"}
    assert THESIS_STEPS == {"Factor 16", "Point 22", "Point 24", "Point 26", "Point 27"}


def test_synthesis_passes_each_step_its_part_of_the_thesis():
    from src.workflows._step_kit import synthesize_step
    from tests.measuring_router import MeasuringRouter

    seen = {}

    class Dossier:
        ticker, company_name, analysis_date = "XYZ", "XYZ Corp", "2021-02-11"

        def format_dossier_text(self, focus_category=None, top_down=False, valuation=True, thesis=True, filing=True):
            seen.update(top_down=top_down, valuation=valuation, thesis=thesis)
            return "dossier"

    for step, flags in (("Factor 7", (True, False, False)), ("Factor 13", (False, False, False)),
                        ("Factor 16", (False, False, True)), ("Point 21", (False, True, False)),
                        ("Point 27", (False, True, True)), ("Point 29", (False, False, False))):
        synthesize_step(step, "n", "", ["P1", "P2", "P3"], ["S1"], [], router=MeasuringRouter(), dossier=Dossier())
        assert (seen["top_down"], seen["valuation"], seen["thesis"]) == flags, step


def test_the_top_down_filing_switch_withholds_the_filings_from_factors_1_to_10_only(monkeypatch):
    """HOMM_TOP_DOWN_FILING=0: the measurement of whether the whole annual
    report pulls the macro steps toward company detail (2026-10-15)."""
    from src.workflows._step_kit import synthesize_step, top_down_filing
    from tests.measuring_router import MeasuringRouter

    seen = {}

    class Dossier:
        ticker, company_name, analysis_date = "XYZ", "XYZ Corp", "2021-02-11"

        def format_dossier_text(self, focus_category=None, top_down=False, valuation=True, thesis=True,
                                filing=True):
            seen["filing"] = filing
            return "dossier"

    def ask(step):
        synthesize_step(step, "n", "", ["P1", "P2", "P3"], ["S1"], [], router=MeasuringRouter(), dossier=Dossier())
        return seen["filing"]

    monkeypatch.delenv("HOMM_TOP_DOWN_FILING", raising=False)
    assert top_down_filing() and ask("Factor 3") and ask("Factor 13")
    monkeypatch.setenv("HOMM_TOP_DOWN_FILING", "0")
    assert not top_down_filing() and not ask("Factor 3") and ask("Factor 13") and ask("Point 21")


def test_each_verification_point_is_told_to_answer_its_own_question():
    from src.router.homm_method import POINT_SCOPE, build_method_rubric
    for n in range(21, 31):
        assert POINT_SCOPE in (build_method_rubric(f"Point {n}") or ""), n
    for n in range(1, 21):
        assert POINT_SCOPE not in (build_method_rubric(f"Factor {n}") or ""), n


def test_each_point_is_told_the_factors_weighed_the_filing_and_the_switch_takes_it_back(monkeypatch):
    """2026-10-16: an unfunded pension plan and a tax change's cash effect, the
    two most material items in one case's filing, came up in 9 and 10 of the
    ten points, nearly all flagged as an emergent insight."""
    from src.router.homm_method import POINT_FILING_SCOPE, POINT_SCOPE, build_method_rubric
    monkeypatch.delenv("HOMM_POINT_FILING_SCOPE", raising=False)
    on = {n: build_method_rubric(f"Point {n}") or "" for n in range(21, 31)}
    for n, rubric in on.items():
        assert POINT_SCOPE + "\n" + POINT_FILING_SCOPE in rubric, n
    for n in range(1, 21):
        assert POINT_FILING_SCOPE not in (build_method_rubric(f"Factor {n}") or ""), n
    monkeypatch.setenv("HOMM_POINT_FILING_SCOPE", "0")
    for n, rubric in on.items():
        # Off is the prompt asked before the note, byte for byte.
        assert build_method_rubric(f"Point {n}") == rubric.replace("\n" + POINT_FILING_SCOPE, ""), n


def test_factor13_reads_pricing_power_by_homms_own_definition():
    """2026-10-15: the step carried engine rules with no course source -- "an
    anchor shareholder or a large customer is not a switching cost", "contract
    length or ownership structure is not that evidence". It now carries his
    definition from the theory chapter the step is mapped to."""
    from src.workflows.micro import evaluate_factor_13_moat_margins
    from tests.measuring_router import MeasuringRouter, _StubDossier
    market, fin, _ = _bare_models()
    router = MeasuringRouter()
    evaluate_factor_13_moat_margins(fin, market, router=router, dossier=_StubDossier())
    told = router.measured
    assert "course-pdf-30.pdf" in told and "without having to accept significant losses of revenue" in told
    assert "not subject to price regulation" in told
    for dropped in ("is not a switching cost", "contract length or ownership structure", "KEEP TWO OF HIS"):
        assert dropped not in told, dropped


def test_factor13_weighs_both_of_homms_conditions_for_bargaining_power():
    """2026-10-16: the step was told to read the customers' bargaining power,
    but not his rule for when buyers are strong -- a concentrated customer base,
    and a product with little differentiation and so low switching costs
    (course-pdf-29.pdf p.9) -- nor its mirror for suppliers: few of them for the
    product, and no substitute for it."""
    from src.workflows.micro import evaluate_factor_13_moat_margins
    from tests.measuring_router import MeasuringRouter, _StubDossier
    market, fin, _ = _bare_models()
    router = MeasuringRouter()
    evaluate_factor_13_moat_margins(fin, market, router=router, dossier=_StubDossier())
    told = router.measured
    assert "course-pdf-29.pdf" in told
    for rule in ("If the customer base is concentrated and dominated by a few strong players",
                 "little product differentiation, and therefore low switching costs",
                 "only a few suppliers for a particular product",
                 "no possibility of substitution by similar products"):
        assert rule in told, rule
    # The rule, not his illustration of it (car-parts suppliers, several per
    # carmaker): an example is an analogy the model reaches for.
    for example in ("car-parts", "car parts", "carmaker", "automobile", "automotive"):
        assert example not in told.lower(), example


# ---------------------------------------------------------------------------
# THE TOP-DOWN LENS (2026-10-16; on by default, HOMM_TOP_DOWN_LENS=0 turns it off)
#
# Factors 1-10 are the top-down half of Homm's method (course-pdf-34.pdf
# S4.1.7), but the template every step shares asked each premise how its fact
# moves the company's "margins, unit economics, ROIC, or competitive moat" and
# to quote the company's filing. With the lens, a macro step is asked how its
# fact moves the economy, the market or the industry; every other step, and
# every step with the switch off, is asked exactly what it was asked before --
# which is what lets the cached answers replay as a measurement's baseline.
# ---------------------------------------------------------------------------
_ALL_STEPS = [f"Factor {n}" for n in range(1, 21)] + [f"Point {n}" for n in range(21, 31)]


def _step_prompts(step_id):
    from src.router.prompts import build_factor_prompt, build_unconstrained_factor_prompt
    return (build_unconstrained_factor_prompt(step_id, "n", "XYZ Corp", "XYZ", "DOSSIER", custom_rubric="MEASURED"),
            build_factor_prompt(step_id, "n", "CONTEXT", custom_rubric="MEASURED"))


def test_every_line_the_top_down_lens_replaces_is_in_its_template_once():
    """A later edit of one of these template lines would silently take it out
    of the lens; this names the line instead."""
    from src.router.prompts import (SYSTEM_BASE_PROMPT, TOP_DOWN_DOSSIER_LINES, TOP_DOWN_FALLBACK_LINES,
                                    UNCONSTRAINED_FACTOR_PROMPT)
    for template, pairs in ((UNCONSTRAINED_FACTOR_PROMPT, TOP_DOWN_DOSSIER_LINES),
                            (SYSTEM_BASE_PROMPT, TOP_DOWN_FALLBACK_LINES)):
        for company_line, top_down_line in pairs:
            assert template.count(company_line) == 1, company_line
            assert top_down_line not in template, top_down_line


def test_the_top_down_lens_switched_off_asks_every_step_as_before(monkeypatch):
    from src.router.homm_method import TOP_DOWN_SCOPE, build_method_rubric, top_down_lens
    from src.router.prompts import TOP_DOWN_DOSSIER_LINES, TOP_DOWN_FALLBACK_LINES
    monkeypatch.setenv("HOMM_TOP_DOWN_LENS", "0")
    assert not top_down_lens()
    for step in _ALL_STEPS:
        dossier, fallback = _step_prompts(step)
        assert TOP_DOWN_SCOPE not in (build_method_rubric(step) or ""), step
        assert TOP_DOWN_SCOPE not in dossier and TOP_DOWN_SCOPE not in fallback, step
        for prompt, pairs in ((dossier, TOP_DOWN_DOSSIER_LINES), (fallback, TOP_DOWN_FALLBACK_LINES)):
            for company_line, top_down_line in pairs:
                assert company_line in prompt and top_down_line not in prompt, (step, company_line)


def test_the_top_down_lens_asks_factors_1_to_10_about_the_market_and_the_industry_by_default(monkeypatch):
    """On by default since 2026-10-16, after Lockheed and Cameco were measured
    both ways."""
    from src.router.homm_method import TOP_DOWN_SCOPE, TOP_DOWN_STEPS, build_method_rubric, top_down_lens
    from src.router.prompts import TOP_DOWN_DOSSIER_LINES, TOP_DOWN_FALLBACK_LINES, step_inputs
    monkeypatch.setenv("HOMM_TOP_DOWN_LENS", "0")
    before = {step: _step_prompts(step) for step in _ALL_STEPS}
    monkeypatch.delenv("HOMM_TOP_DOWN_LENS", raising=False)
    assert top_down_lens()
    assert TOP_DOWN_STEPS == {f"Factor {n}" for n in range(1, 11)}
    for step in _ALL_STEPS:
        dossier, fallback = _step_prompts(step)
        if step not in TOP_DOWN_STEPS:
            assert (dossier, fallback) == before[step], step
            continue
        assert TOP_DOWN_SCOPE in (build_method_rubric(step) or ""), step
        assert TOP_DOWN_SCOPE in dossier and TOP_DOWN_SCOPE in fallback, step
        for prompt, pairs in ((dossier, TOP_DOWN_DOSSIER_LINES), (fallback, TOP_DOWN_FALLBACK_LINES)):
            for company_line, top_down_line in pairs:
                assert top_down_line in prompt and company_line not in prompt, (step, top_down_line)
        assert "margins, unit economics, ROIC" not in dossier, step
        # The independent check reads the step's method as the step was shown it.
        assert TOP_DOWN_SCOPE in step_inputs(step, "n", "XYZ Corp", "XYZ", "DOSSIER").text, step
    for off in ("0", "off", "false", "no"):
        monkeypatch.setenv("HOMM_TOP_DOWN_LENS", off)
        assert _step_prompts("Factor 1") == before["Factor 1"], off
    for on in ("1", "on", ""):
        monkeypatch.setenv("HOMM_TOP_DOWN_LENS", on)
        assert TOP_DOWN_SCOPE in _step_prompts("Factor 1")[0], on


# ---------------------------------------------------------------------------
# NO CASE STUDY QUOTED, NAMED OR NOT (2026-10-07)
#
# The tests above look for the cases' names, tickers and dates. Homm's case
# verdicts reached the model without any of those: Factors 6, 13, 16 and 19 and
# Points 24 and 29 quoted them as "his decision rules", labelled course-pdf-34 --
# "keine spektakulaeren Katalysatoren wie bei Wachstumsunternehmen" is his
# Lockheed verdict, "ein stagnierender Markt bringt immer ein negatives Momentum"
# his Stroeer verdict with the words reordered, "weist keinerlei Burggraeben auf"
# his Alphatec verdict. This compares every model-facing string with the course
# PDFs themselves: a phrase that occurs in a case study, verbatim or as the same
# words in another order, and in neither the method chapter nor the theory
# chapters the rubrics cite, is a case answer.
#
# The PDFs are not in the repository (freehomes/ is gitignored), so this runs
# where they are and skips elsewhere -- CI included.
# ---------------------------------------------------------------------------
import shutil
import subprocess

COURSE = ROOT / "freehomes"
_CASE_PDFS = {"OTLY": 36, "LMT": 37, "CCJ": 38, "SAX": 39, "ATEC": 40, "M8G": 41}
_RULE_PDFS = (34, 28, 29, 30, 32)    # the method chapter and the theory chapters
_FOLD = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss", "Ä": "ae", "Ö": "oe", "Ü": "ue"})
_STOP = frozenset("der die das und ist nicht wie bei ein eine einer einen eines mit fuer auf sich wird es zu "
                  "von dass noch auch kann wir sind kein keine den dem des im in an als oder aber so sie er "
                  "hier zum zur the and for with that this".split())
# Homm's verdicts are German; a fragment with none of these words is not one of
# them (English finance terms such as "Operating Cash Flow" occur in a case too).
_GERMAN = frozenset("der die das und ist nicht wie bei ein eine einer einen eines mit fuer auf sich wird zu "
                    "von dass noch auch kann wir sind kein keine keinerlei den dem des im oder aber zum zur "
                    "werden hat haben sehr nur immer eher weniger mehr alle als da um weist durch".split())
_HAVE_COURSE = bool(shutil.which("pdftotext")) and all(
    (COURSE / f"course-pdf-{n}.pdf").exists() for n in (*_CASE_PDFS.values(), *_RULE_PDFS))


def _letters(s):
    return re.sub(r"[^a-z]", "", s.translate(_FOLD).lower())


def _tokens(s):
    return {t for t in re.findall(r"[a-z]{3,}", s.translate(_FOLD).lower()) if t not in _STOP}


class _Corpus:
    """The texts of some PDFs: one letters-only string, and their sentences as
    token sets with an index from token to sentence."""

    def __init__(self, texts):
        joined = re.sub(r"-\s*\n\s*", "", "\n".join(texts))
        self.blob = _letters(joined)
        self.sentences = [t for t in (_tokens(x) for x in re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", joined)))
                          if len(t) >= 3]
        self.index = {}
        for i, sent in enumerate(self.sentences):
            for tok in sent:
                self.index.setdefault(tok, []).append(i)

    def containment(self, toks):
        """The largest share of `toks` found together in one sentence."""
        counts = {}
        for tok in toks:
            for i in self.index.get(tok, ()):
                counts[i] = counts.get(i, 0) + 1
        return max(counts.values(), default=0) / len(toks)


@pytest.mark.skipif(not _HAVE_COURSE, reason="needs the course PDFs (freehomes/, not in the repository) "
                                             "and pdftotext")
def test_no_model_text_quotes_a_case_study(tmp_path):
    def text(n):
        out = tmp_path / f"c{n}.txt"
        subprocess.run(["pdftotext", str(COURSE / f"course-pdf-{n}.pdf"), str(out)], check=True)
        return out.read_text(errors="replace")

    cases = {k: _Corpus([text(n)]) for k, n in _CASE_PDFS.items()}
    rules = _Corpus([text(n) for n in _RULE_PDFS])
    values = [(f"{p.relative_to(ROOT)}:{line}", v) for p in MODEL_TEXT_FILES for line, v in _string_values(p)]
    spec = json.loads((SRC / "router" / "data" / "homm_method_spec.json").read_text())
    values += [(f"homm_method_spec.json{where}", v) for where, v in _json_strings(spec)]

    hits = []
    for where, value in values:
        for seg in re.split(r"[\"“”„'‘’()\[\]\n|;:…]|--|\.\.\.", value):
            words = re.findall(r"[A-Za-zÄÖÜäöüß]+", seg)
            if len(words) < 3 or not _GERMAN & {w.translate(_FOLD).lower() for w in words}:
                continue
            key, toks = _letters(seg), _tokens(seg)
            for case, corpus in cases.items():
                verbatim = len(key) >= 20 and key in corpus.blob and key not in rules.blob
                reordered = (len(toks) >= 3 and corpus.containment(toks) >= 0.8
                             and rules.containment(toks) < 0.8 and key not in rules.blob)
                if verbatim or reordered:
                    hits.append(f"{where}: {case}: '{seg.strip()[:100]}'")
                    break
    assert not hits, "case-study text in model-visible strings:\n" + "\n".join(hits)


def test_no_source_is_named_that_no_code_opens():
    """SOURCING_PLAN.md 1.1 (2026-10-12). The prompt offered the model "S7:
    USPTO Registered Patents Portfolio" to cite, and premise citations were
    labelled with 13F filings, a FINRA short-interest registry, the USPTO,
    "proprietary channel checks", a consensus forecast and an estimate-revision
    registry -- none of which any code here queries. A label names what the
    step reads; a dataset tag names a dataset the engine fetches."""
    root = Path(__file__).resolve().parent.parent
    never_opened = re.compile(r"USPTO|patents? portfolio|\b13F\b|FINRA|channel checks? registry|"
                              r"consensus (eps )?growth forecast|revision momentum registry", re.I)
    labels = []
    for path in sorted((root / "src" / "workflows").rglob("step_*.py")):
        labels += [(path.name, m) for m in re.findall(r'citation_for_premise\("([^"]+)"', path.read_text())]
    tags = [("prompts.py", line.strip()) for line in (root / "src" / "router" / "prompts.py").read_text().splitlines()
            if re.match(r"\s*- S\d+:", line)]
    assert labels and tags
    bad = [f"{where}: {text}" for where, text in labels + tags if never_opened.search(text)]
    assert not bad, "sources named that no code opens:\n" + "\n".join(bad)


def test_the_dossier_names_the_document_its_sections_came_from():
    """SOURCING_PLAN.md 1.3: form, period, filing date and age on the analysis
    date reach every step; the URL does too, except in an anonymised run,
    because a filing's URL names the company."""
    from src.dal.dossier import CompanyContextDossier
    from src.dal.sec_text_fetcher import SECFilingSections

    market, fin, macro = _bare_models()
    sec = SECFilingSections(ticker="XYZ", form_type="10-K", period_end="2020-12-31", filed_date="2021-01-28",
                            source_url="https://www.sec.gov/Archives/edgar/data/1/000/xyz-20201231.htm",
                            filing_provenance="SEC_EDGAR_FILING_TEXT")

    def text(anonymize):
        return CompanyContextDossier(ticker="XYZ", company_name="XYZ Corp", sector=None, industry=None,
                                     analysis_date="2021-02-11", market=market, macro=macro, financials=fin,
                                     sec_filing_sections=sec, anonymize=anonymize).format_dossier_text()

    line = "Document: 10-K, for the period ending 2020-12-31, filed 2021-01-28 (14 days before the analysis date)"
    assert line + " -- https://www.sec.gov/" in text(False)
    assert line in text(True) and "xyz-20201231.htm" not in text(True)
    assert "SEC FORM 10-K / 20-F" not in text(False), "the header no longer calls every filing a 10-K"


def test_a_document_dated_after_the_analysis_is_refused_and_a_missing_one_says_so():
    from src.dal.sec_text_fetcher import SECFilingSections

    with pytest.raises(ValueError, match="look-ahead"):
        SECFilingSections(ticker="XYZ", form_type="10-K", filed_date="2021-03-01").document_line("2021-02-11")
    assert "Document: UNAVAILABLE" in SECFilingSections(ticker="XYZ").document_line("2021-02-11")
    assert SECFilingSections(ticker="XYZ", form_type="10-K", filed_date="2021-01-28").document_line(None) == \
        "Document: 10-K, period UNAVAILABLE, filed 2021-01-28"


@pytest.mark.live
def test_sec_sections_carry_their_filing():
    from src.dal.sec_text_fetcher import SECTextFetcher

    f = SECTextFetcher()
    lmt = f.fetch_structured_filing_sections("LMT", as_of_date="2021-02-11")
    assert (lmt.form_type, lmt.filed_date, lmt.period_end) == ("10-K", "2021-01-28", "2020-12-31")
    assert lmt.source_url and lmt.source_url.endswith(".htm") and lmt.accession
    ccj = f.fetch_structured_filing_sections("CCJ", as_of_date="2019-12-01")
    assert ccj.form_type == "40-F" and ccj.filed_date == "2019-03-29"
    assert ccj.source_url and ccj.source_url.endswith("/"), "a 40-F's text is its exhibits: the URL is the folder"


def test_the_macro_focus_lines_follow_the_lens(monkeypatch):
    """2026-10-16: three focus lines asked a macro step about the company --
    Factor 2's "this company's demand", Factor 6's barriers to entry, switching
    costs and network effects (Porter's forces, Factor 13's subject), Factor 8's
    company input costs alone. Under the lens they ask about his subject
    (course-pdf-34 S4.1.2, S4.1.6, S4.1.8); HOMM_TOP_DOWN_LENS=0 keeps the old lines."""
    from src.router.homm_method import QUALITATIVE_FOCUS, TOP_DOWN_FOCUS, qualitative_focus_for
    monkeypatch.delenv("HOMM_TOP_DOWN_LENS", raising=False)
    assert set(TOP_DOWN_FOCUS) == {"Factor 2", "Factor 6", "Factor 8"}
    for step, line in TOP_DOWN_FOCUS.items():
        assert qualitative_focus_for(step) == line, step
        assert line in _step_prompts(step)[0], step
    assert "this company's demand" not in TOP_DOWN_FOCUS["Factor 2"]
    assert "the industry's demand" in TOP_DOWN_FOCUS["Factor 2"]
    for porter in ("barriers to entry", "switching costs", "network effects", "moat"):
        assert porter not in TOP_DOWN_FOCUS["Factor 6"], porter
    assert "industry, sector, country, politics, currency" in TOP_DOWN_FOCUS["Factor 6"]
    assert "virtuous or a vicious cycle" in TOP_DOWN_FOCUS["Factor 8"]
    monkeypatch.setenv("HOMM_TOP_DOWN_LENS", "0")
    for step in TOP_DOWN_FOCUS:
        assert qualitative_focus_for(step) == QUALITATIVE_FOCUS[step], step


def test_factor6_reads_company_margins_as_corroboration_not_a_moat_under_the_lens(monkeypatch):
    """The non-resource branch read the company's gross-margin percentile and
    R&D intensity as "a STRONGER competitive moat/barrier to entry" and cited
    course-pdf-34 S4.1, which names neither (2026-10-16)."""
    monkeypatch.setenv("HOMM_CURRENCY_MOMENTUM", "0")   # its figure reads FRED and Yahoo; not this test's subject
    from src.dal.models import MacroEconomicData, TickerMarketData
    from src.workflows.macro import evaluate_factor_6_industry_success
    from tests.measuring_router import MeasuringRouter, _StubDossier

    def told():
        router = MeasuringRouter()
        evaluate_factor_6_industry_success(TickerMarketData(ticker="XYZ", company_name="XYZ Corp",
                                                            sector="Industrials"),
                                           MacroEconomicData(), router=router, dossier=_StubDossier())
        return router.measured

    monkeypatch.delenv("HOMM_TOP_DOWN_LENS", raising=False)
    lensed = told()
    assert "STRONGER competitive moat" not in lensed and "the course names these real inputs" not in lensed
    assert "corroboration, not the industry's success factor" in lensed
    monkeypatch.setenv("HOMM_TOP_DOWN_LENS", "0")
    assert "STRONGER competitive moat/barrier to entry" in told()


def test_factor16_focus_states_his_section_not_a_case_ruling():
    """"Recurring backlog is explicitly NOT a catalyst under Homm's own ruling"
    left Factor 16's rubric on 2026-10-07 as a reading of one held-out case, and
    survived in its focus line until 2026-10-16. His section (course-pdf-34
    S4.2.6) asks for internal and external catalysts, their timing and effect."""
    from src.router.homm_method import qualitative_focus_for
    line = qualitative_focus_for("Factor 16") or ""
    assert "backlog" not in line.lower() and "ruling" not in line.lower()
    for word in ("internal", "external", "S4.2.6"):
        assert word in line, word
    assert line in _step_prompts("Factor 16")[0]
