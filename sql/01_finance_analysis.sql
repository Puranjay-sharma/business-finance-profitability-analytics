-- =============================================================================
-- Business Finance, P&L Profitability & Cash Flow Analytics (SQL Verification)
-- Source: findi360 Double-Entry General Ledger (4,469 balanced journal lines)
-- =============================================================================

-- 1. Trial Balance Integrity Check (Zero-Sum Debit vs Credit)
SELECT
    COUNT(*) AS journal_lines,
    COUNT(DISTINCT journal_id) AS journals,
    ROUND(SUM(debit), 2) AS total_debit_usd,
    ROUND(SUM(credit), 2) AS total_credit_usd,
    ROUND(SUM(debit) - SUM(credit), 2) AS net_trial_balance_diff
FROM fact_journal_lines;

-- 2. Monthly Revenue vs Expenses & Profit Margins (Gross, EBITDA, Net)
WITH monthly_lines AS (
    SELECT
        d.year_month,
        MAX(d.month_name) AS month_label,
        ROUND(SUM(CASE WHEN a.reporting_line_name = 'Revenue' THEN f.signed_credit_minus_debit ELSE 0 END), 2) AS sales_revenue_usd,
        ROUND(SUM(CASE WHEN a.account_class = 'Revenue' THEN f.signed_credit_minus_debit ELSE 0 END), 2) AS total_income_usd,
        ROUND(SUM(CASE WHEN a.reporting_line_name = 'Cost of sales' THEN -f.signed_credit_minus_debit ELSE 0 END), 2) AS cogs_usd,
        ROUND(SUM(CASE WHEN a.reporting_line_name IN ('Selling and distribution expenses', 'Administrative expenses') THEN -f.signed_credit_minus_debit ELSE 0 END), 2) AS cash_opex_usd,
        ROUND(SUM(CASE WHEN a.reporting_line_name IN ('Depreciation and amortisation', 'Finance costs', 'Income tax and zakat') THEN -f.signed_credit_minus_debit ELSE 0 END), 2) AS below_ebitda_usd,
        ROUND(SUM(CASE WHEN a.account_class = 'Expense' THEN -f.signed_credit_minus_debit ELSE 0 END), 2) AS total_expenses_usd,
        ROUND(SUM(CASE WHEN a.statement = 'P&L' THEN f.signed_credit_minus_debit ELSE 0 END), 2) AS net_income_usd
    FROM fact_journal_lines f
    JOIN dim_accounts a ON f.account_code = a.account_code
    JOIN dim_date d ON f.date_key = d.date_key
    GROUP BY d.year_month
)
SELECT
    year_month,
    month_label,
    sales_revenue_usd,
    total_income_usd,
    cogs_usd,
    ROUND(sales_revenue_usd - cogs_usd, 2) AS gross_profit_usd,
    ROUND((sales_revenue_usd - cogs_usd) * 100.0 / sales_revenue_usd, 2) AS gross_margin_pct,
    cash_opex_usd,
    total_expenses_usd,
    net_income_usd,
    ROUND(net_income_usd * 100.0 / total_income_usd, 2) AS net_margin_pct
FROM monthly_lines
ORDER BY year_month;

-- 3. Operating Monthly Cash Flow & Ending Cash Balance (Excluding Opening Balances)
WITH open_bal AS (
    SELECT ROUND(SUM(f.signed_debit_minus_credit), 2) AS opening_cash
    FROM fact_journal_lines f
    JOIN dim_accounts a ON f.account_code = a.account_code
    WHERE a.reporting_line_name = 'Cash and bank' AND f.is_opening_balance = 1
),
monthly_cf AS (
    SELECT
        d.year_month,
        MAX(d.month_name) AS month_label,
        ROUND(SUM(f.debit), 2) AS cash_inflows_usd,
        ROUND(SUM(f.credit), 2) AS cash_outflows_usd,
        ROUND(SUM(f.signed_debit_minus_credit), 2) AS net_operating_cash_flow_usd
    FROM fact_journal_lines f
    JOIN dim_accounts a ON f.account_code = a.account_code
    JOIN dim_date d ON f.date_key = d.date_key
    WHERE a.reporting_line_name = 'Cash and bank' AND f.is_opening_balance = 0
    GROUP BY d.year_month
),
running_cf AS (
    SELECT
        year_month,
        month_label,
        cash_inflows_usd,
        cash_outflows_usd,
        net_operating_cash_flow_usd,
        SUM(net_operating_cash_flow_usd) OVER (ORDER BY year_month) AS cum_cf
    FROM monthly_cf
)
SELECT
    year_month,
    month_label,
    cash_inflows_usd,
    cash_outflows_usd,
    net_operating_cash_flow_usd,
    ROUND((SELECT opening_cash FROM open_bal) + cum_cf, 2) AS ending_cash_balance_usd
