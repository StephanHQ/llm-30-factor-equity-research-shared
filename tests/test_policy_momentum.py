"""Tests for the `Politik` resolver -- src/dal/policy_momentum.py.

The live tests are deliberate: the two failures this module can actually have
are a silently-dropped query filter and look-ahead, and neither is reachable
against a mock of the API's happy path. The first one already happened -- see
test_a_dropped_agency_filter_is_refused.
"""
import datetime

import pytest

from src.dal import policy_momentum as pm


def test_last_closed_fiscal_year_never_reads_an_open_year():
    """The federal year ends 30 September, so a February run must not see it.

    LMT is scored at 2021-02-11. FY2021 was four months old and its final
    obligations did not exist; reading them would be look-ahead of the plainest
    kind.
    """
    assert pm._last_closed_fiscal_year(datetime.date(2021, 2, 11)) == 2020
    assert pm._last_closed_fiscal_year(datetime.date(2021, 9, 30)) == 2020
    assert pm._last_closed_fiscal_year(datetime.date(2021, 10, 1)) == 2021
    assert pm._last_closed_fiscal_year(datetime.date(2019, 12, 1)) == 2019


def test_a_non_us_issuer_gets_a_named_gap_not_a_us_number():
    """Both sources are US-federal. A German issuer must not silently inherit
    US rulemaking as if it were its own policy environment."""
    out = pm.resolve_policy_momentum(None, listing_country="DE", as_of_date="2019-05-28")
    assert out["provenance"] == pm.PROV_NON_US
    assert out["regulators"] == [] and out["budget"] is None
    assert "non-US issuer" in pm.format_policy_fact(out)


def test_each_gap_has_its_own_sentinel():
    """"No annual report on file", "a filing that names no regulator" and "the
    API did not answer" mean different things about the company, so they get
    different sentinels; a US listing without SEC filings is the first."""
    out = pm.resolve_policy_momentum(None, listing_country="US", as_of_date="2021-02-11")
    assert out["provenance"] == pm.PROV_NO_FILING
    assert "no annual report" in pm.format_policy_fact(out)
    assert len({pm.PROV_NO_FILING, pm.PROV_NO_REGULATOR, pm.PROV_FETCH_FAILED}) == 3
    quiet = dict(out, provenance=pm.PROV_NO_REGULATOR, filing="10-K filed 2021-03-10",
                 part="Items 1 to 2 (business, risk factors and properties)")
    assert "names no federal regulator" in pm.format_policy_fact(quiet)


def test_each_regulator_is_reported_on_its_own_with_the_filing_it_came_from():
    """A utility's three regulators publish at very different rates; one summed
    count would be the EPA's."""
    out = {
        "provenance": pm.PROV_FEDREG_ONLY, "filing": "10-K filed 2020-02-20",
        "part": "Items 1 to 2 (business, risk factors and properties)", "window": "2020-02-12..2021-02-11",
        "regulators": [
            {"slug": "federal-energy-regulatory-commission", "name": "Federal Energy Regulatory Commission",
             "mentions": 31, "rule_count": 120, "rule_count_prior": 100, "rule_change_pct": 20.0},
            {"slug": "environmental-protection-agency", "name": "Environmental Protection Agency",
             "mentions": 12, "rule_count": 2400, "rule_count_prior": 2500, "rule_change_pct": -4.0}],
        "recent_rules": [{"title": "Electric Transmission Incentives", "published": "2021-02-01"}],
        "government": {"status": "NOT_A_MAJOR_CUSTOMER", "share_pct": None, "basis": "", "payer": None},
    }
    fact = pm.format_policy_fact(out)
    assert "its 10-K filed 2020-02-20 names most, read in Items 1 to 2" in fact
    assert "Federal Energy Regulatory Commission (named 31 times) published 120 binding rules" in fact
    assert "+20.0% rulemaking momentum" in fact and "-4.0% rulemaking momentum" in fact
    assert "FEDERAL CUSTOMER" not in fact


def test_the_federal_government_is_named_as_a_customer_only_where_it_is_a_major_one():
    major = {"status": "MAJOR_CUSTOMER", "share_pct": 74.0, "basis": "10-K filed 2021-01-28",
             "payer": {"name": "Department of Defense", "toptier_code": "097", "fiscal_year": 2020}}
    line = pm.format_government_fact(major)
    assert line.startswith("FEDERAL CUSTOMER: the U.S. Government accounted for 74% of its revenue")
    assert "FY2020" in line and "Department of Defense" in line
    for banned in ("obligations", "obligated", "YoY"):
        assert banned not in line
    assert pm.format_government_fact(dict(major, status="NOT_A_MAJOR_CUSTOMER")) == ""
    assert pm.format_government_fact(None) == ""


