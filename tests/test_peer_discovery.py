"""Peers found at the analysis date (2026-10-08, src/dal/peer_discovery.py).

The peer lists were typed by hand. Now a company's own filing is read for the
competitors it names -- by code, against SEC's register of filers under their
names at the time -- and its industry fills the group up: first the members
whose own filings name the company, then the rest by revenue, those in its
SEC industry groups first. No industry has a list of its own any more.
"""
import pytest

from src.dal import peer_discovery as pd
from src.held_out import HELD_OUT_SYMBOLS


def test_a_name_is_compared_without_its_legal_form_punctuation_or_state_tag():
    assert pd.normalize_name("NORTHROP GRUMMAN CORP /DE/") == pd.normalize_name("Northrop Grumman Corporation")
    assert pd.normalize_name("COCA COLA CO") == pd.normalize_name("Coca-Cola") == "coca cola"
    assert pd.normalize_name("JOHNSON & JOHNSON") == pd.normalize_name("Johnson Johnson"), \
        "filing text stripped of HTML has lost its ampersands"
    assert pd.normalize_name("The Trade Desk, Inc.") == "trade desk"
    assert pd.display_name("HUNTINGTON INGALLS INDUSTRIES, INC.") == "Huntington Ingalls Industries"
    assert pd.display_name("RTX Corp") == "RTX"


def _index(**names):
    index = pd.NameIndex()
    for name, cik in names.items():
        index.add(cik, name.replace("_", " "))
    return index


def test_only_registered_filers_named_on_competition_are_read():
    index = _index(BOEING_CO=1, GENERAL_DYNAMICS_CORP=2, RAYTHEON_TECHNOLOGIES_CORP=3, APPLE_INC=4,
                   JOINT_CORP=5, RENEWABLE_ENERGY_GROUP_INC=6, NORTHROP_GRUMMAN_CORP=7, JOHNSON_and_JOHNSON=8)
    index.add(8, "JOHNSON & JOHNSON")
    text = ("We sell to Apple. Boeing Company, General Dynamics and Raytheon Technologies are some of our "
            "primary competitors. We compete through joint ventures; Joint teams compete for awards. "
            "RENEWABLE ENERGY competes on price. Northrop Grumman competes with us. "
            "Our competitors include Johnson Johnson.")
    named = pd.named_companies(text, index, own_cik=7)
    assert [cik for cik, _ in named] == [1, 2, 3, 8]
    assert dict(named)[3] == "Raytheon Technologies", "the name as the filing wrote it"
    # Apple: not in a sentence on competition. Joint: the filing writes "joint" in lower
    # case. RENEWABLE ENERGY: a heading in capitals. Northrop: the company itself.


def test_a_name_two_filers_used_is_not_read():
    index = _index(ACME_CORP=1)
    index.add(2, "ACME CO")
    assert pd.named_companies("Acme competes with us.", index) == []


def _sources(monkeypatch, *, named, register, standing, sectors, members=(), filing="10-K",
             names_it=(), sic=None):
    """The sources peer discovery reads, as given: `names_it` are the CIKs whose
    own filing names the company (CIK 99), `sic` the SEC codes as filed."""
    from src.dal import sec_text_fetcher
    monkeypatch.setattr(pd, "_MEMO", {})
    monkeypatch.setattr(pd, "_register", lambda: register)
    monkeypatch.setattr(pd, "_names_index", lambda filed: pd.NameIndex())
    monkeypatch.setattr(pd, "named_companies", lambda text, index, own_cik=None: named)
    monkeypatch.setattr(pd, "standing", lambda symbol, day: standing.get(symbol))
    monkeypatch.setattr(pd, "us_mic", lambda symbol: "XNYS")
    monkeypatch.setattr(pd, "_sector_of", lambda symbol: sectors.get(symbol))
    monkeypatch.setattr(pd, "_industry_members", lambda industry: list(members))
    monkeypatch.setattr(pd, "get_cik_for_ticker", lambda symbol: "0000000099")
    monkeypatch.setattr(pd, "names_the_company", lambda symbol, cik, own_cik, day: cik in names_it)
    monkeypatch.setattr(pd, "sic_at", lambda cik, day: (sic or {}).get(cik))
    monkeypatch.setattr(sec_text_fetcher.SECTextFetcher, "latest_filing",
                        lambda self, ticker, as_of_date=None: {"form": filing, "filed": "2021-01-28",
                                                               "accession": "a", "text": ""})


