"""Which federal agencies regulate a company, read from its own annual report
(src/dal/federal_exposure.py, 2026-10-08).

They used to come from a hand-made table: five industries -- those of five of
the six held-out cases -- had regulators of their own, every other company its
sector's. A railroad was read against the Department of Defense; banks,
utilities, REITs and retailers had none.
"""
import pytest

from src.dal import federal_exposure as fe

REGISTER = [
    fe.Agency("defense-department", "Defense Department", "DOD"),
    fe.Agency("federal-energy-regulatory-commission", "Federal Energy Regulatory Commission", "FERC"),
    fe.Agency("centers-for-medicare-medicaid-services", "Centers for Medicare & Medicaid Services", "CMS"),
    fe.Agency("federal-communications-commission", "Federal Communications Commission", "FCC"),
    fe.Agency("securities-and-exchange-commission", "Securities and Exchange Commission", "SEC"),
    fe.Agency("internal-revenue-service", "Internal Revenue Service", "IRS"),
    fe.Agency("action", "ACTION", ""),
    fe.Agency("treasury-department", "Treasury Department", ""),
]


def test_a_department_is_found_in_the_order_a_filing_writes_it_with_its_own_short_form():
    text = ("Our principal customer is the U.S. Department of Defense (DoD). The DoD funds the program; "
            "DoD budgets drive demand. We file reports with the Securities and Exchange Commission (SEC) "
            "and the SEC reviews them.")
    named = dict((a.slug, n) for a, n in fe.agencies_named(text, REGISTER))
    assert named == {"defense-department": 4}


def test_a_glossary_ahead_of_the_sections_gives_the_short_form_used_in_them():
    """Duke Energy defines "FERC" in a glossary before Item 1 and writes only
    the short form after it."""
    whole = "GLOSSARY FERC Federal Energy Regulatory Commission. Item 1. Business"
    sections = "Rates are set by FERC. FERC approved the tariff. FERC orders apply."
    named = dict((a.slug, n) for a, n in fe.agencies_named(sections, REGISTER, whole=whole))
    assert named == {"federal-energy-regulatory-commission": 3}
    assert fe.agencies_named(sections, REGISTER) == [], "no name in the filing, no agency"


def test_an_ampersand_written_out_still_names_the_agency():
    text = "Reimbursement is set by the Centers for Medicare and Medicaid Services (CMS) each year. CMS ..."
    assert [a.slug for a, _ in fe.agencies_named(text, REGISTER)] == ["centers-for-medicare-medicaid-services"]


def test_a_generic_short_form_does_not_count_every_later_word():
    """'(the "Commission")' would count every later "Commission" -- of any agency."""
    text = ('The Federal Communications Commission (the "Commission") licenses our spectrum. '
            "The Commission may also review the merger. The Commission meets monthly.")
    named = dict((a.slug, n) for a, n in fe.agencies_named(text, REGISTER))
    assert named == {"federal-communications-commission": 1}


def test_agencies_every_listed_company_answers_to_and_one_word_names_are_not_regulators():
    text = ("The Internal Revenue Service audits us. The Securities and Exchange Commission requires filings. "
            "ACTION ITEMS for the board.")
    assert fe.agencies_named(text, REGISTER) == []


def test_only_agencies_named_often_enough_are_measured_and_at_most_three():
    a, b, c, d = REGISTER[:4]
    assert fe.select_regulators([(a, 70), (b, 32), (c, 19), (d, 6)]) == [(a, 70), (b, 32), (c, 19)]
    assert fe.select_regulators([(a, 16), (b, 3)]) == [(a, 16)]
    assert fe.select_regulators([(a, 4)]) == []


def test_the_business_and_risk_sections_are_the_body_not_the_table_of_contents():
    body = "Item 1. Business " + "We build ships for the Navy. " * 400 + "Item 1A. Risk Factors ... "
    toc = "Table of contents Item 1. Business 3 Item 3. Legal Proceedings 40 "
    text = toc + body + "Item 3. Legal Proceedings The Department of Justice sued."
    part, which = fe.business_and_risk_text(text)
    assert "build ships" in part and "Department of Justice" not in part
    assert which.startswith("Items 1 to 2")
    freeport = "Items 1. and 2. Business and Properties " + "We mine copper. " * 600 + "Item 3. Legal Proceedings x"
    assert "mine copper" in fe.business_and_risk_text(freeport)[0]
    assert fe.business_and_risk_text("An information form without items.")[1] == "the whole document"


