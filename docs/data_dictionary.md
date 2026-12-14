# Data Dictionary — Business Finance & Double-Entry General Ledger Star Schema

**Source:** [Kaggle — General Ledger & Trial Balance Dataset (`findi360/general-ledger-trial-balance-dataset-power-bi`)](https://www.kaggle.com/datasets/findi360/general-ledger-trial-balance-dataset-power-bi) (`Jan 1, 2024 – Mar 31, 2024`, `4,469` zero-sum balanced double-entry journal lines, USD `$`)  
**Grain of Fact Table:** One row per General Ledger journal posting line (`journal_line_id`)

---

## 1. `fact_journal_lines` (`output/fact_journal_lines.csv`)

| Column Name | Data Type | Key | Description |
| :--- | :--- | :--- | :--- |
| `journal_line_id` | INT | PRIMARY KEY | Unique sequential journal posting line ID (`1`..`4,469`) |
| `journal_id` | VARCHAR(16) | - | Double-entry journal header (`1,224` balanced journals; `SUM(debit) == SUM(credit)`) |
| `line_no` | INT | - | Line number inside each journal entry |
| `posting_date` | DATE | - | Accounting posting date (`2024-01-01` .. `2024-03-31`) |
| `date_key` | VARCHAR(10) | FOREIGN KEY | Links to `dim_date[date_key]` |
| `period_key` | INT | - | Accounting period (`202401`, `202402`, `202403`) |
| `source_code`, `source_name` | VARCHAR | - | ERP journal source (`Sales / takings`, `Purchase invoice`, `Bank`, `Payroll`, `Opening balances`, etc.) |
| `account_code` | INT | FOREIGN KEY | Links to `dim_accounts[account_code]` |
| `cost_centre_code` | VARCHAR(16) | FOREIGN KEY | Links to `dim_cost_centres[cost_centre_code]` |
| `debit`, `credit` | DECIMAL(14,2) | - | Double-entry debit and credit amounts in USD (`$94,162,697.02` total each) |
| `signed_credit_minus_debit` | DECIMAL(14,2) | - | P&L convention (`Credit - Debit`: Revenue positive, Expense negative) |
| `signed_debit_minus_credit` | DECIMAL(14,2) | - | Asset/Cash convention (`Debit - Credit`: Bank inflows positive, outflows negative) |
| `is_opening_balance` | BOOLEAN | - | `True` for Jan 1 `RET-0000001` Opening Balance journal (separated from operating cash flow) |
| `reverses_journal_id` | VARCHAR(16) | - | Referenced original journal ID on reversal entries, or `"No Reversal"` |
| `description` | VARCHAR | - | ERP line description |

---

## 2. Dimension Tables

- **`dim_accounts` (`80` GL accounts):** `account_code` (PK), `account_name`, `account_class` (`Asset`, `Liability`, `Equity`, `Revenue`, `Expense`), `reporting_line_name`, `statement` (`P&L` vs `Balance sheet`), `line_sort_order`, `cost_behaviour` (`Variable`, `Fixed`, `Semi-variable`, `Not applicable`).
- **`dim_cost_centres` (`18` organizational units):** `cost_centre_code` (PK), `cost_centre_name`, `cost_centre_type` (`Store`, `Distribution centre`, `Head office`), `store_format` (`Hypermarket`, `Supermarket`, `Express`, `Corporate / Supply Chain`), `region_name` (`Dubai`, `Abu Dhabi`, `Sharjah`, `Supply chain`, `Head office`), `open_date`, `is_operating_q1_2024` (note `RET-S011` and `RET-S012` open in 2025).
- **`dim_date` (`91` continuous Q1 2024 calendar days):** `date`, `date_key` (PK), `year`, `quarter`, `month_num`, `month_name`, `year_month`, `period_key`, `is_weekend`, `is_month_end`, `is_ramadan`.
