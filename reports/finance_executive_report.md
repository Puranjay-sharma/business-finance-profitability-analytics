# Executive Business Finance, P&L Profitability & Cash Flow Report

**Prepared for:** Executive Leadership & FP&A / Finance Team (`Mizan Retail LLC`)  
**Source Dataset:** [Kaggle — General Ledger & Trial Balance Dataset (`findi360/general-ledger-trial-balance-dataset-power-bi`)](https://www.kaggle.com/datasets/findi360/general-ledger-trial-balance-dataset-power-bi)  
**Period Covered:** Q1 2024 (`January 1 – March 31, 2024`, `91` calendar days, `4,469` balanced journal lines across `1,224` journals)  
**Accounting Audit:** `SUM(Debit) = $94,162,697.02 == SUM(Credit) = $94,162,697.02` (zero-sum double-entry integrity; opening balance `RET-0000001` isolated from operating cash flows).  
**Scope Note:** Currency is **USD (`$`)**. This Kaggle General Ledger sample provides Q1 2024 actuals without a separate external budget column; therefore variance analysis benchmarks **Feb–Mar Actuals against the Jan 2024 Operating Baseline & Fixed-Cost Run-Rate** (never fabricated budget figures).

---

## Executive Summary

1. **Q1 Consolidated Revenue Hit $17,135,194.43 vs. $16,363,409.36 Expenses ($771,785.07 Net Income, 4.50% Net Margin):** Retail sales contributed **$17,047,314.50**, Cost of Sales was **$11,800,065.38** (**30.78% Gross Margin**), Cash OpEx (`Selling & Admin`) totaled **$3,633,851.21**, leaving **$1,701,277.84 EBITDA (~9.93%)** before Depreciation (`-$642,857.13`), Finance Costs (`-$210,305.25`), and Tax (`-$76,330.39`).
2. **Operating Leverage Multiplied Net Margin 5.5× in March (1.56% -> 8.53%):** While Sales Revenue surged **+46.49%** vs. January (`$4.93M -> $7.22M` during March Ramadan), **Fixed Costs stayed flat at ~$1.39M/month** (`$1,386K` Jan, `$1,385K` Feb, `$1,387K` Mar)—even absorbing **-132 bps Gross Margin compression** (`31.41% -> 30.09%`).
3. **February Cash Burn (-$1,041,332.77) Masked Behind Healthy Q1 Profit:** Excluding `$3,910,000.00` opening bank balance, operating cash dropped from **$5,190,705.65** (Jan) to **$4,149,372.88** (Feb) before recovering **+$1,392,025.07** in March to end Q1 at **$5,541,397.95** (exact match to Balance Sheet `Cash and bank`).
4. **Centralized Supply Chain Accounting (`RET-DC`) & Ramadan Batch Surge:** Stores book retail revenue and direct rent/payroll (**Hypermarkets `+$7.33M`**, **Supermarkets `+$7.12M`**, **Express `+$0.96M`** 4-wall contribution), while Inventory COGS (`-$12.44M`) sits centrally at `Distribution centre Jebel Ali` and corporate OpEx sits at HQ (`-$2.20M`). Checking `DimDate[IsRamadan]` confirms `3` Ramadan GL revenue batches averaged **\$1,516,408.47** vs. **\$1,249,808.91** on `10` non-Ramadan batches (**+21.3%**).

---

## 1. Monthly P&L Summary & Profit Margins (USD)

| Month | Sales Revenue | Total Income | COGS | Gross Margin % | Cash OpEx | Total Expenses | Net Income | Net Margin % |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Jan 2024** | \$4,930,490.93 | \$4,960,901.08 | \$3,393,703.10 | 31.17% | \$1,208,825.90 | \$4,884,334.10 | **\$76,566.98** | **1.54%** |
| **Feb 2024** | \$4,894,198.52 | \$4,923,165.89 | \$3,356,874.21 | 31.41% | \$1,207,567.86 | \$4,846,182.73 | **\$76,983.16** | **1.56%** |
| **Mar 2024** | \$7,222,625.05 | \$7,251,127.46 | \$5,049,488.07 | 30.09% | \$1,217,457.45 | \$6,632,892.53 | **\$618,234.93** | **8.53%** |
| **Q1 Total** | **\$17,047,314.50** | **\$17,135,194.43** | **\$11,800,065.38** | **30.78%** | **\$3,633,851.21** | **\$16,363,409.36** | **\$771,785.07** | **4.50%** |

---

## 2. Operating Monthly Cash Flow & Ending Cash Balance

| Month | Opening Cash | Cash Inflows | Cash Outflows | Net Operating Cash Flow | Ending Cash Balance |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Jan 2024** | \$3,910,000.00 | \$7,729,892.13 | \$6,449,186.48 | **+\$1,280,705.65** | **\$5,190,705.65** |
| **Feb 2024** | \$5,190,705.65 | \$6,730,371.80 | \$7,771,704.57 | **-\$1,041,332.77** | **\$4,149,372.88** |
| **Mar 2024** | \$4,149,372.88 | \$8,372,946.35 | \$6,980,921.28 | **+\$1,392,025.07** | **\$5,541,397.95** |

---

## 3. Scenario-Based Financial Opportunities *(Illustrative, Not Guarantees)*

> *Methodology Note: Sensitivity figures hold Q1 sales volume constant and illustrate margin mechanics rather than guaranteed P&L projections.*

1. **Protect March-Style Gross Margin During Seasonal Peaks (`-132 bps` Opportunity):** In March, Gross Margin slipped from **31.41% (Feb)** to **30.09%** during seasonal demand. Holding Gross Margin just **+50 bps (`0.50%`) higher** on `$7.22M` peak monthly sales corresponds to **~\$36,113/month** in illustrative Gross Profit retention before variable fees.
2. **Smooth Feb Supplier Working-Capital Timing (`-$1.04M` Swing):** Aligning Trade Payables (`$7.09M` at Q1 close) and pre-Ramadan inventory build (`$5.62M` Inventory) with 15-day supplier terms prevents recurring February cash troughs despite positive accounting net income.
3. **Capitalize on Low-Break-Even Fixed Cost Structure (`$1.39M/mo`):** Because store/HQ fixed costs stay nearly flat up to peak throughput, driving **+10% higher off-peak revenue** (`$4.9M` Jan/Feb baseline) at `31.2%` Gross Margin adds **~\$153K/month** in illustrative pre-tax operating contribution with minimal incremental fixed payroll.

## 4. How Business Owners & Finance Leads Should Act Monthly
- **Monthly Cash-vs-P&L Sync:** Never sign off monthly performance on Net Income alone—review operating bank flows excluding opening balances alongside `Trade payables` and `Inventory` swings.
- **Evaluate Stores on Allocated DC Cost Too:** Pair 4-Wall Store Contribution (`Hypermarket`, `Supermarket`, `Express`) with allocated wholesale COGS (`69.2%` of sales) before approving new store capex (`RET-S011` / `RET-S012`).
- **Protect Promotional Margin Floors:** Require category buyers to cap discount depth in `Fresh produce` (`11.20%`) and `Meat & poultry` (`10.23%`) when supplier unit costs rise.
