# Follow-ups

Work that is owed but deliberately left for later. Remove an item when it is done. Last checked against the code on 2026-12-19.

## Hand-made tables still in the code

- `data_fetcher.SECTOR_PEER_TICKERS` (11 sectors): the last resort when no peers are found, the screener's peers, and Factor 18's search for a hedge outside the company's sector.
- `data_fetcher.SECTOR_ETF_MAP` and `EU_SECTOR_ETF_MAP` (11 sectors each): the fund an analysis falls back to when none can be chosen by its holdings.
- `data_fetcher.INDUSTRY_ETF_MAP` (12 industries, three of them the case studies' industries): still used by the screener and with `HOMM_ETF_BY_HOLDINGS=0`.
- `macro_regime.COMMODITY_SPOT_FRED_SERIES` / `data_fetcher._INDUSTRY_TO_COMMODITY`: six commodities. Nothing uses the price yet, because every rule that reads it compares it with an industry cash cost, and no source supplies one.
- `policy_momentum._DOMAIN_SPENDING_SERIES`: Defense only (spending under each president).

## Gaps found on the way

- **Segment figures skip Form 10-KT.** `sec_segments._ANNUAL_FORMS` does not count it as an annual report, so L3Harris's segments at 2021-02-11 come from its 10-K of August 2019 instead of its 10-KT of February 2020. The filing text does read it (`SECTextFetcher.ANNUAL_FORMS`, since 2026-10-15).
- **Banks can't be ranked by size.** `peer_discovery.standing()` reads zero revenue for most banks (44 of 68 national banks in one sample of October 2026, US Bancorp included), because the revenue tags it looks for don't include a bank's.
- **`peer_discovery.display_name` capitalises some names oddly:** "L3harris", "Pg&e", "Southern Copper Corp/".
- **One offline test fails now and then on a busy computer:** `tests/test_duckdb_shared.py::test_the_file_is_free_for_another_process_once_the_cache_is_idle` gives a second process 0.2 seconds to start. With three cores busy, commit `c8b928c` failed it 3 times in 8 runs; on a quiet computer it passes. Run it again alone before reading anything into it.
