"""Test fixtures whose values count as MEASURED.

Since 2026-09-26 no consumer reads a figure whose provenance does not name a
real source: an unlabelled number is treated exactly like a missing one. A
unit test that builds a TickerMarketData / FinancialStatementData /
MacroEconomicData by hand to exercise a rule therefore has to say that its
numbers stand for measurements, or the rule never sees them.

These factories do that and nothing else: every field the test supplies gets
its governing provenance tag set to a real source label, unless the test set
that provenance itself (a test that checks an UNTRUSTED provenance is ignored
passes it explicitly and keeps it). Fields the test does not supply stay None /
UNAVAILABLE, so "not measured" is still what an omitted field means.
"""

from typing import Any, Dict, Tuple, Union

from src.dal.models import FinancialStatementData, MacroEconomicData, TickerMarketData

# The source label written for a supplied value. Company data reads like an
# SEC XBRL figure (several consumers allow-list that tag); macro series use
# the "REAL" tag their consumers compare against.
_COMPANY_SOURCE = "SEC_EDGAR_XBRL"
_MACRO_SOURCE = "REAL"

# Identity keys are not measurements and label nothing.
_IDENTITY = {"ticker", "company_name", "fiscal_year"}

# Provenance fields that govern a field of a different name.
_MARKET_GOVERNORS: Dict[str, Union[str, Tuple[str, ...]]] = {
    "sector": "sector_industry_provenance",
    "industry": "sector_industry_provenance",
    "insider_buying_3m_usd": "insider_activity_provenance",
    "insider_selling_3m_usd": "insider_activity_provenance",
    "insider_transactions": "insider_activity_provenance",
    "order_backlog_usd": "order_backlog_provenance",
    "commodity_cash_cost": "commodity_cost_data_provenance",
    "commodity_incentive_price": "commodity_cost_data_provenance",
    "policy_momentum_fact": "policy_momentum_provenance",
    "debt_to_gdp_pct": "debt_to_gdp_provenance",
    "historical_5y_median_pe": "valuation_history_provenance",
    "trailing_pe_series": "valuation_history_provenance",
    # An enterprise value is measured only when the market cap inside it is.
    "enterprise_value": ("enterprise_value_provenance", "market_cap_provenance"),
}
_FIN_GOVERNORS = {
    "gross_margin_pct": "gross_profit_provenance",
    "insider_net_shares_bought_sold": "insider_activity_provenance",
    "form4_filings_count_last_12m": "insider_activity_provenance",
    "patent_citations_count": "qualitative_ip_data_provenance",
    "clinical_trials_count": "qualitative_ip_data_provenance",
    "working_capital": "current_ratio_provenance",
}
_MACRO_GOVERNORS = {
    "gov_expenditure_pct_gdp": "gov_expenditure_provenance",
    "population_growth_rate": "population_growth_provenance",
    "business_inventory_yoy": "business_inventory_provenance",
    "consumer_sentiment_index": "consumer_sentiment_provenance",
    "elderly_population_growth_yoy": "elderly_population_growth_provenance",
    "internet_penetration_yoy_pp": "internet_penetration_provenance",
    "defense_spending_yoy": "defense_spending_provenance",
    "buffett_ratio_pct": "buffett_ratio_provenance",
    "carbon_price_yoy_pct": "carbon_price_provenance",
    "green_subsidy_proxy_yoy": "green_subsidy_proxy_provenance",
}


def _label(cls, kwargs: Dict[str, Any], governors: Dict[str, Any], source: str,
            snapshot: Dict[str, str]) -> Dict[str, Any]:
    out = dict(kwargs)
    fields = cls.model_fields
    supplied = [k for k, v in kwargs.items()
                if v is not None and not k.endswith("_provenance") and k not in _IDENTITY]
    for name in supplied:
        provs = governors.get(name) or (f"{name}_provenance" if f"{name}_provenance" in fields else None)
        for prov in ((provs,) if isinstance(provs, str) else (provs or ())):
            if prov in fields and prov not in kwargs:
                out[prov] = source
    for prov, tag in snapshot.items():
        if supplied and prov in fields and prov not in kwargs:
            out[prov] = tag
    return out


def measured_market(**kwargs: Any) -> TickerMarketData:
    return TickerMarketData(**_label(TickerMarketData, kwargs, _MARKET_GOVERNORS, _COMPANY_SOURCE,
                                     {"market_data_provenance": "YAHOO_PRICE_HISTORY"}))


def measured_fin(**kwargs: Any) -> FinancialStatementData:
    return FinancialStatementData(**_label(FinancialStatementData, kwargs, _FIN_GOVERNORS, _COMPANY_SOURCE,
                                           {"fundamentals_data_provenance": _COMPANY_SOURCE}))


def measured_macro(**kwargs: Any) -> MacroEconomicData:
    return MacroEconomicData(**_label(MacroEconomicData, kwargs, _MACRO_GOVERNORS, _MACRO_SOURCE, {}))
