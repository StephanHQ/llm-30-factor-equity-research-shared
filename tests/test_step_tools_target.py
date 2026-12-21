"""The masked company in the step tools (2026-11-14). Under masking a step knows
the company only as TARGET_EQUITY; a tool asked for it found nothing, and Factor
15 wrote "no Yahoo price history" for a company whose closes the engine held."""
import pytest

from src.router import step_tools
from src.router.masking import MASK_NAME, MASK_TICKER


def test_the_mask_names_the_company_in_a_tool_and_is_masked_in_its_answer(monkeypatch):
    seen = {}

    def fake_prices(as_of, symbol, compare_to=None):
        seen["symbol"], seen["compare_to"] = symbol, compare_to
        return f"{symbol} closed at 10.00 on {as_of}; Media and Games Invest SE (VRV.DE) against {compare_to}"
    monkeypatch.setitem(step_tools._IMPL, "market_prices",
                        lambda as_of, a: fake_prices(as_of, a["symbol"], a.get("compare_to")))
    target = {"ticker": "VRV.DE", "company_name": "Verve Group SE", "former_names": ["Media and Games Invest SE"]}
    text, failed, _ = step_tools.call_tool("2018-06-09", "market_prices",
                                           {"symbol": MASK_TICKER, "compare_to": "^GDAXI"}, target=target)
    assert not failed and seen == {"symbol": "VRV.DE", "compare_to": "^GDAXI"}
    assert "VRV.DE" not in text and "Media and Games Invest" not in text
    assert MASK_TICKER in text and MASK_NAME in text
    # Another company's symbol passes through as given.
    step_tools.call_tool("2018-06-09", "market_prices", {"symbol": "SPY"}, target=target)
    assert seen["symbol"] == "SPY"


def test_a_bound_target_reaches_the_server_and_withdraws(tmp_path, monkeypatch):
    monkeypatch.setattr(step_tools, "_folder", lambda: tmp_path)
    monkeypatch.setenv("HOMM_STEP_TOOLS", "Factor 15")
    step_tools.bind_target("Factor 15", "2021-08-21", "OTLY", {"ticker": "OTLY", "company_name": "Oatly Group AB"})
    assert step_tools.target_bound("Factor 15", "2021-08-21", "OTLY")
    _, _, _ = step_tools.session("2021-08-21", "Factor 15", "OTLY")
    assert any(p.name.startswith("target_") for p in tmp_path.iterdir())
    step_tools.bind_target("Factor 15", "2021-08-21", "OTLY", None)
    assert not step_tools.target_bound("Factor 15", "2021-08-21", "OTLY")


@pytest.mark.live
@pytest.mark.warm_cache
def test_the_price_tool_states_the_share_basis_after_a_later_split():
    """Oatly's 2021 closes are on the basis of its 1:20 reverse split of 2025: the
    tool gave 312.60 where the date's own close was 15.63."""
    line = step_tools._share_basis_line("OTLY", "2021-08-21", 312.60)
    assert "a factor of 0.05" in line and "the last close was 15.63" in line
    assert step_tools._share_basis_line("LMT", "2021-02-11", 330.0) == ""
