# Data Ingestion & API Payload Registry

**Target Ticker:** `CCJ` (Cameco Corporation)  
**Sector / Industry:** Energy  
**Point-in-Time As-Of Date:** `2019-12-01`  
**Pipeline Execution Timestamp:** `2026-10-24T10:27:08Z`  
**Audit Verification Status:** `PASSED`  

---

## 📦 Ingested Raw API Payloads & Data Files

| Artifact File | Primary Data Provider | Category | Size | Key Parameters & Metrics Extracted |
| :--- | :--- | :--- | :--- | :--- |
| [`financial_statements.json`](./financial_statements.json) | **SEC EDGAR XBRL (10-K / Form 4 Filings)** | Audited Financial Statements & Forensic Metrics | 5.6 KB | Revenue (USD 1.6B), EBIT (USD 0.1B), FCF (USD 472.7M), ROIC (3.4%), Altman Z (N/A) |
| [`macro_data.json`](./macro_data.json) | **FRED St. Louis Fed / Yale Shiller / Quandl** | Macroeconomic Indicators & Monetary Environment | 4.5 KB | Real GDP (2.1%), CPI (1.8%), Fed Funds (1.83%), M2 YoY (6.7%), Shiller CAPE (29.8x) |
| [`market_data.json`](./market_data.json) | **Yahoo Finance (v8) / NASDAQ Exchange** | Market Pricing, Trading Multiples & Liquidity | 8.7 KB | Closing price (USD 9.25), Forward P/E (29.3), Beta (0.79), Market Cap (USD 3.7B) |
| [`raw_factor2_demand_drivers.json`](./raw_factor2_demand_drivers.json) | **Multi-Source Public API Aggregator** | Supplementary Grounding Evidence | 0.4 KB | Raw structured JSON API payload |
| [`raw_fred_macro_payload.json`](./raw_fred_macro_payload.json) | **FRED St. Louis Fed / Yale Shiller / Quandl** | Macroeconomic Indicators & Monetary Environment | 4.5 KB | Real GDP (2.1%), CPI (1.8%), Fed Funds (1.83%), M2 YoY (6.7%), Shiller CAPE (29.8x) |
| [`raw_macro_regime.json`](./raw_macro_regime.json) | **FRED St. Louis Fed / Yale Shiller / Quandl** | Macroeconomic Indicators & Monetary Environment | 0.4 KB | Real GDP (2.1%), CPI (1.8%), Fed Funds (1.83%), M2 YoY (6.7%), Shiller CAPE (29.8x) |
| [`raw_sec_edgar_financials.json`](./raw_sec_edgar_financials.json) | **SEC EDGAR XBRL (10-K / Form 4 Filings)** | Audited Financial Statements & Forensic Metrics | 5.6 KB | Revenue (USD 1.6B), EBIT (USD 0.1B), FCF (USD 472.7M), ROIC (3.4%), Altman Z (N/A) |
| [`raw_world_bank_demographics.json`](./raw_world_bank_demographics.json) | **World Bank Open Data API (SP.POP.GROW / GC.XPN)** | Demographic Growth & Sovereign Expenditures | 0.3 KB | Annual population growth rate (%) and government expenditure % of GDP |
| [`raw_yfinance_info_CCJ.json`](./raw_yfinance_info_CCJ.json) | **Yahoo Finance (v8) / NASDAQ Exchange** | Market Pricing, Trading Multiples & Liquidity | 8.7 KB | Closing price (USD 9.25), Forward P/E (29.3), Beta (0.79), Market Cap (USD 3.7B) |
| [`raw_yfinance_market_payload.json`](./raw_yfinance_market_payload.json) | **Yahoo Finance (v8) / NASDAQ Exchange** | Market Pricing, Trading Multiples & Liquidity | 4.6 KB | Closing price (USD 9.25), Forward P/E (29.3), Beta (0.79), Market Cap (USD 3.7B) |

---

## 🔍 Data Provenance & Point-in-Time Discipline

1. **Point-in-Time Authenticity**:
   All data payloads archived in this directory capture the exact macroeconomic, corporate financial, and market trading reality as of **2019-12-01**.
2. **Deterministic Reproducibility**:
   The mathematical computations and scoring algorithms in `homm_30_factor_CCJ_report.pdf` strictly derive from the raw records in these JSON files.
3. **No Lookahead Bias**:
   Future data subsequent to `2019-12-01` is strictly excluded from all scoring clusters.

---
*Generated automatically by AI Stock Analyst Data Ingestion Subsystem.*