def test_the_named_competitors_come_first_then_the_industry_by_revenue(monkeypatch):
    held_out = sorted(HELD_OUT_SYMBOLS)[0]
    register = {1: ("AAA", "AAA INC"), 2: ("BBB", "BBB CORP"), 3: ("CCC", "CCC CO"), 4: ("DDD", "DDD INC"),
                5: (held_out, "CASE CO"), 6: ("EEE", "EEE INC"), 7: ("FFF", "FFF INC"), 8: ("GGG", "GGG INC"),
                9: ("HHH", "HHH INC"), 10: ("III", "III INC")}
    standing = {"AAA": 5e9, "BBB": None, "CCC": 1e9, "DDD": 2e9, held_out: 9e9,
                "EEE": 3e9, "FFF": 8e9, "GGG": 0.0, "HHH": 4e9, "III": 6e9}
    _sources(monkeypatch, named=[(1, "Aaa"), (2, "Bbb"), (3, "Ccc"), (5, "Case"), (11, "Gone Inc")],
             register=register, standing=standing, sectors={"AAA": "Tech", "CCC": "Tech", "BBB": "Tech"},
             members=["DDD", "EEE", "FFF", "GGG", "HHH", "III", held_out, "AAA"])
    group = pd.discover("ZZZ:XNYS", "Gadgets", "Tech", "2021-02-11")
    assert group is not None
    # A held-out case is a peer like any other company (Rule 5, 2026-10-18):
    # named, it comes in third, and the industry fills the group to seven.
    assert [(p.listing, p.source) for p in group.peers] == [
        ("AAA:XNYS", "named"), ("CCC:XNYS", "named"), (f"{held_out}:XNYS", "named"),
        ("FFF:XNYS", "industry"), ("III:XNYS", "industry"), ("HHH:XNYS", "industry"),
        ("EEE:XNYS", "industry")]
    assert group.not_compared == ["Bbb (filed no statements on 10-K, 10-Q or 40-F by the date)",
                                  "Gone Inc (not in the register of listed companies this engine reads prices from)"]
    assert group.describe().startswith(f"named as competitors in its 10-K filed 2021-01-28: Aaa (AAA), Ccc (CCC), "
                                       f"Case ({held_out}); then the largest companies Yahoo files under its industry, "
                                       "Gadgets")


def test_a_named_competitor_in_another_sector_is_not_a_peer(monkeypatch):
    register = {1: ("AAA", "AAA INC"), 2: ("BBB", "BBB INC"), 3: ("CCC", "CCC INC"), 4: ("DDD", "DDD INC")}
    _sources(monkeypatch, named=[(1, "Aaa"), (2, "Bbb"), (3, "Ccc"), (4, "Ddd")], register=register,
             standing={"AAA": 1.0, "BBB": 1.0, "CCC": 1.0, "DDD": 1.0},
             sectors={"AAA": "Tech", "BBB": "Consumer Cyclical", "CCC": "Tech", "DDD": "Tech"})
    group = pd.discover("ZZZ:XNYS", None, "Tech", "2021-02-11")
    assert group is not None and group.listings() == ["AAA:XNYS", "CCC:XNYS", "DDD:XNYS"]
    assert group.not_compared == ["Bbb (in another sector)"]


