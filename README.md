# Business Finance, P&L Profitability & Cash Flow Analytics

[![Finance Data Pipeline & QA Validation](https://github.com/Puranjay-sharma/business-finance-profitability-analytics/actions/workflows/ci.yml/badge.svg)](https://github.com/Puranjay-sharma/business-finance-profitability-analytics/actions/workflows/ci.yml)

**Live Interactive Dashboard:** [Launch Interactive Dashboard (GitHub Pages)](https://puranjay-sharma.github.io/business-finance-profitability-analytics/) · **Source Dataset:** [Kaggle (`findi360/general-ledger-trial-balance-dataset-power-bi`)](https://www.kaggle.com/datasets/findi360/general-ledger-trial-balance-dataset-power-bi)

An end-to-end **Corporate Finance & FP&A Analytics** case study transforming **4,469 double-entry General Ledger journal lines** (`1,224` balanced journals across 12 retail stores, 1 Distribution Centre, and 5 HQ departments) into a normalized star schema, Trial Balance & P&L SQL suite, zero-trust accounting assertions, executive visualizations, a mobile-responsive interactive browser dashboard, and a 2-page Power BI (`.pbip`) report.

---

## Executive Snapshot (Q1 2024: Jan 1 – Mar 31, 2024)

| Metric | Verified Value |
| :--- | :--- |
| **Trial Balance Integrity** | **\$94,162,697.02 Debit == \$94,162,697.02 Credit** (`0.00` imbalance across `1,224` journals) |
| **Q1 Total Income / Sales Revenue** | **\$17,135,194.43** (`$17,047,314.50` retail sales + operating/finance income) |
| **Gross Profit & Gross Margin** | **\$5,247,249.12** (**30.78%** Gross Margin on sales; `$11.80M` COGS) |
| **Q1 Net Income & Net Margin** | **\$771,785.07** (**4.50%** Q1 Net Margin — scaling from **1.54%** Jan to **8.53%** Mar) |
| **Operating Net Cash Flow (Q1)** | **+\$1,631,397.95** (Ending Bank Cash **\$5,541,397.95**; Feb dipped **-\$1.04M**) |

---

## Key Financial Insights

1. **Operating Leverage Multiplied Net Margin 5.5× in March (`1.56% -> 8.53%`):** Sales jumped **+46.49%** vs. January (`$4.93M -> $7.22M` during Ramadan), while **Fixed Costs held flat at ~$1.39M/month** (`$1,386K` Jan, `$1,385K` Feb, `$1,387K` Mar)—magnifying Net Income 8× (`$76.6K -> $618.2K`) even as Gross Margin dipped **-132 bps (`31.41% -> 30.09%`)**.
2. **February Cash Burn (`-$1,041,332.77`) Masked Behind Steady Q1 Accounting Profit:** Isolating `RET-0000001` opening cash (`$3,910,000.00`) from operating bank entries exposes a **-$1.04M cash outflow trough in February** (`$6.73M` inflows vs. `$7.77M` outflows) before March's `+$1.39M` rebound lifted ending cash to `$5,541,397.95` (reconciling to the exact cent with the Balance Sheet).
3. **4-Wall Store Contribution vs. Centralized Distribution COGS (`RET-DC`):** Stores earn direct retail inflows minus store rent/payroll (**Hypermarkets `+$7.33M`**, **Supermarkets `+$7.12M`**, **Express `+$0.96M`**), whereas wholesale inventory COGS (`-$12.44M`) books centrally at `Distribution centre Jebel Ali` alongside HQ overhead (`-$2.20M`).
4. **GL Batch Posting Cadence, Ramadan Spike & Future Cost Centres:** Retail revenue posts in `13` summary journal batches across Q1 (`3` Ramadan-flagged batches averaging **\$1,516,408.47** vs. `10` non-Ramadan batches averaging **\$1,249,808.91**, a **+21.3%** surge per posting cycle). Dimension auditing also caught `RET-S011` and `RET-S012` (`OpenDate` in 2025) carrying zero Q1 2024 postings, flagged accurately via `is_operating_q1_2024`.

---

## Visual Insights

![Monthly Revenue vs Expenses and Net Margin](charts/01_monthly_revenue_expenses_margins.png)
![Q1 Consolidated P&L Waterfall](charts/02_q1_pnl_bridge_waterfall.png)
![Monthly Operating Cash Flow and Cash Balance](charts/03_monthly_operating_cash_flow.png)
![Cost Behaviour and Operating Leverage](charts/04_cost_behaviour_operating_leverage.png)
![Store Format 4-Wall Margins vs DC and HQ](charts/05_store_format_4wall_margins.png)
![March vs Jan Baseline P&L Variance](charts/06_variance_vs_jan_baseline.png)

---

## Scenario-Based Financial Opportunities *(Illustrative Sensitivity Models)*

> *Note: Scenario estimates illustrate margin and working-capital mechanics at observed Q1 volumes—not guaranteed financial forecasts.*

1. **Protect Peak-Month Gross Margin (`-132 bps` Dilution in March):** Recovering **+50 bps (`0.50%`)** of March's gross margin dip across `$7.22M` monthly sales represents an illustrative **~\$36.1K/month** Gross Profit preservation scenario.
2. **Smooth February Payables Timing (`-$1.04M` Cash Dip):** Coordinating pre-Ramadan inventory build (`$5.62M` closing Inventory) with Trade Payables (`$7.09M`) prevents recurring February operating cash troughs.
3. **Drive Off-Peak Volume Over `$1.39M/mo` Fixed Base:** Lifting Jan/Feb baseline sales (`$4.9M/mo`) by **+10%** at `31.2%` Gross Margin adds **~\$153K/month** in illustrative pre-tax operating contribution with flat fixed payroll.

## How Finance Leaders Should Act Monthly
- **Reconcile P&L Profit with Bank Cash Monthly:** Exclude opening balance journals before judging monthly cash generation.
- **Evaluate Expansion Stores Fully Loaded:** Allocate central Distribution Centre COGS (`69.2%` of sales) and HQ overhead before sizing `RET-S011`/`RET-S012` store payback.

---

## How to Reproduce

```bash
pip install -r requirements.txt
python scripts/01_clean_and_gl_model.py
python scripts/02_eda_and_charts.py
python scripts/03_build_interactive_dashboard.py
python scripts/04_verify_sql.py
python scripts/05_validate_pipeline.py
```

## Scope & Limitations
- **3-Month Q1 2024 Actuals (USD):** This Kaggle dataset extract contains Q1 2024 double-entry General Ledger actuals and **does not include an annual budget table**; therefore variance analysis benchmarks Feb–Mar Actuals against the Jan 2024 Operating Baseline & Fixed-Cost Run-Rate (budgets belong to the external `DD-GLT-001` extension).
- **Synthetic Accounting Data:** Generated by `findi360` for portfolio, BI, and SQL/Python accounting practice.

## Power BI Project (`powerbi/finance_dashboard.pbip`)
- **Format:** Source-controlled `.pbip` using **PBIR** report definitions and a **TMDL** star-schema model with **Auto Date/Time disabled** (`__PBI_TimeIntelligenceEnabled = 0`).
- **2-Page Report:** **Page 1 (`Executive P&L & Cash Flow`)** features KPI cards, Month/Region/Format slicers, Revenue vs Expenses, Operating Cash Flow, and Reporting-Line P&L bars; **Page 2 (`Cost Structure & Trial Balance`)** features Cost Behaviour breakdown and Cost Centre P&L matrix.

---

## Project Architecture

```text
03-business-finance-profitability-analytics/
├── .github/workflows/ci.yml                 # Automated SQL & double-entry QA CI
├── requirements.txt                         # Python dependencies
├── raw/                                     # Original 4 Kaggle General Ledger CSVs
├── docs/
│   ├── data_dictionary.md                   # Accounting star schema & sign convention docs
│   └── index.html                           # GitHub Pages interactive dashboard
├── sql/01_finance_analysis.sql              # 8 verified Trial Balance, P&L & Cash Flow queries
├── scripts/
│   ├── 01_clean_and_gl_model.py             # Double-entry balance audit & star-schema builder
│   ├── 02_eda_and_charts.py                 # 6 client-grade 200-DPI Matplotlib/Seaborn charts
│   ├── 03_build_interactive_dashboard.py    # Mobile-responsive interactive P&L/Cash dashboard
│   ├── 04_verify_sql.py                     # SQLite verification runner
│   └── 05_validate_pipeline.py              # Zero-trust balance/nulls/PK/FK/HTML assertions
├── output/                                  # fact_journal_lines & dim_accounts/cost_centres/date
├── charts/                                  # 6 high-resolution PNG visualizations
├── powerbi/
│   ├── finance_dashboard.pbip               # 2-page Power BI Project (PBIR + TMDL)
│   ├── dax_measures.dax                     # P&L, Margin & Cash Flow DAX library
│   └── theme.json                           # Executive Teal Power BI theme
└── reports/
    ├── finance_executive_report.md          # Plain-English CFO executive summary
    └── finance_interactive_dashboard.html   # Standalone interactive browser dashboard
```
