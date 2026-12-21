# Data Ingestion & API Payload Registry

**Target Ticker:** `LVS` (Las Vegas Sands Corp.)  
**Sector / Industry:** Consumer Cyclical  
**Point-in-Time As-Of Date:** `2021-06-30`  
**Pipeline Execution Timestamp:** `2026-10-25T06:08:36Z`  
**Audit Verification Status:** `PASSED`  

---

## 📦 Ingested Raw API Payloads & Data Files

| Artifact File | Primary Data Provider | Category | Size | Key Parameters & Metrics Extracted |
| :--- | :--- | :--- | :--- | :--- |
| [`financial_statements.json`](./financial_statements.json) | **SEC EDGAR XBRL (10-K / Form 4 Filings)** | Audited Financial Statements & Forensic Metrics | 4.6 KB | Revenue (USD 3.6B), EBIT (USD -1.7B), FCF (USD -2,642.0M), ROIC (N/A), Altman Z (N/A) |
| [`macro_data.json`](./macro_data.json) | **FRED St. Louis Fed / Yale Shiller / Quandl** | Macroeconomic Indicators & Monetary Environment | 4.7 KB | Real GDP (6.4%), CPI (4.9%), Fed Funds (0.06%), M2 YoY (13.8%), Shiller CAPE (36.5x) |
| [`market_data.json`](./market_data.json) | **Yahoo Finance (v8) / NASDAQ Exchange** | Market Pricing, Trading Multiples & Liquidity | 8.7 KB | Closing price (USD 52.69), Forward P/E (N/A), Beta (0.93), Market Cap (USD 40.3B) |
| [`raw_factor2_demand_drivers.json`](./raw_factor2_demand_drivers.json) | **Multi-Source Public API Aggregator** | Supplementary Grounding Evidence | 0.4 KB | Raw structured JSON API payload |
| [`raw_fred_macro_payload.json`](./raw_fred_macro_payload.json) | **FRED St. Louis Fed / Yale Shiller / Quandl** | Macroeconomic Indicators & Monetary Environment | 4.7 KB | Real GDP (6.4%), CPI (4.9%), Fed Funds (0.06%), M2 YoY (13.8%), Shiller CAPE (36.5x) |
| [`raw_macro_regime.json`](./raw_macro_regime.json) | **FRED St. Louis Fed / Yale Shiller / Quandl** | Macroeconomic Indicators & Monetary Environment | 0.6 KB | Real GDP (6.4%), CPI (4.9%), Fed Funds (0.06%), M2 YoY (13.8%), Shiller CAPE (36.5x) |
| [`raw_sec_edgar_financials.json`](./raw_sec_edgar_financials.json) | **SEC EDGAR XBRL (10-K / Form 4 Filings)** | Audited Financial Statements & Forensic Metrics | 4.6 KB | Revenue (USD 3.6B), EBIT (USD -1.7B), FCF (USD -2,642.0M), ROIC (N/A), Altman Z (N/A) |
| [`raw_world_bank_demographics.json`](./raw_world_bank_demographics.json) | **World Bank Open Data API (SP.POP.GROW / GC.XPN)** | Demographic Growth & Sovereign Expenditures | 0.3 KB | Annual population growth rate (%) and government expenditure % of GDP |
| [`raw_yfinance_info_LVS.json`](./raw_yfinance_info_LVS.json) | **Yahoo Finance (v8) / NASDAQ Exchange** | Market Pricing, Trading Multiples & Liquidity | 7.8 KB | Closing price (USD 52.69), Forward P/E (N/A), Beta (0.93), Market Cap (USD 40.3B) |
| [`raw_yfinance_market_payload.json`](./raw_yfinance_market_payload.json) | **Yahoo Finance (v8) / NASDAQ Exchange** | Market Pricing, Trading Multiples & Liquidity | 4.7 KB | Closing price (USD 52.69), Forward P/E (N/A), Beta (0.93), Market Cap (USD 40.3B) |

---

## 🔍 Data Provenance & Point-in-Time Discipline

1. **Point-in-Time Authenticity**:
   All data payloads archived in this directory capture the exact macroeconomic, corporate financial, and market trading reality as of **2021-06-30**.
2. **Deterministic Reproducibility**:
   The mathematical computations and scoring algorithms in `homm_30_factor_LVS_report.pdf` strictly derive from the raw records in these JSON files.
3. **No Lookahead Bias**:
   Future data subsequent to `2021-06-30` is strictly excluded from all scoring clusters.

---
*Generated automatically by AI Stock Analyst Data Ingestion Subsystem.*
