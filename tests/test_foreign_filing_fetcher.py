"""The foreign filing fetcher's check of whose report a document is (2026-11-13)."""


# ---------------------------------------------------------------------------
# Whose report it is (2026-11-13)
# ---------------------------------------------------------------------------
def test_a_cover_that_presents_another_company_of_the_issuers_name_is_not_its_report():
    """For Siemens AG at 2021-06-30 the search took the 2020 annual report of
    Siemens AS, the Norwegian company, and the interim report of Siemens
    Financieringsmaatschappij N.V., both from siemens.com. A subsidiary names
    its parent further in, never at its own top."""
    from src.dal.foreign_filing_fetcher import other_entity_on_cover
    siemens = ["Siemens Aktiengesellschaft"]
    assert other_entity_on_cover("2020 Annual Report Siemens AS in English",
                                 "Siemens AS l Annual report 2020 siemens.no Translation only", siemens) == "Siemens AS"
    sfm = ("Siemens Financieringsmaatschappij N.V. INTERIM MANAGEMENT REPORT October 1, 2020 - March 31, 2021 "
           + "x " * 300 + "guaranteed by Siemens AG")
    assert other_entity_on_cover("Interim Report 2021", sfm, siemens) == "Siemens Financieringsmaatschappij N.V."
    assert other_entity_on_cover("Anual Report Siemens, S.A. 2021", "Annual Report Siemens, S.A. 2021", siemens) \
        == "Siemens, S.A."
    # The issuer's own reports: named (AG for Aktiengesellschaft), or no other company of its name.
    assert other_entity_on_cover("Annual Financial Statements of Siemens AG", "Siemens AG ...", siemens) is None
    assert other_entity_on_cover("Siemens Annual Report 2020", "Annual Report 2020 Organization of the Siemens Group",
                                 siemens) is None
    # "as" in running text is not a Norwegian company: legal forms in their own capitals.
    assert other_entity_on_cover("", "Siemens Healthineers as well as Siemens Energy grew", siemens) is None
    ströer = ["Ströer SE & Co. KGaA", "Stroer SE & Co. KGaA"]
    assert other_entity_on_cover("Geschäftsbericht 2018", "GESCHÄFTSBERICHT 2018 STRÖER SE & CO. KGAA", ströer) is None
    assert other_entity_on_cover("anything", "Siemens AS", []) is None, "without the register's names, no check"
