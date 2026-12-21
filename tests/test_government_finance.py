"""Factor 9's fiscal questions, country by country (2026-11-01, course-pdf-34.pdf S4.1.9).

The step had the World Bank's central-government debt, empty for Germany, France and
Japan, and a deficit for the US alone. macro_regime.government_finance_fact reads the
IMF's general-government series as published and the World Bank's government-finance
series, each as a path of years, and the BIS's credit quarter by quarter with the other
states' debt beside it; the step reads them behind HOMM_GOVERNMENT_FINANCE.
"""
from src.dal import alfred, macro_regime as mr
from src.workflows.macro import evaluate_factor_9_government
from src.workflows.macro.step_09_government import GOVERNMENT_FINANCE_ENV
from tests.measured_fixtures import measured_macro, measured_market
from tests.measuring_router import MeasuringRouter, _StubDossier


def _imf(as_published=True):
    debt = {f"{y}-01-01": 80.0 - (y - 2011) for y in range(2011, 2020)}
    lending = {f"{y}-01-01": 0.5 for y in range(2011, 2020)}
    wrap = (lambda d: alfred.PublishedSeries(d, "2019-05-28")) if as_published else dict
    return {"GGGDTADEA188N": wrap(debt), "GGNLBADEA188N": wrap(lending)}


def _patch(monkeypatch, imf=None, wb=None):
    imf = imf if imf is not None else _imf()
    monkeypatch.setattr(mr, "fred_series_as_of", lambda sid, d: imf.get(sid, {}))
    monkeypatch.setattr(mr, "fetch_world_bank_full_series", lambda code, cc: (wb or {}).get(code, {}))


def test_the_imf_path_is_as_published_and_stops_before_the_current_year(monkeypatch):
    _patch(monkeypatch)
    fact, prov = mr.government_finance_fact("2019-05-28", "de")
    assert prov == mr.PROVENANCE_REAL
    assert "IMF, as published on the date: general government gross debt (% of GDP): " in fact
    assert "2013 78.0, 2014 77.0, 2015 76.0, 2016 75.0, 2017 74.0, 2018 73.0" in fact
    assert "2012" not in fact, "six years, no more"
    assert "2019 " not in fact, "the current year is not known"
    assert "[GGGDTADEA188N, GGNLBADEA188N]" in fact


def test_a_series_read_from_todays_file_says_so(monkeypatch):
    _patch(monkeypatch, imf=_imf(as_published=False))
    assert "IMF, today's files, period-end rule:" in mr.government_finance_fact("2019-05-28", "DE")[0]


def test_a_world_bank_year_counts_as_known_from_july_of_the_year_after_it(monkeypatch):
    wb = {"GC.XPN.TOTL.GD.ZS": {"2016": 27.4, "2017": 27.5, "2018": 27.4, "2019": 28.0, "2020": 33.0}}
    _patch(monkeypatch, imf={}, wb=wb)
    before = mr.government_finance_fact("2021-02-11", "DE")[0]
    assert "central government expense (% of GDP): 2017 27.5, 2018 27.4, 2019 28.0" in before
    assert "2020" not in before, "2020 is not known before July 2021"
    assert "2018 27.4, 2019 28.0, 2020 33.0" in mr.government_finance_fact("2021-07-01", "DE")[0]


def test_a_stale_world_bank_series_is_left_out(monkeypatch):
    _patch(monkeypatch, imf={}, wb={"GC.TAX.TOTL.GD.ZS": {"1990": 10.0}})
    assert mr.government_finance_fact("2019-05-28", "DE") == (None, mr.PROVENANCE_UNAVAILABLE)


def test_no_country_and_no_figures_read_unavailable(monkeypatch):
    _patch(monkeypatch, imf={}, wb={})
    assert mr.government_finance_fact("2019-05-28", None) == (None, mr.PROVENANCE_UNAVAILABLE)
    assert mr.government_finance_fact("2019-05-28", "XX") == (None, mr.PROVENANCE_UNAVAILABLE)


