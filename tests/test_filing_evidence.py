"""Evidence read from filings for the questions Homm asks (2026-10-07).

On the 2026-10-06 Lockheed run three steps answered without the evidence their
question needed: Factor 8 asserted that cost-plus contracts passed every cost
through while the filing puts 40% of sales on cost-reimbursable terms, Factor
14 projected a trailing growth rate forward where his PEG takes the next three
years', and Factor 6 read the defence industry's momentum off the industrials
sector. These pin the readers that now supply that evidence.
"""
import pytest

from src.dal import fundamentals_history as fh
from src.dal import macro_regime
from src.dal.industry_momentum import industry_operating_momentum
from src.dal.sec_text_fetcher import SECTextFetcher, _outlook_excerpt, contract_type_disclosures

FILING = ("Our principal customer is the U.S. Government. We generally bill and collect cash more frequently "
          "under cost-reimbursable contracts, which represented approximately 40% of the sales we recorded in "
          "2020, as we are authorized to bill as the costs are incurred. Costs may not be fully recoverable, "
          "particularly fixed-price contracts. Net sales rose 9.3% in 2020.")
RELEASE = ("Aerojet Rocketdyne 2021 financial outlook provided BETHESDA, Md. Net earnings in the fourth quarter "
           "were $1.8 billion, or $6.38 per share, compared to $1.5 billion, or $5.29 per share. "
           + "Cash from operations was $1.8 billion. " * 40 +
           "2021 Financial Outlook The following table contains forward-looking statements. (in millions, "
           "except per share data) 2021 Current Outlook Net sales $67,100 - $68,500 Diluted earnings per "
           "share $26.00 - $26.30 Cash from operations $8,300")


def test_only_sentences_that_state_a_share_of_sales_by_contract_type_are_taken():
    assert contract_type_disclosures(FILING) == [
        "We generally bill and collect cash more frequently under cost-reimbursable contracts, which "
        "represented approximately 40% of the sales we recorded in 2020, as we are authorized to bill as the "
        "costs are incurred."]
    assert contract_type_disclosures("Costs may not be fully recoverable, particularly fixed-price contracts.") == []


def test_the_outlook_is_the_passage_with_guidance_figures_not_the_quarter_after_the_headline():
    excerpt = _outlook_excerpt(RELEASE)
    assert excerpt is not None and excerpt.startswith("Outlook The following table")
    assert "Diluted earnings per share $26.00 - $26.30" in excerpt
    assert _outlook_excerpt("2021 outlook provided. Net earnings were $6.38 per share.") is None


@pytest.mark.live
def test_a_frequent_filers_older_filings_are_found():
    """SEC lists a filer's latest 1,000 filings under "recent" and the older
    ones on pages of their own; Huntington Ingalls' "recent" begins in August
    2021, and its 10-K of 2021-02-11 was not found at that date."""
    fetcher = SECTextFetcher()
    columns = fetcher.filing_columns("HII", "2021-02-11")
    filed = [(f, d) for f, d in zip(columns["form"], columns["filingDate"]) if f == "10-K" and d <= "2021-02-11"]
    assert filed and filed[0] == ("10-K", "2021-02-11")
    assert "Huntington Ingalls" in (fetcher._fetch_live_sec_text("HII", "2021-02-11") or "")


@pytest.mark.live
def test_an_annual_report_older_than_the_recent_list_is_still_found():
    """Reaching back to the date is not enough: Microsoft's "recent" filings,
    insiders' Form 4s mostly, began in August 2020, after its 10-K of
    2020-07-30, so at 2021-02-11 it had no annual report (2026-10-08). The
    reader that wants an annual report pages back until it has one."""
    fetcher = SECTextFetcher()
    assert min(fetcher.filing_columns("MSFT", "2021-02-11")["filingDate"]) <= "2021-02-11"
    filing = fetcher.latest_filing("MSFT", "2021-02-11")
    assert filing is not None and (filing["form"], filing["filed"]) == ("10-K", "2020-07-30")


@pytest.mark.live
def test_lockheeds_filings_give_the_contract_mix_the_guidance_and_the_share_count():
    fetcher = SECTextFetcher()
    sections = fetcher.fetch_structured_filing_sections("LMT", as_of_date="2021-02-11")
    assert any("approximately 40% of the sales we recorded in 2020" in s for s in sections.contract_type_disclosures)
    release = fetcher.latest_earnings_release_outlook("LMT", "2021-02-11")
    assert release is not None and release["filed"] == "2021-01-26"
    assert "Diluted earnings per share $26.00 - $26.30" in release["excerpt"]
    earlier = fetcher.latest_earnings_release_outlook("LMT", "2021-01-25")
    assert earlier is None or earlier["filed"] < "2021-01-26", "a release filed after the date is never read"
    shares = fh.share_count_change("LMT", "2021-02-11")
    assert shares == {"now_date": "2020-12-31", "now": 279000000.0, "then_date": "2017-12-31",
                      "then": 284000000.0, "then_as_filed": 284000000.0, "split_factor": 1.0,
                      "change_pct": -1.8}


@pytest.mark.live
def test_world_military_expenditure_is_read_as_published_not_as_the_year_ended():
    """SIPRI publishes a year's figure late in April of the next: a February
    2021 analysis has 2019, an August one has 2020."""
    assert macro_regime.get_point_in_time_world_military_expenditure("2021-02-11")["year"] == 2019
    assert macro_regime.get_point_in_time_world_military_expenditure("2021-08-01")["year"] == 2020


@pytest.mark.live
def test_the_defence_demand_driver_carries_its_secular_trend():
    """Each year's FDEFX growth as it had been published on that year's date
    (ALFRED, 2026-10-14). These means were pinned on today's revised file
    (0.974 and 4.389): there the year to 2020 Q4 reads 5.90%, where BEA's
    advance estimate of 2021-01-28 -- what 2021-02-11 knew -- gave 3.42%."""
    trend = macro_regime.get_demand_driver_trend("defense", "2021-02-11", "US")
    assert macro_regime.fred_series_basis("2021-02-11")["FDEFX"] == macro_regime.ALFRED_BASIS
    assert trend["direction"] == "ACCELERATING"
    assert trend["secular"]["10y_mean"] == pytest.approx(1.094, abs=0.01)
    assert trend["secular"]["20y_mean"] == pytest.approx(4.359, abs=0.01)


@pytest.mark.live
def test_a_defence_company_is_read_against_its_industry_not_its_sector():
    im = industry_operating_momentum("Industrials", "2021-02-11", exclude_ticker="LMT:XNYS",
                                     industry="Aerospace & Defense", listing="LMT:XNYS")
    assert im["scope"] == "DISCOVERED"
    assert {"BA:XNYS", "NOC:XNYS"} <= set(im["peers"])
    assert not any(p.startswith(("CAT", "UNP", "GE:", "HWM")) for p in im["peers"])