def test_a_dropped_agency_filter_is_refused():
    """The bug this guard exists for, 2026-09-15.

    `conditions[agencies][0]=` is accepted by the Federal Register and then
    ignored; the request returns 200 with a plausible count for the WHOLE
    register. Every agency came back with ~3,300 rules and the Department of
    Agriculture's most recent "rule" was an FAA airworthiness directive. The
    response's own description is the only cheap tell.
    """
    unfiltered = {"description": "Documents published from 02/12/2020 to 02/11/2021",
                  "count": 3374}
    assert not pm._agency_filter_held(unfiltered, ["defense-department"])

    filtered = {"description": ("Documents published from 02/12/2020 to 02/11/2021, "
                               "from Defense Department, and of type Rule"),
                "count": 141}
    assert pm._agency_filter_held(filtered, ["defense-department"])

    # An ampersand in the agency's display name must not read as a dropped filter.
    cms = {"description": ("Documents published from 07/22/2021 to 10/20/2021, from "
                           "Centers for Medicare & Medicaid Services, and of type Rule")}
    assert pm._agency_filter_held(cms, ["centers-for-medicare-medicaid-services"])

    assert not pm._agency_filter_held({}, ["defense-department"])


@pytest.mark.live
def test_live_defense_policy_momentum_is_real_and_point_in_time():
    """LMT's own date. Hits both APIs; cached on disk after the first run. The
    regulator is the one its 10-K of 2021-01-28 names, the paying agency the
    one its federal contracts come from -- no table says either."""
    out = pm.resolve_policy_momentum("LMT", listing_country="US", as_of_date="2021-02-11")
    if out["provenance"] == pm.PROV_FETCH_FAILED:
        pytest.skip("Federal Register unreachable from this machine")

    assert out["provenance"] == pm.PROV_FULL
    assert out["filing"] == "10-K filed 2021-01-28"
    assert out["regulators"][0]["slug"] == "defense-department"

    # Real and agency-specific, not the whole register. The unfiltered count for
    # this window was 3,374; the DoD's own is an order of magnitude smaller.
    assert 0 < out["regulators"][0]["rule_count"] < 1000, out["regulators"]

    # No document published after the analysis date may appear.
    for rule in out["recent_rules"]:
        assert rule["published"] <= "2021-02-11", rule

    # The budget side must read the paying agency's last CLOSED year, not the
    # one in progress.
    assert out["government"]["payer"]["toptier_code"] == "097"
    assert out["budget"]["fiscal_year"] == 2020
    assert out["budget"]["obligated_usd"] > 0
    assert "RESTATEMENT" in out["budget_provenance"]


@pytest.mark.live
def test_live_health_policy_reaches_the_rule_homm_argues_about():
    """ATEC's own date. His Factor 6 turns on whether procedure billing survives
    a policy change; the CMS payment rule is the instrument that sets it, and
    the resolver should be putting that document in front of the model rather
    than leaving the category to inference."""
    out = pm.resolve_policy_momentum("ATEC", listing_country="US", as_of_date="2021-10-20")
    if out["provenance"] == pm.PROV_FETCH_FAILED:
        pytest.skip("Federal Register unreachable from this machine")
    assert out["provenance"] in (pm.PROV_FULL, pm.PROV_FEDREG_ONLY)
    assert {"food-and-drug-administration", "centers-for-medicare-medicaid-services"} <= {
        r["slug"] for r in out["regulators"]}
    titles = " ".join(r["title"] for r in out["recent_rules"]).lower()
    assert "medicare" in titles or "medicaid" in titles, titles[:300]
    for rule in out["recent_rules"]:
        assert rule["published"] <= "2021-10-20", rule


@pytest.mark.live
def test_the_model_never_sees_the_backward_looking_outlay_series():
    """Resolved and kept on the record, deliberately not shown to the step.

    Measured 2026-09-15: with "DoD obligations FY2020 $1,130.1B vs FY2019
    $1,154.9B (-2.1%)" in the fact string, Lockheed's Factor 6 concluded "the
    obligations decline signals no fiscal tailwind" and dropped to 6 against
    Homm's 8 -- in an output that separately cited the record $741B FY2021
    appropriation. A closed year's obligations are what was already spent;
    the factor scores where the industry is going.
    """
    out = pm.resolve_policy_momentum("LMT", listing_country="US", as_of_date="2021-02-11")
    if out["provenance"] == pm.PROV_FETCH_FAILED:
        pytest.skip("Federal Register unreachable from this machine")
    assert out["budget"] and out["budget"]["obligated_usd"] > 0, (
        "the series should still be resolved for consumers that want it")
    fact = pm.format_policy_fact(out)
    for banned in ("obligations", "obligated", "YoY"):
        assert banned not in fact, f"the outlay series is reaching the model: {fact[:200]}"