def _quarters(start_year, end_year, value=lambda i: 50.0 + i):
    days = [f"{y}-{m:02d}-01" for y in range(start_year, end_year + 1) for m in (1, 4, 7, 10)]
    return {d: value(i) for i, d in enumerate(days)}


def _patch_bis(monkeypatch, histories, imf=None, wb=None):
    _patch(monkeypatch, imf=imf if imf is not None else {}, wb=wb)
    monkeypatch.setattr(mr, "get_point_in_time_fred_history", lambda sid, d: histories.get(sid, {}))


def test_the_bis_credit_reads_quarter_by_quarter_for_the_country(monkeypatch):
    _patch_bis(monkeypatch, {"QDEGAM770A": _quarters(2015, 2018), "QDEPAM770A": _quarters(2015, 2018), "QDEHAM770A": _quarters(2015, 2018)})
    fact = mr.government_finance_fact("2019-05-28", "DE")[0]
    assert "BIS, quarterly, as published on the date: credit to the general government, at market value (% of GDP): 2016-10 57.0" in fact
    assert "2018-10 65.0" in fact and "2016-07" not in fact, "the newest quarter and eight quarters back"
    assert "credit to the private non-financial sector" in fact and "credit to households" in fact
    assert "[QDEGAM770A, QDEPAM770A, QDEHAM770A]" in fact


def test_the_other_states_stand_beside_the_country_but_it_is_not_its_own_comparison(monkeypatch):
    histories = {"QDEGAM770A": _quarters(2005, 2018), "QUSGAM770A": _quarters(2005, 2018), "QJPGAM770A": _quarters(2015, 2018)}
    imf = {"GGNLBAUSA188N": {"2017-01-01": -3.5, "2018-01-01": -5.4, "2019-01-01": -5.6}}
    _patch_bis(monkeypatch, histories, imf=imf)
    fact = mr.government_finance_fact("2019-05-28", "DE")[0]
    others = fact[fact.index("Other states"):]
    assert "the US 2018-10 105.0 (against 2008-10 65.0), net lending 2018 -5.4" in others, "the current year is not known"
    assert "Japan 2018-10 65.0 (against 2015-01 50.0)" in others, "a shorter series shows what it has"
    assert "Germany" not in others and "France" not in others


def test_a_series_from_todays_file_says_so_in_the_bis_lines(monkeypatch):
    _patch_bis(monkeypatch, {"QUSGAM770A": _quarters(2015, 2018), "QDEGAM770A": _quarters(2015, 2018)})
    monkeypatch.setattr(mr, "fred_series_basis", lambda d: {"QUSGAM770A": "today's FRED file, period-end rule", "QDEGAM770A": mr.ALFRED_BASIS})
    fact = mr.government_finance_fact("2019-05-28", "DE")[0]
    assert "BIS, quarterly, as published on the date:" in fact
    assert "Other states, as published on the date, except today's file for QUSGAM770A:" in fact


def test_the_world_banks_private_credit_gives_way_to_the_bis_line_only_when_that_is_read(monkeypatch):
    wb = {"FD.AST.PRVT.GD.ZS": {"2015": 76.6, "2016": 76.0, "2017": 75.6}, "GC.TAX.TOTL.GD.ZS": {"2015": 12.0, "2016": 11.8, "2017": 12.0}}
    _patch_bis(monkeypatch, {"QDEPAM770A": _quarters(2015, 2018)}, wb=wb)
    with_bis = mr.government_finance_fact("2019-05-28", "DE")[0]
    assert "bank credit to the private sector" not in with_bis and "central government tax revenue" in with_bis
    _patch_bis(monkeypatch, {}, wb=wb)
    assert "bank credit to the private sector (% of GDP): 2015 76.6" in mr.government_finance_fact("2019-05-28", "DE")[0]