def test_members_that_name_the_company_come_first_then_those_in_its_sec_groups(monkeypatch):
    """Yahoo's membership is today's: it put GE (SEC group 36) and Howmet (33)
    into Lockheed's 2021 group, and its peer P/E at 25.4x where the defense
    primes' was 15.75x. Lockheed (37) names no competitor; Boeing (37) and
    Northrop (38) name it. A blank-check company (6770) is never a peer."""
    register = {1: ("GEX", "GEX CO"), 2: ("BOE", "BOE CO"), 3: ("NOR", "NOR CORP"), 4: ("RTN", "RTN CORP"),
                5: ("HWX", "HWX INC"), 6: ("SPAC", "SPAC CORP"), 7: ("GDX", "GDX CORP")}
    standing = {"GEX": 9e10, "BOE": 6e10, "NOR": 3.6e10, "RTN": 5.6e10, "HWX": 5e9, "SPAC": 0.0, "GDX": 3.8e10}
    sic = {99: "3760", 1: "3600", 2: "3721", 3: "3812", 4: "3724", 5: "3350", 6: "6770", 7: "3730"}
    _sources(monkeypatch, named=[], register=register, standing=standing, sectors={},
             members=["GEX", "BOE", "RTN", "NOR", "GDX", "HWX", "SPAC"], names_it={2, 3}, sic=sic)
    group = pd.discover("ZZZ:XNYS", "Gadgets", "Tech", "2021-02-11")
    assert group is not None
    assert [(p.listing, p.source) for p in group.peers] == [
        ("BOE:XNYS", "names_it"), ("NOR:XNYS", "names_it"),
        ("RTN:XNYS", "industry"), ("GDX:XNYS", "industry"),
        ("GEX:XNYS", "industry_other"), ("HWX:XNYS", "industry_other")]
    assert group.sic_groups == ["37", "38"]
    assert group.left_out == ["Spac (SPAC, a blank-check company at the date)"]
    described = group.describe()
    assert "whose own latest filings name it as a competitor: BOE (BOE), NOR (NOR)" in described
    assert "those in SEC industry group 37 or 38 first" in described
    assert "GEX (GEX, SEC code 3600)" in described


def test_too_few_found_falls_back_to_the_sectors_list(monkeypatch):
    _sources(monkeypatch, named=[(1, "Aaa")], register={1: ("AAA", "AAA INC")}, standing={"AAA": 1.0},
             sectors={})
    assert pd.discover("ZZZ:XNYS", None, "Tech", "2021-02-11") is None
    from src.dal import industry_momentum
    peers, scope, _ = industry_momentum.peer_group("Railroads", "Industrials", "ZZZ",
                                                   as_of_date="2021-02-11", listing="ZZZ:XNYS")
    assert scope == "SECTOR" and "UNP:XNYS" in peers


# ---------------------------------------------------------------------------
# Live: the filings themselves
# ---------------------------------------------------------------------------
@pytest.mark.live
def test_northrop_names_its_competitors_under_their_names_of_the_day():
    group = pd.discover("NOC:XNYS", "Aerospace & Defense", "Industrials", "2021-02-11")
    assert group is not None and group.filing == "10-K filed 2021-01-28"
    named = {p.listing: p.name for p in group.peers if p.source == "named"}
    assert {"BA:XNYS", "GD:XNYS", "LHX:XNYS", "RTX:XNYS"} <= set(named)
    assert named["RTX:XNYS"] == "Raytheon Technologies", "RTX Corp today"
    assert "LMT:XNYS" in named, "Northrop names Lockheed; a held-out case is a peer like any other (Rule 5)"


@pytest.mark.live
def test_alphatec_names_its_spine_competitors_and_those_gone_are_said_to_be_gone():
    group = pd.discover("ATEC:XNAS", "Medical Devices", "Healthcare", "2021-10-20")
    assert group is not None
    named = [p.listing for p in group.peers if p.source == "named"]
    assert named[:4] == ["MDT:XNYS", "JNJ:XNYS", "SYK:XNYS", "ZBH:XNYS"]
    assert any(n.startswith("NuVasive") for n in group.not_compared)


@pytest.mark.live
def test_lockheed_keeps_the_defense_primes_without_a_list():
    """Its 10-K names no competitor. Boeing's, Northrop's and L3Harris's name
    it, and GE and Howmet -- today's Yahoo members, in SEC groups 36 and 33 --
    rank after the defense primes in Lockheed's 37 and Northrop's 38."""
    from src.dal.data_fetcher import DataFetcher
    group = pd.discover("LMT:XNYS", "Aerospace & Defense", "Industrials", "2021-02-11")
    assert group is not None
    assert {"BA:XNYS", "NOC:XNYS", "LHX:XNYS"} <= {p.listing for p in group.peers if p.source == "names_it"}
    assert not {"GE:XNYS", "HWM:XNYS"} & set(group.listings())
    fetcher = DataFetcher(use_cache=True)
    market = fetcher.with_discovered_peers(fetcher.fetch_market_data("LMT:XNYS", as_of_date="2021-02-11"),
                                           "LMT:XNYS", "2021-02-11")
    assert market.peer_group_basis.startswith(
        "peers found at the date -- companies of its industry (Aerospace & Defense) whose own filings name it")
    assert market.peer_median_pe == pytest.approx(15.75)
