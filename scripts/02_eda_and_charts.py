"""Generate 6 client-grade 200-DPI Business Finance, P&L & Cash Flow charts."""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

PROJECT_DIR = Path(__file__).resolve().parents[1]
OUT_DIR = PROJECT_DIR / "output"
CHART_DIR = PROJECT_DIR / "charts"
CHART_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams.update(
    {
        "figure.facecolor": "#F8FAFC",
        "axes.facecolor": "#FFFFFF",
        "axes.edgecolor": "#CBD5E1",
        "axes.labelcolor": "#0F172A",
        "text.color": "#0F172A",
        "xtick.color": "#475569",
        "ytick.color": "#475569",
        "grid.color": "#E2E8F0",
        "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"],
        "text.parse_math": False,
    }
)

TEAL = "#0F766E"
RED = "#DC2626"
BLUE = "#1D4ED8"
SLATE = "#334155"
AMBER = "#D97706"


def main() -> None:
    fact = pd.read_csv(OUT_DIR / "fact_journal_lines.csv")
    acc = pd.read_csv(OUT_DIR / "dim_accounts.csv")
    cc = pd.read_csv(OUT_DIR / "dim_cost_centres.csv")
    dt = pd.read_csv(OUT_DIR / "dim_date.csv")

    m = (
        fact.merge(acc, on="account_code", how="left")
        .merge(cc, on="cost_centre_code", how="left")
        .merge(dt[["date_key", "year_month", "month_name"]], on="date_key", how="left")
    )

    pnl = m[m["statement"] == "P&L"].copy()

    # 1. Monthly Revenue vs Total Expenses & Net Profit Margin %
    mon = (
        pnl.groupby(["year_month", "month_name"], as_index=False)
        .apply(
            lambda g: pd.Series(
                {
                    "rev": g.loc[g["account_class"] == "Revenue", "signed_credit_minus_debit"].sum(),
                    "exp": (-g.loc[g["account_class"] == "Expense", "signed_credit_minus_debit"]).sum(),
                    "net": g["signed_credit_minus_debit"].sum(),
                }
            ),
            include_groups=False,
        )
        .sort_values("year_month")
        .reset_index(drop=True)
    )
    mon["margin_pct"] = mon["net"] * 100 / mon["rev"]
    x = np.arange(len(mon))
    w = 0.34
    fig, ax1 = plt.subplots(figsize=(10.2, 5.3))
    b1 = ax1.bar(x - w / 2, mon["rev"] / 1e6, width=w, color=TEAL, label="Total Revenue ($M)")
    b2 = ax1.bar(x + w / 2, mon["exp"] / 1e6, width=w, color="#94A3B8", label="Total Expenses ($M)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(mon["month_name"] + " 2024", fontweight="bold")
    ax1.set_ylabel("USD ($ Millions)", fontweight="bold")
    ax1.set_ylim(0, mon["rev"].max() / 1e6 * 1.25)
    for b, v in zip(b1, mon["rev"] / 1e6):
        ax1.text(b.get_x() + b.get_width() / 2, v + 0.14, f"${v:.2f}M", ha="center", fontsize=9, fontweight="bold", color=TEAL)
    for b, v in zip(b2, mon["exp"] / 1e6):
        ax1.text(b.get_x() + b.get_width() / 2, v + 0.14, f"${v:.2f}M", ha="center", fontsize=9, fontweight="bold", color=SLATE)

    ax2 = ax1.twinx()
    ax2.plot(x, mon["margin_pct"], color=AMBER, marker="o", markersize=8, linewidth=2.6, label="Net Margin %", zorder=5)
    ax2.set_ylabel("Net Profit Margin (%)", fontweight="bold", color="#B45309")
    ax2.set_ylim(0, mon["margin_pct"].max() * 1.35)
    ax2.grid(False)
    for xi, mp in zip(x, mon["margin_pct"]):
        ax2.text(
            xi,
            mp + 0.65,
            f"{mp:.2f}%",
            ha="center",
            fontsize=9,
            fontweight="bold",
            color="#92400E",
            bbox=dict(boxstyle="round,pad=0.2", facecolor="#FFFBEB", edgecolor="#F59E0B", linewidth=0.8),
        )
    ax1.legend(loc="upper left", frameon=True)
    plt.title("March Ramadan Surge (+47% Rev) Multiplied Net Margin to 8.53% Over Flat Fixed Costs", fontsize=12, fontweight="bold", pad=14)
    sns.despine(ax=ax1, top=True, right=False)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "01_monthly_revenue_expenses_margins.png", dpi=200)
    plt.close(fig)

    # 2. Q1 Consolidated P&L Bridge Waterfall ($M)
    sales_rev = pnl.loc[pnl["reporting_line_name"] == "Revenue", "signed_credit_minus_debit"].sum()
    other_inc = pnl.loc[pnl["reporting_line_name"].isin(["Other operating income", "Finance income"]), "signed_credit_minus_debit"].sum()
    cogs = pnl.loc[pnl["reporting_line_name"] == "Cost of sales", "signed_credit_minus_debit"].sum()
    gp = sales_rev + cogs
    s_d = pnl.loc[pnl["reporting_line_name"] == "Selling and distribution expenses", "signed_credit_minus_debit"].sum()
    adm = pnl.loc[pnl["reporting_line_name"] == "Administrative expenses", "signed_credit_minus_debit"].sum()
    ebitda = gp + other_inc + s_d + adm
    below = pnl.loc[pnl["reporting_line_name"].isin(["Depreciation and amortisation", "Finance costs", "Income tax and zakat"]), "signed_credit_minus_debit"].sum()
    net_inc = ebitda + below

    steps = [
        ("Sales\nRevenue", sales_rev / 1e6, True),
        ("Cost of\nSales", cogs / 1e6, False),
        ("Gross\nProfit", gp / 1e6, True),
        ("Other\nIncome", other_inc / 1e6, False),
        ("Selling &\nDistrib.", s_d / 1e6, False),
        ("Admin\nOpEx", adm / 1e6, False),
        ("EBITDA", ebitda / 1e6, True),
        ("Depr/Fin/\nTax", below / 1e6, False),
        ("Net\nIncome", net_inc / 1e6, True),
    ]
    running = 0.0
    bottoms, heights, cols, lbls = [], [], [], []
    for name, val, is_total in steps:
        if is_total:
            bottoms.append(0)
            heights.append(val)
            cols.append(BLUE if name != "Net\nIncome" else TEAL)
            running = val
            lbls.append(f"${val:.2f}M")
        else:
            if val >= 0:
                bottoms.append(running)
                heights.append(val)
                cols.append("#16A34A")
                running += val
                lbls.append(f"+${val:.2f}M")
            else:
                running += val
                bottoms.append(running)
                heights.append(abs(val))
                cols.append(RED)
                lbls.append(f"-${abs(val):.2f}M")

    fig, ax = plt.subplots(figsize=(11.2, 5.3))
    bars = ax.bar([s[0] for s in steps], heights, bottom=bottoms, color=cols, width=0.62, edgecolor="#FFFFFF")
    ax.set_ylabel("Q1 2024 Consolidated USD ($ Millions)", fontweight="bold")
    ax.set_ylim(0, sales_rev / 1e6 * 1.18)
    for b, h, bt, lbl in zip(bars, heights, bottoms, lbls):
        ax.text(b.get_x() + b.get_width() / 2, bt + h + 0.32, lbl, ha="center", fontsize=8.8, fontweight="bold")
    ax.set_title("Q1 Consolidated P&L Waterfall: $17.05M Sales -> $5.25M Gross Profit (30.8%) -> $0.77M Net", fontsize=12, fontweight="bold", pad=12)
    sns.despine(top=True, right=True)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "02_q1_pnl_bridge_waterfall.png", dpi=200)
    plt.close(fig)

    # 3. Operating Monthly Cash Flow & Ending Cash Balance (excl. Opening Balance)
    open_cash = m.loc[(m["reporting_line_name"] == "Cash and bank") & (m["is_opening_balance"]), "signed_debit_minus_credit"].sum()
    cf_m = (
        m.loc[(m["reporting_line_name"] == "Cash and bank") & (~m["is_opening_balance"])]
        .groupby(["year_month", "month_name"], as_index=False)
        .agg(inflows=("debit", "sum"), outflows=("credit", "sum"), net_cf=("signed_debit_minus_credit", "sum"))
        .sort_values("year_month")
        .reset_index(drop=True)
    )
    cf_m["ending_cash"] = open_cash + cf_m["net_cf"].cumsum()
    fig, ax1 = plt.subplots(figsize=(10.2, 5.2))
    x = np.arange(len(cf_m))
    w = 0.28
    b1 = ax1.bar(x - w, cf_m["inflows"] / 1e6, width=w, color=TEAL, label="Cash Inflows ($M)")
    b2 = ax1.bar(x, cf_m["outflows"] / 1e6, width=w, color=RED, label="Cash Outflows ($M)")
    b3 = ax1.bar(x + w, cf_m["net_cf"] / 1e6, width=w, color=[BLUE if v >= 0 else "#F97316" for v in cf_m["net_cf"]], label="Net Cash Flow ($M)")
    ax1.axhline(0, color="#64748B", linewidth=1)
    ax1.set_xticks(x)
    ax1.set_xticklabels(cf_m["month_name"] + " 2024", fontweight="bold")
    ax1.set_ylabel("Monthly Cash Movement ($ Millions)", fontweight="bold")
    ax1.set_ylim(-2.2, 13.5)
    for bars_grp in [b1, b2, b3]:
        for b in bars_grp:
            v = b.get_height()
            va = "bottom" if v >= 0 else "top"
            off = 0.14 if v >= 0 else -0.18
            lbl = (f"+${v:.2f}M" if v >= 0 else f"-${abs(v):.2f}M") if bars_grp is b3 else f"${v:.2f}M"
            ax1.text(b.get_x() + b.get_width() / 2, v + off, lbl, ha="center", va=va, fontsize=8.2, fontweight="bold")

    ax2 = ax1.twinx()
    ax2.plot(x, cf_m["ending_cash"] / 1e6, color=SLATE, marker="s", markersize=7, linewidth=2.4, label="Ending Cash Balance ($M)")
    ax2.set_ylabel("Ending Bank Cash ($ Millions)", fontweight="bold", color=SLATE)
    ax2.set_ylim(-2.5, 6.5)
    ax2.grid(False)
    for xi, ec in zip(x, cf_m["ending_cash"] / 1e6):
        ax2.text(xi, ec + 0.20, f"Cash Bal: ${ec:.2f}M", ha="center", va="bottom", fontsize=8.4, fontweight="bold", bbox=dict(boxstyle="round,pad=0.18", facecolor="#FFFFFF", edgecolor="#64748B"))
    ax1.legend(loc="upper left", ncol=3, fontsize=8.5, frameon=True)
    plt.title("Monthly Operating Cash Flow: Feb -$1.04M Cash Outflow Dip Rebounded to $5.54M Cash", fontsize=11.8, fontweight="bold", pad=14)
    sns.despine(ax=ax1, top=True, right=False)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "03_monthly_operating_cash_flow.png", dpi=200)
    plt.close(fig)

    # 4. Fixed vs Variable Cost Behaviour & Revenue Scale
    beh = (
        pnl[pnl["account_class"] == "Expense"]
        .groupby(["year_month", "month_name", "cost_behaviour"], as_index=False)["signed_credit_minus_debit"]
        .sum()
    )
    beh["exp_m"] = (-beh["signed_credit_minus_debit"]) / 1e6
    piv = beh.pivot(index="year_month", columns="cost_behaviour", values="exp_m").fillna(0)
    fig, ax = plt.subplots(figsize=(9.8, 5.0))
    months_lbl = [f"{m} 2024" for m in mon["month_name"]]
    bottom = np.zeros(len(piv))
    cmap = {"Variable": "#94A3B8", "Fixed": BLUE, "Semi-variable": AMBER, "Not applicable": RED}
    for col_name in ["Variable", "Fixed", "Semi-variable", "Not applicable"]:
        if col_name in piv.columns:
            vals = piv[col_name].values
            lbl_name = "Tax / Statutory" if col_name == "Not applicable" else col_name
            ax.bar(months_lbl, vals, bottom=bottom, width=0.52, color=cmap[col_name], label=lbl_name)
            bottom += vals
    ax.set_ylabel("Monthly Expenses ($ Millions)", fontweight="bold")
    ax.set_ylim(0, bottom.max() * 1.22)
    for xi, (tot, fx) in enumerate(zip(bottom, piv["Fixed"].values)):
        ax.text(xi, tot + 0.14, f"Total: ${tot:.2f}M\n(Fixed: ${fx:.2f}M)", ha="center", fontsize=8.8, fontweight="bold")
    ax.legend(loc="upper left", frameon=True)
    ax.set_title("Operating Leverage: Fixed OpEx Held Flat (~$1.39M/mo) While March Revenue Surged +47.6%", fontsize=11.6, fontweight="bold", pad=12)
    sns.despine(top=True, right=True)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "04_cost_behaviour_operating_leverage.png", dpi=200)
    plt.close(fig)

    # 5. Store Format 4-Wall Performance & DC/HQ Cost Structure
    fmt = (
        pnl.groupby(["store_format", "account_class"], as_index=False)["signed_credit_minus_debit"]
        .sum()
        .pivot(index="store_format", columns="account_class", values="signed_credit_minus_debit")
        .fillna(0)
    )
    fmt["Revenue"] = fmt.get("Revenue", 0)
    fmt["Expense"] = -fmt.get("Expense", 0)
    fmt["Net"] = fmt["Revenue"] - fmt["Expense"]
    fmt = fmt.sort_values("Net", ascending=True)
    fig, ax = plt.subplots(figsize=(10.2, 4.9))
    cols_net = [RED if v < 0 else TEAL for v in fmt["Net"]]
    b = ax.barh(fmt.index, fmt["Net"] / 1e6, color=cols_net, height=0.55)
    ax.axvline(0, color="#334155", linewidth=1.2)
    ax.set_xlabel("Q1 Net Contribution Before/After Centralized DC COGS ($ Millions)", fontweight="bold")
    ax.set_xlim(fmt["Net"].min() / 1e6 * 1.25, fmt["Net"].max() / 1e6 * 1.25)
    for bar, v in zip(b, fmt["Net"] / 1e6):
        off = 0.25 if v >= 0 else -0.25
        ha = "left" if v >= 0 else "right"
        lbl = f"+${v:.2f}M" if v >= 0 else f"-${abs(v):.2f}M"
        ax.text(v + off, bar.get_y() + bar.get_height() / 2, lbl, va="center", ha=ha, fontsize=9.5, fontweight="bold")
    ax.set_title("Store 4-Wall Cash Margin vs. Centralized Distribution COGS & HQ Overhead", fontsize=12, fontweight="bold", pad=12)
    sns.despine(top=True, right=True)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "05_store_format_4wall_margins.png", dpi=200)
    plt.close(fig)

    # 6. P&L Variance vs Jan 2024 Operating Baseline (March Impact)
    var = (
        pnl.groupby(["line_sort_order", "reporting_line_name"], as_index=False)
        .apply(
            lambda g: pd.Series(
                {
                    "jan": g.loc[g["year_month"] == "2024-01", "signed_credit_minus_debit"].sum(),
                    "mar": g.loc[g["year_month"] == "2024-03", "signed_credit_minus_debit"].sum(),
                }
            ),
            include_groups=False,
        )
        .sort_values("line_sort_order")
    )
    var["delta_m"] = (var["mar"] - var["jan"]) / 1e6
    var = var[var["delta_m"].abs() > 0.001].sort_values("delta_m")
    fig, ax = plt.subplots(figsize=(10.5, 5.0))
    colors = [TEAL if v >= 0 else RED for v in var["delta_m"]]
    b = ax.barh(var["reporting_line_name"], var["delta_m"], color=colors, height=0.58)
    ax.axvline(0, color="#334155", linewidth=1.2)
    ax.set_xlabel("March Actual Minus January Baseline Impact on Net Profit ($ Millions)", fontweight="bold")
    ax.set_xlim(var["delta_m"].min() * 1.28, var["delta_m"].max() * 1.25)
    for bar, v in zip(b, var["delta_m"]):
        off = 0.05 if v >= 0 else -0.05
        ha = "left" if v >= 0 else "right"
        lbl = f"+${v:.2f}M" if v >= 0 else f"-${abs(v):.2f}M"
        ax.text(v + off, bar.get_y() + bar.get_height() / 2, lbl, va="center", ha=ha, fontsize=9, fontweight="bold")
    ax.set_title("March vs. Jan Baseline P&L Drivers: +$2.29M Revenue Gain vs -$1.66M COGS Growth", fontsize=12, fontweight="bold", pad=12)
    sns.despine(top=True, right=True)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "06_variance_vs_jan_baseline.png", dpi=200)
    plt.close(fig)

    print("FINANCE_CHARTS_OK: 6 charts saved in", CHART_DIR)


if __name__ == "__main__":
    main()
