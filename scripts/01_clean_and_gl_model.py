"""Audit Double-Entry General Ledger and build star-schema tables (findi360 Mizan Retail)."""

import json
import shutil
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_DIR / "raw"
OUTPUT_DIR = PROJECT_DIR / "output"
RAW_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

REQ_FILES = ["FactJournalLines.csv", "DimAccount.csv", "DimCostCentre.csv", "DimDate.csv"]


def ensure_raw_files() -> None:
    if all((RAW_DIR / f).exists() for f in REQ_FILES):
        return
    import kagglehub

    src = Path(kagglehub.dataset_download("findi360/general-ledger-trial-balance-dataset-power-bi"))
    for f in REQ_FILES:
        shutil.copy2(src / f, RAW_DIR / f)


def main() -> None:
    ensure_raw_files()

    fjl = pd.read_csv(RAW_DIR / "FactJournalLines.csv")
    acc = pd.read_csv(RAW_DIR / "DimAccount.csv")
    cc = pd.read_csv(RAW_DIR / "DimCostCentre.csv")
    dt = pd.read_csv(RAW_DIR / "DimDate.csv")

    raw_rows = int(len(fjl))
    exact_dupes = int(fjl.duplicated().sum())

    # Double-entry journal check
    j_diff = (fjl.groupby("JournalID")["Debit"].sum() - fjl.groupby("JournalID")["Credit"].sum()).abs().max()
    assert j_diff < 1e-6, f"Unbalanced journal detected: max diff = {j_diff}"

    # Clean DimCostCentre (fill corporate StoreFormat gaps cleanly so zero nulls in star schema)
    dim_cc = cc.copy()
    dim_cc["StoreFormat"] = dim_cc["StoreFormat"].fillna("Corporate / Supply Chain").astype(str).str.strip()
    dim_cc = dim_cc.rename(
        columns={
            "CostCentreCode": "cost_centre_code",
            "CostCentreName": "cost_centre_name",
            "CostCentreType": "cost_centre_type",
            "StoreFormat": "store_format",
            "RegionCode": "region_code",
            "RegionName": "region_name",
            "OpenDate": "open_date",
        }
    )
    dim_cc["is_operating_q1_2024"] = pd.to_datetime(dim_cc["open_date"]) <= pd.Timestamp("2024-03-31")
    dim_cc.to_csv(OUTPUT_DIR / "dim_cost_centres.csv", index=False)

    # Clean DimAccount
    dim_acc = acc.rename(
        columns={
            "AccountCode": "account_code",
            "AccountName": "account_name",
            "AccountClass": "account_class",
            "AccountType": "account_type",
            "NormalBalance": "normal_balance",
            "ReportingLineCode": "reporting_line_code",
            "ReportingLineName": "reporting_line_name",
            "Statement": "statement",
            "LineSortOrder": "line_sort_order",
            "CostBehaviour": "cost_behaviour",
        }
    ).copy()
    dim_acc.to_csv(OUTPUT_DIR / "dim_accounts.csv", index=False)

    # Clean DimDate (restrict to active Q1 2024 GL window or full year? keep exact posting dates 2024-01-01..2024-03-31)
    dim_date = dt.copy()
    dim_date["Date"] = pd.to_datetime(dim_date["Date"])
    dim_date = dim_date[(dim_date["Date"] >= "2024-01-01") & (dim_date["Date"] <= "2024-03-31")].copy()
    dim_date["date_key"] = dim_date["Date"].dt.strftime("%Y-%m-%d")
    dim_date = dim_date.rename(
        columns={
            "Date": "date",
            "Year": "year",
            "Quarter": "quarter",
            "MonthNumber": "month_num",
            "MonthName": "month_name",
            "PeriodKey": "period_key",
            "DayOfMonth": "day_of_month",
            "DayName": "day_name",
            "IsWeekend": "is_weekend",
            "IsMonthEnd": "is_month_end",
            "IsRamadan": "is_ramadan",
        }
    )
    dim_date["date"] = dim_date["date"].dt.strftime("%Y-%m-%d")
    dim_date["year_month"] = pd.to_datetime(dim_date["date"]).dt.to_period("M").astype(str)
    dim_date = dim_date[
        [
            "date",
            "date_key",
            "year",
            "quarter",
            "month_num",
            "month_name",
            "year_month",
            "period_key",
            "day_of_month",
            "day_name",
            "is_weekend",
            "is_month_end",
            "is_ramadan",
        ]
    ].sort_values("date_key").reset_index(drop=True)
    dim_date.to_csv(OUTPUT_DIR / "dim_date.csv", index=False)

    # Clean FactJournalLines
    fact = fjl.copy()
    fact["PostingDate"] = pd.to_datetime(fact["PostingDate"], errors="coerce")
    fact["date_key"] = fact["PostingDate"].dt.strftime("%Y-%m-%d")
    fact["ReversesJournalID"] = fact["ReversesJournalID"].fillna("No Reversal").astype(str).str.strip()
    fact["is_opening_balance"] = fact["SourceName"].eq("Opening balances")
    fact["signed_credit_minus_debit"] = (fact["Credit"] - fact["Debit"]).round(2)
    fact["signed_debit_minus_credit"] = (fact["Debit"] - fact["Credit"]).round(2)

    # Join account metadata solely for pre-computed convenience flags kept strictly consistent
    fact = fact.rename(
        columns={
            "JournalLineID": "journal_line_id",
            "JournalID": "journal_id",
            "LineNo": "line_no",
            "PostingDate": "posting_date",
            "PeriodKey": "period_key",
            "SourceCode": "source_code",
            "SourceName": "source_name",
            "AccountCode": "account_code",
            "CostCentreCode": "cost_centre_code",
            "Debit": "debit",
            "Credit": "credit",
            "Description": "description",
            "ReversesJournalID": "reverses_journal_id",
        }
    )
    fact["posting_date"] = fact["posting_date"].dt.strftime("%Y-%m-%d")
    fact = fact[
        [
            "journal_line_id",
            "journal_id",
            "line_no",
            "posting_date",
            "date_key",
            "period_key",
            "source_code",
            "source_name",
            "account_code",
            "cost_centre_code",
            "debit",
            "credit",
            "signed_credit_minus_debit",
            "signed_debit_minus_credit",
            "is_opening_balance",
            "reverses_journal_id",
            "description",
        ]
    ].sort_values("journal_line_id").reset_index(drop=True)
    fact.to_csv(OUTPUT_DIR / "fact_journal_lines.csv", index=False)

    # Summary audit
    m = fact.merge(dim_acc, on="account_code", how="left")
    pnl = m[m["statement"] == "P&L"]
    tot_rev = round(float(pnl.loc[pnl["account_class"] == "Revenue", "signed_credit_minus_debit"].sum()), 2)
    tot_exp = round(float((-pnl.loc[pnl["account_class"] == "Expense", "signed_credit_minus_debit"]).sum()), 2)
    net_inc = round(tot_rev - tot_exp, 2)
    cash = m[(m["reporting_line_name"] == "Cash and bank") & (~m["is_opening_balance"])]
    op_cf = round(float(cash["signed_debit_minus_credit"].sum()), 2)

    audit = {
        "raw_rows": raw_rows,
        "exact_dupes": exact_dupes,
        "max_journal_imbalance": float(j_diff),
        "total_debit": round(float(fact["debit"].sum()), 2),
        "total_credit": round(float(fact["credit"].sum()), 2),
        "q1_revenue_usd": tot_rev,
        "q1_expenses_usd": tot_exp,
        "q1_net_income_usd": net_inc,
        "q1_net_margin_pct": round(net_inc * 100 / tot_rev, 2),
        "q1_operating_cash_flow_usd": op_cf,
    }
    (OUTPUT_DIR / "audit_metrics.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    print("FINANCE_ETL_OK:", json.dumps(audit))


if __name__ == "__main__":
    main()