def _instance(facts, contexts):
    """A minimal XBRL instance: contexts {id: (start, end, {axis: member})},
    facts [(concept, context id, value)]."""
    ctx = []
    for cid, (start, end, dims) in contexts.items():
        seg = "".join(f'<xbrldi:explicitMember dimension="srt:{axis}">{member}</xbrldi:explicitMember>'
                      for axis, member in dims.items())
        ctx.append(f'<xbrli:context id="{cid}"><xbrli:entity><xbrli:identifier scheme="x">1</xbrli:identifier>'
                   f'{"<xbrli:segment>" + seg + "</xbrli:segment>" if seg else ""}</xbrli:entity>'
                   f'<xbrli:period><xbrli:startDate>{start}</xbrli:startDate><xbrli:endDate>{end}</xbrli:endDate>'
                   f'</xbrli:period></xbrli:context>')
    body = "".join(f'<us-gaap:{c} contextRef="{cid}" unitRef="u">{v}</us-gaap:{c}>' for c, cid, v in facts)
    return ('<xbrli:xbrl xmlns:xbrli="http://www.xbrl.org/2003/instance" xmlns:xbrldi="http://xbrl.org/2006/xbrldi" '
            'xmlns:us-gaap="http://fasb.org/us-gaap/2020-01-31" xmlns:srt="http://fasb.org/srt/2020-01-31">'
            + "".join(ctx) + body + "</xbrli:xbrl>").encode()


FY, PY = ("2020-01-01", "2020-12-31"), ("2019-01-01", "2019-12-31")


def test_the_federal_share_is_the_whole_governments_revenue_over_the_total_for_the_reported_year():
    """Lockheed tags lmt:USGovernmentMember on Revenues. A state government, a
    foreign one, one agency and the year before are none of them the share."""
    inst = _instance(
        [("Revenues", "fy", 65398e6), ("Revenues", "usg", 48455e6), ("Revenues", "state", 9e9),
         ("Revenues", "foreign", 9e9), ("Revenues", "dod", 40e9), ("Revenues", "usg_py", 1e6)],
        {"fy": (*FY, {}), "usg": (*FY, {"MajorCustomersAxis": "lmt:U.S.GovernmentMember"}),
         "state": (*FY, {"MajorCustomersAxis": "hii:StateAndLocalGovernmentMember"}),
         "foreign": (*FY, {"MajorCustomersAxis": "gd:NonUSGovernmentMember"}),
         "dod": (*FY, {"MajorCustomersAxis": "gd:DepartmentOfDefenseMember"}),
         "usg_py": (*PY, {"MajorCustomersAxis": "lmt:USGovernmentMember"})})
    out = fe.tagged_government_share(inst, "2020-12-31")
    assert out["share"] == pytest.approx(48455 / 65398)
    assert out["revenue"] == 65398e6


def test_a_tagged_percentage_counts_unless_it_is_a_bound():
    """Huntington Ingalls tags "over 95%" on a range axis: a floor, not the share."""
    tagged = _instance([("ConcentrationRiskPercentage1", "pct", 0.87)],
                       {"pct": (*FY, {"MajorCustomersAxis": "ldos:USGovernmentMember",
                                      "ConcentrationRiskByBenchmarkAxis": "us-gaap:RevenueNetMember"})})
    assert fe.tagged_government_share(tagged, "2020-12-31")["share"] == 0.87
    bound = _instance([("ConcentrationRiskPercentage1", "pct", 0.95)],
                      {"pct": (*FY, {"MajorCustomersAxis": "hii:USGovernmentMember",
                                     "RangeAxis": "srt:MinimumMember"})})
    assert fe.tagged_government_share(bound, "2020-12-31")["share"] is None
    generic = _instance([("ConcentrationRiskPercentage1", "pct", 0.96)],
                        {"pct": (*FY, {"ConcentrationRiskByTypeAxis":
                                       "us-gaap:GovernmentContractsConcentrationRiskMember"})})
    assert fe.tagged_government_share(generic, "2020-12-31")["share"] is None, "which government is not said"


@pytest.mark.live
@pytest.mark.parametrize("symbol,day,expected", [
    ("USB", "2021-02-11", {"federal-reserve-system", "federal-deposit-insurance-corporation",
                           "comptroller-of-the-currency"}),
    ("DUK", "2021-02-11", {"federal-energy-regulatory-commission", "nuclear-regulatory-commission"}),
    ("UNP", "2021-02-11", {"surface-transportation-board", "federal-railroad-administration"}),
])
def test_live_a_company_is_read_against_the_regulators_its_own_filing_names(symbol, day, expected):
    """A bank, a utility and a railroad -- under the table, none and none and
    the Department of Defense."""
    found = fe.regulators_of(symbol, day)
    assert found is not None
    slugs = {a.slug for a, _ in found.selected}
    assert expected <= slugs, (found.filing, found.selected)
    assert "defense-department" not in slugs
    assert found.filing.split(" filed ")[1] <= day
