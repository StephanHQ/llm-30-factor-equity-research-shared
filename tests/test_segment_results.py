"""Business segment results from the annual report's own XBRL (2026-10-07).

The Lockheed runs of 2026-10-07 read management's 2021 outlook -- "Total
business segment operating margin in 2021 is expected to be approximately
11.0%" -- against the 13.2% consolidated operating margin, the one margin they
had, and found 220 basis points of compression. The segments had earned 10.9%
in 2020; the consolidated figure holds USD 1.49bn they do not. SEC's
company-facts API carries no dimensional fact, so no segment figure reached
the analysis (src/dal/sec_segments.py).
"""
import pytest

from src.dal import sec_segments

_INSTANCE = b"""<?xml version="1.0" encoding="utf-8"?>
<xbrli:xbrl xmlns:xbrli="http://www.xbrl.org/2003/instance" xmlns:xbrldi="http://xbrl.org/2006/xbrldi"
    xmlns:us-gaap="http://fasb.org/us-gaap/2020-01-31" xmlns:co="http://example.com/co/20201231"
    xmlns:ifrs-full="http://xbrl.ifrs.org/taxonomy/2018-03-16/ifrs-full"
    xmlns:iso4217="http://www.xbrl.org/2003/iso4217">
  <xbrli:unit id="usd"><xbrli:measure>iso4217:USD</xbrli:measure></xbrli:unit>
  <xbrli:unit id="cad"><xbrli:measure>iso4217:CAD</xbrli:measure></xbrli:unit>
  %s
  %s
</xbrli:xbrl>"""


def _context(cid, start, end, *dims):
    members = "".join(f'<xbrldi:explicitMember dimension="{a}">{m}</xbrldi:explicitMember>' for a, m in dims)
    segment = f"<xbrli:segment>{members}</xbrli:segment>" if dims else ""
    return (f'<xbrli:context id="{cid}"><xbrli:entity><xbrli:identifier scheme="http://www.sec.gov/CIK">1'
            f"</xbrli:identifier>{segment}</xbrli:entity><xbrli:period><xbrli:startDate>{start}</xbrli:startDate>"
            f"<xbrli:endDate>{end}</xbrli:endDate></xbrli:period></xbrli:context>")


_SEG = "us-gaap:StatementBusinessSegmentsAxis"
_CONS = ("srt:ConsolidationItemsAxis", "us-gaap:OperatingSegmentsMember")
_CONTEXTS = "".join([
    _context("FY20", "2020-01-01", "2020-12-31"),
    _context("FY19", "2019-01-01", "2019-12-31"),
    _context("FY20_all_seg", "2020-01-01", "2020-12-31", _CONS),
    _context("FY19_all_seg", "2019-01-01", "2019-12-31", _CONS),
    _context("FY20_air", "2020-01-01", "2020-12-31", (_SEG, "co:AirAndSeaSystemsMember")),
    _context("FY20_air_op", "2020-01-01", "2020-12-31", _CONS, (_SEG, "co:AirAndSeaSystemsMember")),
    _context("FY20_space", "2020-01-01", "2020-12-31", (_SEG, "co:SpaceMember")),
    _context("FY20_space_op", "2020-01-01", "2020-12-31", _CONS, (_SEG, "co:SpaceMember")),
    _context("FY20_air_us", "2020-01-01", "2020-12-31", (_SEG, "co:AirAndSeaSystemsMember"),
             ("srt:StatementGeographicalAxis", "country:US")),
    _context("FY20_elim", "2020-01-01", "2020-12-31",
             ("srt:ConsolidationItemsAxis", "us-gaap:IntersegmentEliminationMember")),
    _context("Q4_20", "2020-10-01", "2020-12-31"),
])
_FACTS = "".join(f'<us-gaap:{c} contextRef="{ctx}" unitRef="usd" decimals="-6">{v}</us-gaap:{c}>' for c, ctx, v in [
    ("Revenues", "FY20", "1000000000"),
    ("Revenues", "FY19", "900000000"),
    ("OperatingIncomeLoss", "FY20", "150000000"),
    ("OperatingIncomeLoss", "FY20_all_seg", "110000000"),
    ("OperatingIncomeLoss", "FY19_all_seg", "100000000"),
    ("Revenues", "FY20_air", "600000000"),
    ("OperatingIncomeLoss", "FY20_air_op", "70000000"),
    ("Revenues", "FY20_space", "400000000"),
    ("OperatingIncomeLoss", "FY20_space_op", "40000000"),
    ("Revenues", "FY20_air_us", "500000000"),        # a segment's US sales: not the segment's figure
    ("OperatingIncomeLoss", "FY20_elim", "-5000000"),  # an elimination: not a segment
    ("OperatingIncomeLoss", "Q4_20", "40000000"),      # a quarter: not the year
])


