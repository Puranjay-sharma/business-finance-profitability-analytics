"""Zero-trust double-entry accounting, star-schema, SQL, PBIR & interactive HTML checks."""

import json
import re
import sqlite3
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_DIR / "raw"
OUTPUT_DIR = PROJECT_DIR / "output"
SQL_FILE = PROJECT_DIR / "sql" / "01_finance_analysis.sql"
PBIR_DIR = PROJECT_DIR / "powerbi" / "finance_dashboard.Report"


def main() -> None:
    fact = pd.read_csv(OUTPUT_DIR / "fact_journal_lines.csv")
    acc = pd.read_csv(OUTPUT_DIR / "dim_accounts.csv")
    cc = pd.read_csv(OUTPUT_DIR / "dim_cost_centres.csv")
    dt = pd.read_csv(OUTPUT_DIR / "dim_date.csv")

    # 1. Zero nulls, unique PKs, valid dates & non-negative Debit/Credit
    for name, df, pk in [
        ("fact_journal_lines", fact, "journal_line_id"),
        ("dim_accounts", acc, "account_code"),
        ("dim_cost_centres", cc, "cost_centre_code"),
        ("dim_date", dt, "date_key"),
    ]:
        nulls = int(df.isna().sum().sum())
        assert nulls == 0, f"Null values found in {name}: {nulls}"
        assert df[pk].is_unique, f"Duplicate PKs in {name}.{pk}"

    parsed = pd.to_datetime(fact["date_key"], format="%Y-%m-%d", errors="coerce")
    assert parsed.notna().all() and parsed.min() == pd.Timestamp("2024-01-01") and parsed.max() == pd.Timestamp("2024-03-31")
    assert len(dt) == 91, f"Expected 91 Q1 days, got {len(dt)}"
    assert (fact["debit"] >= 0).all() and (fact["credit"] >= 0).all()

    # 2. Zero-sum double-entry parity (per journal + global vs raw)
    raw_fjl = pd.read_csv(RAW_DIR / "FactJournalLines.csv")
    assert len(fact) == len(raw_fjl)
    assert abs(fact["debit"].sum() - raw_fjl["Debit"].sum()) < 0.01
    assert abs(fact["debit"].sum() - fact["credit"].sum()) < 0.01
    assert (fact.groupby("journal_id")["debit"].sum() - fact.groupby("journal_id")["credit"].sum()).abs().max() < 1e-6

    # 3. Referential integrity across star schema
    assert set(fact["date_key"]).issubset(set(dt["date_key"]))
    assert set(fact["account_code"]).issubset(set(acc["account_code"]))
    assert set(fact["cost_centre_code"]).issubset(set(cc["cost_centre_code"]))

    # 4. Run all 8 SQL queries & verify Cash Flow == Balance Sheet Cash
    conn = sqlite3.connect(":memory:")
    for tbl, df in [("fact_journal_lines", fact), ("dim_accounts", acc), ("dim_cost_centres", cc), ("dim_date", dt)]:
        df.to_sql(tbl, conn, index=False, if_exists="replace")
    raw_sql = SQL_FILE.read_text(encoding="utf-8")
    stmts = [s.strip() for s in raw_sql.split(";") if s.strip() and not all(ln.strip().startswith("--") or not ln.strip() for ln in s.splitlines())]
    results = []
    for s in stmts:
        res = pd.read_sql_query(s, conn)
        assert len(res) > 0, "Empty SQL result"
        results.append(res)
    conn.close()

    cf_end = float(results[2].iloc[-1]["ending_cash_balance_usd"])
    bs_cash = float(results[7].loc[results[7]["reporting_line_name"] == "Cash and bank", "net_debit_balance_usd"].iloc[0])
    assert abs(cf_end - bs_cash) < 0.01, f"Cash mismatch: {cf_end} != {bs_cash}"

    # 5. Validate PBIR JSON, zero Auto Date/Time, and interactive HTML dashboard
    pbir_files = list(PBIR_DIR.rglob("*.json"))
    assert len(pbir_files) > 0, "No PBIR JSON files found"
    for f in pbir_files:
        json.loads(f.read_text(encoding="utf-8"))
    tmdl_dir = PROJECT_DIR / "powerbi" / "finance_dashboard.SemanticModel" / "definition" / "tables"
    assert not list(tmdl_dir.glob("LocalDateTable_*.tmdl"))
    assert not list(tmdl_dir.glob("DateTableTemplate_*.tmdl"))

    html_rep = (PROJECT_DIR / "reports" / "finance_interactive_dashboard.html").read_text(encoding="utf-8")
    html_docs = (PROJECT_DIR / "docs" / "index.html").read_text(encoding="utf-8")
    assert html_rep == html_docs, "docs/index.html out of sync"
    data = json.loads(re.search(r"const DATA = (\{.*?\});", html_docs).group(1))
    assert len(data["pnl"]) > 0 and len(data["cf"]) > 0

    print(f"VALIDATION_PASSED: lines={len(fact)}, debit_credit=${fact['debit'].sum():,.2f}, end_cash=${cf_end:,.2f}, sql_queries={len(stmts)}, pbir_json={len(pbir_files)}")


if __name__ == "__main__":
    main()
