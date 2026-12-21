# Data Ingestion & API Payload Registry

**Target Ticker:** `CNP` (CenterPoint Energy, Inc.)  
**Sector / Industry:** Utilities  
**Point-in-Time As-Of Date:** `2021-06-30`  
**Pipeline Execution Timestamp:** `2026-10-25T10:32:30Z`  
**Audit Verification Status:** `PASSED`  

---

## 📦 Ingested Raw API Payloads & Data Files

| Artifact File | Primary Data Provider | Category | Size | Key Parameters & Metrics Extracted |
| :--- | :--- | :--- | :--- | :--- |
| [`financial_statements.json`](./financial_statements.json) | **SEC EDGAR XBRL (10-K / Form 4 Filings)** | Audited Financial Statements & Forensic Metrics | 6.0 KB | Revenue (USD 7.4B), EBIT (USD 1.0B), FCF (USD -601.0M), ROIC (5.8%), Altman Z (N/A) |
| [`macro_data.json`](./macro_data.json) | **FRED St. Louis Fed / Yale Shiller / Quandl** | Macroeconomic Indicators & Monetary Environment | 4.7 KB | Real GDP (6.4%), CPI (4.9%), Fed Funds (0.06%), M2 YoY (13.8%), Shiller CAPE (36.5x) |
| [`market_data.json`](./market_data.json) | **Yahoo Finance (v8) / NASDAQ Exchange** | Market Pricing, Trading Multiples & Liquidity | 10.5 KB | Closing price (USD 24.52), Forward P/E (20.3), Beta (0.75), Market Cap (USD 13.5B) |
| [`raw_factor2_demand_drivers.json`](./raw_factor2_demand_drivers.json) | **Multi-Source Public API Aggregator** | Supplementary Grounding Evidence | 0.4 KB | Raw structured JSON API payload |
| [`raw_fred_macro_payload.json`](./raw_fred_macro_payload.json) | **FRED St. Louis Fed / Yale Shiller / Quandl** | Macroeconomic Indicators & Monetary Environment | 4.7 KB | Real GDP (6.4%), CPI (4.9%), Fed Funds (0.06%), M2 YoY (13.8%), Shiller CAPE (36.5x) |
| [`raw_macro_regime.json`](./raw_macro_regime.json) | **FRED St. Louis Fed / Yale Shiller / Quandl** | Macroeconomic Indicators & Monetary Environment | 0.6 KB | Real GDP (6.4%), CPI (4.9%), Fed Funds (0.06%), M2 YoY (13.8%), Shiller CAPE (36.5x) |
| [`raw_sec_edgar_financials.json`](./raw_sec_edgar_financials.json) | **SEC EDGAR XBRL (10-K / Form 4 Filings)** | Audited Financial Statements & Forensic Metrics | 6.0 KB | Revenue (USD 7.4B), EBIT (USD 1.0B), FCF (USD -601.0M), ROIC (5.8%), Altman Z (N/A) |
| [`raw_world_bank_demographics.json`](./raw_world_bank_demographics.json) | **World Bank Open Data API (SP.POP.GROW / GC.XPN)** | Demographic Growth & Sovereign Expenditures | 0.3 KB | Annual population growth rate (%) and government expenditure % of GDP |
| [`raw_yfinance_info_CNP.json`](./raw_yfinance_info_CNP.json) | **Yahoo Finance (v8) / NASDAQ Exchange** | Market Pricing, Trading Multiples & Liquidity | 9.7 KB | Closing price (USD 24.52), Forward P/E (20.3), Beta (0.75), Market Cap (USD 13.5B) |
| [`raw_yfinance_market_payload.json`](./raw_yfinance_market_payload.json) | **Yahoo Finance (v8) / NASDAQ Exchange** | Market Pricing, Trading Multiples & Liquidity | 6.0 KB | Closing price (USD 24.52), Forward P/E (20.3), Beta (0.75), Market Cap (USD 13.5B) |

---

## 🔍 Data Provenance & Point-in-Time Discipline

1. **Point-in-Time Authenticity**:
   All data payloads archived in this directory capture the exact macroeconomic, corporate financial, and market trading reality as of **2021-06-30**.
2. **Deterministic Reproducibility**:
   The mathematical computations and scoring algorithms in `homm_30_factor_CNP_report.pdf` strictly derive from the raw records in these JSON files.
3. **No Lookahead Bias**:
   Future data subsequent to `2021-06-30` is strictly excluded from all scoring clusters.

---
*Generated automatically by AI Stock Analyst Data Ingestion Subsystem.*