def test_the_filed_segments_their_total_and_the_consolidated_figure_are_read_as_tagged():
    r = sec_segments.parse_segment_results(_INSTANCE % (_CONTEXTS.encode(), _FACTS.encode()), "2020-12-31")
    assert r is not None and r["currency"] == "USD"
    fy20 = r["years"]["2020-12-31"]
    assert fy20["segments"] == [
        {"name": "Air and Sea Systems", "revenue": 600e6, "profit": 70e6, "measure": "operating profit"},
        {"name": "Space", "revenue": 400e6, "profit": 40e6, "measure": "operating profit"}]
    assert fy20["segment_operating_profit"] == 110e6, "the total as tagged, not summed"
    assert fy20["revenue"] == 1000e6 and fy20["operating_income"] == 150e6
    assert r["years"]["2019-12-31"]["segment_operating_profit"] == 100e6

    text = sec_segments.segment_results_text({**r, "form": "10-K", "filed": "2021-01-28",
                                              "fiscal_year_end": "2020-12-31"})
    assert "Air and Sea Systems revenue USD 600M, operating profit USD 70.0M (11.7%)" in text
    assert "Total business segment operating profit USD 110M, 11.0% of revenue of USD 1,000M" in text
    assert "(fiscal year to 2019-12-31: USD 100M, 11.1%)" in text
    assert "Consolidated operating income USD 150M (15.0%): USD 40.0M more than the segments' total" in text


def test_an_ifrs_filers_segments_one_spelling_and_their_total_aside():
    """Cameco's 40-F tags one segment's revenue under FuelServiceMember and its
    contract revenue under FuelServicesMember, the reportable segments' total
    on the segments axis itself, and its segments' gross profit only."""
    seg = "ifrs-full:SegmentsAxis"
    contexts = "".join([
        _context("FY18", "2018-01-01", "2018-12-31"),
        _context("U", "2018-01-01", "2018-12-31", (seg, "co:UraniumMember")),
        _context("FS", "2018-01-01", "2018-12-31", (seg, "co:FuelServiceMember")),
        _context("FSS", "2018-01-01", "2018-12-31", (seg, "co:FuelServicesMember")),
        _context("ALL", "2018-01-01", "2018-12-31", (seg, "ifrs-full:ReportableSegmentsMember")),
    ])
    facts = "".join(f'<ifrs-full:{c} contextRef="{ctx}" unitRef="cad">{v}</ifrs-full:{c}>' for c, ctx, v in [
        ("Revenue", "FY18", "2092000000"),
        ("ProfitLossFromOperatingActivities", "FY18", "70200000"),
        ("Revenue", "U", "1684000000"), ("GrossProfit", "U", "268000000"),
        ("Revenue", "FS", "314000000"), ("GrossProfit", "FS", "58800000"),
        ("RevenueFromContractsWithCustomers", "FSS", "314000000"),
        ("RevenueFromContractsWithCustomers", "ALL", "2092000000"),
    ])
    r = sec_segments.parse_segment_results(_INSTANCE % (contexts.encode(), facts.encode()), "2018-12-31")
    assert r is not None and r["currency"] == "CAD"
    fy = r["years"]["2018-12-31"]
    assert [s["name"] for s in fy["segments"]] == ["Fuel Service", "Uranium"], \
        "one segment under two spellings, and the total is not a segment"
    assert fy["segments"][0] == {"name": "Fuel Service", "revenue": 314e6, "profit": 58.8e6, "measure": "gross profit"}
    assert fy["segment_operating_profit"] is None
    text = sec_segments.segment_results_text({**r, "form": "40-F", "filed": "2019-03-29",
                                              "fiscal_year_end": "2018-12-31"})
    assert "Uranium revenue CAD 1,684M, gross profit CAD 268M (15.9%)" in text
    assert "The filing tags no total of the segments' operating profit." in text
    assert text.endswith("Consolidated operating income CAD 70.2M (3.4%).")


def test_no_segment_figure_is_no_segment_results():
    only_consolidated = _INSTANCE % (_context("FY20", "2020-01-01", "2020-12-31").encode(),
                                     b'<us-gaap:Revenues contextRef="FY20" unitRef="usd">1</us-gaap:Revenues>')
    assert sec_segments.parse_segment_results(only_consolidated, "2020-12-31") is None


def test_a_member_name_reads_as_words():
    assert sec_segments.segment_name("lmt:RotaryAndMissionSystemsMember") == "Rotary and Mission Systems"
    assert sec_segments.segment_name("co:USGovernmentServicesMember") == "US Government Services"


@pytest.mark.live
def test_lockheeds_2020_segments_are_beside_its_consolidated_margin():
    from src.dal.data_fetcher import DataFetcher
    fin = DataFetcher(use_cache=True).fetch_financial_statements("LMT:XNYS", as_of_date="2021-02-11")
    assert fin.segment_operating_profit == pytest.approx(7152e6)
    assert fin.segment_operating_profit_provenance == sec_segments.PROV_FILED
    basis = fin.segment_results_basis
    assert basis.startswith("fiscal year to 2020-12-31, from the 10-K filed 2021-01-28: Aeronautics")
    assert "Total business segment operating profit USD 7,152M, 10.9% of revenue of USD 65,398M" in basis
    assert "Consolidated operating income USD 8,644M (13.2%): USD 1,492M more" in basis