def test_the_switched_facts_stay_out_of_the_dossiers_count_and_in_the_manifests(monkeypatch):
    monkeypatch.setattr(mr.alfred, "series_as_of", lambda sid, day: alfred.PublishedSeries({"1998-01-01": 60.0}, day))
    monkeypatch.setattr(mr, "fetch_world_bank_full_series", lambda code, cc: {})
    monkeypatch.setattr(mr, "market_drawdown_history_fact", lambda d: (None, mr.PROVENANCE_UNAVAILABLE))
    recorder = {}
    token = mr._snapshot_basis.set(recorder)
    try:
        (government, _), _, _ = mr._switched_step_facts("2000-05-28", "DE")
        assert mr._snapshot_basis.get() is recorder, "the dossier's recorder is back afterwards"
    finally:
        mr._snapshot_basis.reset(token)
    assert government and "GGGDTADEA188N" in government
    assert recorder == {}, "a series only a switched step reads leaves every other step's prompt as it was"
    assert "GGGDTADEA188N" in mr.fred_series_basis("2000-05-28"), "the run manifest still lists it"


def _run(macro, **market):
    router = MeasuringRouter()
    evaluate_factor_9_government(measured_market(ticker="XYZ", sector="Industrials", **market), macro,
                                 router=router, dossier=_StubDossier())
    return router.measured


def test_the_switch_is_on_by_default_and_zero_reads_as_before(monkeypatch):
    macro = measured_macro(government_finance_fact="IMF, as published on the date: ...",
                           government_finance_provenance="REAL")
    monkeypatch.delenv(GOVERNMENT_FINANCE_ENV, raising=False)
    text = _run(macro)
    assert "GOVERNMENT_FINANCES" in text and "Context, not one of his questions" in text
    monkeypatch.setenv(GOVERNMENT_FINANCE_ENV, "0")
    text = _run(macro)
    assert "GOVERNMENT_FINANCES" not in text
    assert "DEBT_TO_GDP_PCT" in text and "REGULATION_INTENSITY_CLASSIFICATION" in text


def test_with_the_switch_the_finances_lead_and_the_classification_is_context(monkeypatch):
    monkeypatch.setenv(GOVERNMENT_FINANCE_ENV, "1")
    text = _run(measured_macro(government_finance_fact="IMF, as published on the date: debt 59.8",
                               government_finance_provenance="REAL"), listing_country="DE")
    assert "GOVERNMENT_FINANCES[DE]: IMF, as published on the date: debt 59.8" in text
    assert "DEBT_TO_GDP_PCT" not in text
    assert "Context, not one of his questions: REGULATION_INTENSITY_CLASSIFICATION" in text
    assert text.index("GOVERNMENT_FINANCES") < text.index("Context, not one of his questions")
    assert "the EU's Maastricht limits, 60% of GDP for the debt and 3% for the deficit" in text


def test_with_the_switch_a_country_without_figures_states_the_gap_and_keeps_the_old_ratio(monkeypatch):
    monkeypatch.setenv(GOVERNMENT_FINANCE_ENV, "1")
    text = _run(measured_macro(), listing_country="DE")
    assert "GOVERNMENT_FINANCES[DE]: UNAVAILABLE -- no IMF, BIS or World Bank figures" in text
    assert "DEBT_TO_GDP_PCT[DE]" in text


def test_an_imf_series_that_came_back_empty_is_named(monkeypatch):
    """Sweden's IMF debt and deficit came back empty on 2026-11-14 and the line
    read as if the IMF had nothing to say; the series are named, beside the
    figures that were read."""
    _patch(monkeypatch, imf={}, wb={"GC.TAX.TOTL.GD.ZS": {"2016": 26.0, "2017": 26.5}})
    fact, prov = mr.government_finance_fact("2019-05-28", "SE")
    assert prov == mr.PROVENANCE_REAL
    assert fact.startswith("IMF, no year before the date's year read for SE: general government gross debt "
                           "[GGGDTASEA188N]")
    assert "(UNAVAILABLE)" in fact and "World Bank" in fact
