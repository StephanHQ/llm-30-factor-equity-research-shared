"""Which commodity producers get a spot price (Rule 5, 2026-10-18): every Yahoo
industry whose output is one commodity with a FRED benchmark -- not only the
industry of one held-out case."""

import pytest

from src.dal import data_fetcher
from src.dal.macro_regime import COMMODITY_SPOT_FRED_SERIES, fetch_point_in_time_commodity_spot


def test_every_mapped_industry_names_a_commodity_with_a_series():
    for industry, commodity in data_fetcher._INDUSTRY_TO_COMMODITY.items():
        assert commodity in COMMODITY_SPOT_FRED_SERIES, (industry, commodity)
    assert len(data_fetcher._INDUSTRY_TO_COMMODITY) > 1, "one industry alone is the coverage bias this replaced"


def test_an_industry_with_no_single_commodity_reads_none():
    for industry in ("Other Industrial Metals & Mining", "Steel", "Gold", "Aerospace & Defense"):
        assert data_fetcher._INDUSTRY_TO_COMMODITY.get(industry) is None, industry


@pytest.mark.live
@pytest.mark.parametrize("commodity", sorted(COMMODITY_SPOT_FRED_SERIES))
def test_each_benchmark_resolves_as_published_on_a_case_date(commodity):
    spot, provenance = fetch_point_in_time_commodity_spot(commodity, "2021-02-11")
    assert provenance == "FRED_REAL" and spot is not None and spot > 0, commodity
