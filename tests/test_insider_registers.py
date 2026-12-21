"""Insider registers outside SEC Form 4 (src/dal/insider_registers.py,
2026-10-18; Factor 19 under HOMM_INSIDER_REGISTERS=1, off by default until
measured). Chosen by the listing's country; Canada's SEDI refuses automated
access; BaFin keeps 12 months."""

from datetime import date

import pytest

from src.dal import insider_registers as ir
from src.dal.data_fetcher import DataFetcher
from src.dal.models import FinancialStatementData, TickerMarketData

HEAD = ["Publiceringsdatum", "Emittent", "LEI-kod", "Anmälningsskyldig", "Person i ledande ställning", "Befattning",
        "Närstående", "Korrigering", "Beskrivning av korrigering", "Är förstagångsrapportering",
        "Är kopplad till aktieprogram", "Karaktär", "Instrumenttyp", "Instrumentnamn", "ISIN", "Transaktionsdatum",
        "Volym", "Volymsenhet", "Pris", "Valuta", "Handelsplats", "Status", ""]


def _row(published, issuer, person, kind, tx_date, volume, price, status="Aktuell", programme="Nej", ccy="SEK",
         unit="Antal"):
    return [f"{published} 10:00:00", issuer, "LEI", person, person, "VD", "", "", "", "Ja", programme, kind, "Aktie",
            "ABC B", "SE0000000001", f"{tx_date} 00:00:00", volume, unit, price, ccy, "XSTO", status, ""]


def _export(rows):
    return "\n".join(";".join(r) for r in [HEAD] + rows).encode("utf-16-le")


def test_the_export_is_read_as_it_stood_on_the_date():
    raw = _export([
        _row("2019-03-01", "Exempel AB", "A", "Förvärv", "2019-02-28", "1 000", "100,50"),
        _row("2019-04-01", "Exempel AB", "B", "Avyttring", "2019-03-29", "500", "200"),
        _row("2018-01-01", "Exempel AB", "C", "Förvärv", "2017-12-29", "10", "1"),           # before the window
        _row("2019-06-01", "Exempel AB", "D", "Förvärv", "2019-05-31", "10", "1"),           # after the date
        _row("2019-04-02", "Exempel AB", "E", "Förvärv", "2019-04-01", "10", "1", status="Makulerad"),
        _row("2019-04-10", "Exempel AB", "B", "Avyttring", "2019-03-29", "600", "200"),      # B's correction
        _row("2019-04-05", "Annat Bolag AB", "F", "Förvärv", "2019-04-04", "10", "1"),       # another issuer
    ])
    rows = ir.parse_fi_export(raw, "Exempel AB", "2019-05-28")
    assert [(r["person"], r["volume"]) for r in rows] == [("A", 1000.0), ("B", 600.0)]
    line = ir.summarize(rows, "Finansinspektionen", "2018-05-28", "2019-05-28")
    assert "1 acquisitions (SEK 100,500), 1 disposals (SEK 120,000)" in line


def test_an_amount_filed_as_an_amount_is_not_multiplied_by_its_price():
    """A volume filed in the unit "Belopp" is the amount itself; the price field
    repeats it (a synthetic option filed as NOK 741,176 in both fields read as
    NOK 549bn until 2026-10-23)."""
    raw = _export([
        _row("2021-04-16", "Exempel AB", "A", "Lösen minskning", "2021-04-15", "741176,0", "741176,0", ccy="NOK",
             unit="Belopp"),
        _row("2021-04-29", "Exempel AB", "B", "Avyttring", "2021-04-29", "28 168", "268,70"),
        _row("2021-05-02", "Exempel AB", "C", "Förvärv", "2021-05-02", "100", "250"),
        _row("2021-05-03", "Exempel AB", "D", "Förvärv", "2021-05-03", "5", "12", unit="Procent"),
    ])
    rows = ir.parse_fi_export(raw, "Exempel AB", "2021-06-30")
    values = {r["person"]: r["value"] for r in rows}
    assert values["A"] == 741176.0 and values["B"] == 28168 * 268.70 and values["D"] is None
    line = ir.summarize(rows, "Finansinspektionen", "2020-06-30", "2021-06-30")
    assert "Largest in SEK: B" in line and "NOK" not in line.split("Largest in SEK:")[1]
    assert "SEK 7.57M" in line and "SEK 25,000" in line


def test_the_register_follows_the_listings_country_and_names_each_gap():
    assert ir.register_for("se") == "FI" and ir.register_for("DE") == "BAFIN" and ir.register_for("CA") == "SEDI"
    assert ir.register_for("US") is None
    fact, prov = ir.register_fact("Cameco Corp", "CA", "2019-12-01")
    assert prov == "UNAVAILABLE" and "terms of use" in fact
    out = ir._bafin_activity("Beispiel AG", "2019-05-28", today=date(2026, 10, 18))
    assert "12 months after first publication" in out["reason"], "no request is made for a past date"


def test_the_switch_and_the_country_decide_whether_it_is_read(monkeypatch):
    market = TickerMarketData(ticker="CCJ", company_name="Cameco Corp")
    monkeypatch.setenv("HOMM_INSIDER_REGISTERS", "0")
    assert DataFetcher.with_insider_register(DataFetcher.__new__(DataFetcher), market, "CCJ:XTSE", "2019-12-01") is market
    monkeypatch.setenv("HOMM_INSIDER_REGISTERS", "1")
    us = DataFetcher.with_insider_register(DataFetcher.__new__(DataFetcher), market, "LMT:XNYS", "2021-02-11")
    assert us.insider_register_fact is None, "a US listing keeps Form 4 alone"
    ca = DataFetcher.with_insider_register(DataFetcher.__new__(DataFetcher), market, "CCJ:XTSE", "2019-12-01")
    assert ca.insider_register_provenance == "UNAVAILABLE" and "SEDI" in ca.insider_register_fact


def test_factor19_reads_the_register_line(monkeypatch):
    from src.workflows.micro import evaluate_factor_19_insider_transparency
    from tests.measuring_router import MeasuringRouter, _StubDossier
    market = TickerMarketData(ticker="XYZ", company_name="Exempel AB",
                              insider_register_fact="INSIDER_REGISTER (Finansinspektionen ...): 3 acquisitions",
                              insider_register_provenance=ir.PROVENANCE_FI)
    router = MeasuringRouter()
    evaluate_factor_19_insider_transparency(FinancialStatementData(ticker="XYZ"), market, router=router,
                                            dossier=_StubDossier())
    assert "3 acquisitions" in router.measured and "outside SEC Form 4" in router.measured


@pytest.mark.live
def test_finansinspektionen_serves_a_swedish_issuer_as_published_on_a_past_date():
    out = ir.register_activity("Telefonaktiebolaget LM Ericsson (publ)", "SE", "2019-05-28")
    assert out.get("provenance") == ir.PROVENANCE_FI, out
    assert "acquisitions" in out["fact"] and "disposals" in out["fact"] and "2018-05-28 to 2019-05-28" in out["fact"]


@pytest.mark.live
def test_bafin_answers_for_today_with_a_count_or_a_named_gap():
    out = ir.register_activity("Ströer SE & Co. KGaA", "DE", date.today().isoformat())
    assert ("fact" in out and out["provenance"] == ir.PROVENANCE_BAFIN) or "holds no" in out.get("reason", ""), out