FROM running_cf
ORDER BY year_month;

-- 4. Fixed vs. Variable Cost Structure & Operating Leverage
SELECT
    d.year_month,
    a.cost_behaviour,
    ROUND(SUM(-f.signed_credit_minus_debit), 2) AS expense_usd,
    ROUND(SUM(-f.signed_credit_minus_debit) * 100.0 / SUM(SUM(-f.signed_credit_minus_debit)) OVER (PARTITION BY d.year_month), 2) AS share_of_month_exp_pct
FROM fact_journal_lines f
JOIN dim_accounts a ON f.account_code = a.account_code
JOIN dim_date d ON f.date_key = d.date_key
WHERE a.account_class = 'Expense'
GROUP BY d.year_month, a.cost_behaviour
ORDER BY d.year_month, expense_usd DESC;

-- 5. Store Format 4-Wall Contribution vs. Centralized Distribution Centre & HQ
SELECT
    c.cost_centre_type,
    c.store_format,
    COUNT(DISTINCT c.cost_centre_code) AS active_units,
    ROUND(SUM(CASE WHEN a.account_class = 'Revenue' THEN f.signed_credit_minus_debit ELSE 0 END), 2) AS revenue_usd,
    ROUND(SUM(CASE WHEN a.account_class = 'Expense' THEN -f.signed_credit_minus_debit ELSE 0 END), 2) AS direct_expense_usd,
    ROUND(SUM(CASE WHEN a.statement = 'P&L' THEN f.signed_credit_minus_debit ELSE 0 END), 2) AS net_contribution_usd
FROM fact_journal_lines f
JOIN dim_accounts a ON f.account_code = a.account_code
JOIN dim_cost_centres c ON f.cost_centre_code = c.cost_centre_code
WHERE a.statement = 'P&L'
GROUP BY c.cost_centre_type, c.store_format
ORDER BY net_contribution_usd DESC;

-- 6. P&L Variance Benchmark: March Actual vs. Jan Baseline by Reporting Line
WITH base AS (
    SELECT
        a.line_sort_order,
        a.reporting_line_name,
        ROUND(SUM(CASE WHEN d.year_month = '2024-01' THEN f.signed_credit_minus_debit ELSE 0 END), 2) AS jan_baseline_usd,
        ROUND(SUM(CASE WHEN d.year_month = '2024-02' THEN f.signed_credit_minus_debit ELSE 0 END), 2) AS feb_actual_usd,
        ROUND(SUM(CASE WHEN d.year_month = '2024-03' THEN f.signed_credit_minus_debit ELSE 0 END), 2) AS mar_actual_usd
    FROM fact_journal_lines f
    JOIN dim_accounts a ON f.account_code = a.account_code
    JOIN dim_date d ON f.date_key = d.date_key
    WHERE a.statement = 'P&L'
    GROUP BY a.line_sort_order, a.reporting_line_name
)
SELECT
    reporting_line_name,
    jan_baseline_usd,
    feb_actual_usd,
    mar_actual_usd,
    ROUND(mar_actual_usd - jan_baseline_usd, 2) AS mar_vs_jan_var_usd,
    ROUND((mar_actual_usd - jan_baseline_usd) * 100.0 / NULLIF(ABS(jan_baseline_usd), 0), 2) AS mar_vs_jan_var_pct
FROM base
ORDER BY line_sort_order;

-- 7. Store Sales Category Revenue Mix (Product Lines)
WITH rev_tot AS (
    SELECT SUM(f.signed_credit_minus_debit) AS tot_sales
    FROM fact_journal_lines f
    JOIN dim_accounts a ON f.account_code = a.account_code
    WHERE a.reporting_line_name = 'Revenue'
)
SELECT
    a.account_name AS sales_stream,
    ROUND(SUM(f.signed_credit_minus_debit), 2) AS revenue_usd,
    ROUND(SUM(f.signed_credit_minus_debit) * 100.0 / MAX(r.tot_sales), 2) AS share_pct
FROM fact_journal_lines f
JOIN dim_accounts a ON f.account_code = a.account_code
CROSS JOIN rev_tot r
WHERE a.reporting_line_name = 'Revenue'
GROUP BY a.account_name
ORDER BY revenue_usd DESC;

-- 8. Balance Sheet Ending Snapshot (As of 2024-03-31)
SELECT
    a.account_class,
    a.reporting_line_name,
    ROUND(SUM(f.signed_debit_minus_credit), 2) AS net_debit_balance_usd
FROM fact_journal_lines f
JOIN dim_accounts a ON f.account_code = a.account_code
WHERE a.statement = 'Balance sheet'
GROUP BY a.account_class, a.reporting_line_name
ORDER BY a.account_class, ABS(net_debit_balance_usd) DESC;
