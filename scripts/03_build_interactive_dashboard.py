"""Build standalone mobile-responsive interactive Business Finance & P&L HTML Dashboard."""

import json
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parents[1]
OUT_DIR = PROJECT_DIR / "output"
OUT_HTML = PROJECT_DIR / "reports" / "finance_interactive_dashboard.html"
PAGES_HTML = PROJECT_DIR / "docs" / "index.html"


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
    pnl["month_label"] = pnl["month_name"] + " 2024"
    agg_pnl = (
        pnl.groupby(
            ["year_month", "month_label", "region_name", "store_format", "cost_behaviour", "reporting_line_name", "line_sort_order", "account_class"],
            as_index=False,
        )["signed_credit_minus_debit"]
        .sum()
        .rename(columns={"signed_credit_minus_debit": "amount"})
    )
    agg_pnl["amount"] = agg_pnl["amount"].round(2)

    # Monthly cash flow (excl. opening balances) by Region & Store Format for linked Cash Flow chart
    cf_raw = m[(m["reporting_line_name"] == "Cash and bank") & (~m["is_opening_balance"])].copy()
    cf_raw["month_label"] = cf_raw["month_name"] + " 2024"
    agg_cf = (
        cf_raw.groupby(["year_month", "month_label", "region_name", "store_format"], as_index=False)
        .agg(inflows=("debit", "sum"), outflows=("credit", "sum"), net_cf=("signed_debit_minus_credit", "sum"))
    )
    for col in ["inflows", "outflows", "net_cf"]:
        agg_cf[col] = agg_cf[col].round(2)

    # Cost centre unit summary (store vs HQ vs DC)
    cc_pnl = (
        pnl.groupby(["year_month", "month_label", "region_name", "store_format", "cost_centre_code", "cost_centre_name", "cost_centre_type", "account_class"], as_index=False)[
            "signed_credit_minus_debit"
        ]
        .sum()
        .rename(columns={"signed_credit_minus_debit": "amount"})
    )
    cc_pnl["amount"] = cc_pnl["amount"].round(2)

    payload = {
        "pnl": agg_pnl.to_dict(orient="records"),
        "cf": agg_cf.to_dict(orient="records"),
        "centres": cc_pnl.to_dict(orient="records"),
        "months": pnl[["year_month", "month_label"]].drop_duplicates().sort_values("year_month")["month_label"].tolist(),
        "regions": sorted(pnl["region_name"].unique().tolist()),
        "formats": sorted(pnl["store_format"].unique().tolist()),
        "behaviours": sorted(pnl["cost_behaviour"].unique().tolist()),
    }

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Business Finance, P&amp;L Profitability &amp; Cash Flow Dashboard (Q1 2024)</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.4/dist/chart.umd.min.js"></script>
  <style>
    :root {{
      --bg: #F8FAFC; --card: #FFFFFF; --border: #E2E8F0;
      --text: #0F172A; --muted: #64748B; --teal: #0F766E;
      --red: #DC2626; --blue: #1D4ED8; --amber: #D97706;
    }}
    * {{ box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
    body {{ margin: 0; padding: 24px; background: var(--bg); color: var(--text); }}
    .wrap {{ max-width: 1280px; margin: 0 auto; }}
    .header {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 16px; margin-bottom: 20px; }}
    .title h1 {{ margin: 0; font-size: 22px; font-weight: 700; }}
    .title p {{ margin: 4px 0 0; color: var(--muted); font-size: 13px; }}
    .filters {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: stretch; }}
    .filter-box {{ background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 8px 12px; min-width: 136px; }}
    .filter-box label {{ display: block; font-size: 11px; color: var(--muted); font-weight: 600; margin-bottom: 4px; text-transform: uppercase; }}
    .filter-box select {{ width: 100%; border: none; outline: none; font-size: 13px; font-weight: 600; color: var(--text); background: transparent; cursor: pointer; }}
    .reset-btn {{ background: var(--teal); color: #fff; border: none; border-radius: 8px; padding: 8px 14px; font-size: 12px; font-weight: 600; cursor: pointer; }}
    .reset-btn:hover {{ opacity: 0.92; }}
    .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 14px; margin-bottom: 20px; }}
    .kpi {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 16px 20px; }}
    .kpi .label {{ font-size: 12px; color: var(--muted); font-weight: 600; }}
    .kpi .val {{ font-size: 25px; font-weight: 700; margin-top: 6px; color: var(--text); }}
    .kpi .sub {{ font-size: 12px; color: var(--teal); margin-top: 4px; font-weight: 500; }}
    .grid {{ display: grid; grid-template-columns: repeat(12, 1fr); gap: 16px; }}
    .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 18px 20px; min-width: 0; }}
    .span-6 {{ grid-column: span 6; }}
    .span-12 {{ grid-column: span 12; }}
    @media (max-width: 960px) {{ .span-6 {{ grid-column: span 12; }} }}
    @media (max-width: 640px) {{
      body {{ padding: 14px; }}
      .title h1 {{ font-size: 18px; }}
      .filters {{ width: 100%; }}
      .filter-box {{ flex: 1 1 140px; }}
      .kpis {{ grid-template-columns: repeat(2, 1fr); }}
      .kpi .val {{ font-size: 19px; }}
      .chart-wrap {{ height: 230px; }}
    }}
    .card h3 {{ margin: 0 0 12px; font-size: 14px; font-weight: 700; color: var(--text); }}
    .chart-wrap {{ position: relative; height: 270px; }}
    .table-wrap {{ width: 100%; overflow-x: auto; -webkit-overflow-scrolling: touch; }}
    table {{ width: 100%; min-width: 560px; border-collapse: collapse; font-size: 13px; }}
    th, td {{ text-align: left; padding: 8px 10px; border-bottom: 1px solid #F1F5F9; }}
    th {{ color: var(--muted); font-size: 11px; text-transform: uppercase; font-weight: 700; }}
    td.num, th.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
    .pos {{ color: var(--teal); font-weight: 600; }}
    .neg {{ color: var(--red); font-weight: 600; }}
    .foot {{ margin-top: 16px; font-size: 12px; color: var(--muted); text-align: center; }}
  </style>
</head>
<body>
<div class="wrap">
  <div class="header">
    <div class="title">
      <h1>Business Finance, P&amp;L Profitability &amp; Cash Flow (Q1 2024)</h1>
      <p>Double-Entry General Ledger Analytics — 12 Retail Stores, Distribution Centre &amp; HQ (USD)</p>
    </div>
    <div class="filters">
      <div class="filter-box"><label for="fMonth">Month</label><select id="fMonth"><option value="ALL">All Q1 Months</option></select></div>
      <div class="filter-box"><label for="fRegion">Region</label><select id="fRegion"><option value="ALL">All Regions</option></select></div>
      <div class="filter-box"><label for="fFmt">Store Format</label><select id="fFmt"><option value="ALL">All Units</option></select></div>
      <div class="filter-box"><label for="fBeh">Cost Behaviour</label><select id="fBeh"><option value="ALL">All Classes</option></select></div>
      <button class="reset-btn" id="btnReset" type="button">Reset Filters</button>
    </div>
  </div>

  <div class="kpis">
    <div class="kpi"><div class="label">Total P&amp;L Revenue</div><div class="val" id="kRev">$0</div><div class="sub">Sales + Operating/Finance Income</div></div>
    <div class="kpi"><div class="label">Total Expenses</div><div class="val" id="kExp">$0</div><div class="sub">COGS + OpEx + Depr/Fin/Tax</div></div>
    <div class="kpi"><div class="label">Net Contribution / Income</div><div class="val" id="kNet">$0</div><div class="sub" id="kMargin">Net Margin %</div></div>
    <div class="kpi"><div class="label">Operating Net Cash Flow</div><div class="val" id="kCF">$0</div><div class="sub">Bank inflows minus outflows</div></div>
  </div>

  <div class="grid">
    <div class="card span-6">
      <h3>Monthly Revenue vs. Expenses ($M)</h3>
      <div class="chart-wrap"><canvas id="cRevExp"></canvas></div>
    </div>
    <div class="card span-6">
      <h3>Monthly Operating Cash Inflows vs. Outflows ($M)</h3>
      <div class="chart-wrap"><canvas id="cCash"></canvas></div>
    </div>
    <div class="card span-6">
      <h3>P&amp;L Impact by Reporting Line ($M)</h3>
      <div class="chart-wrap"><canvas id="cLine"></canvas></div>
    </div>
    <div class="card span-6">
      <h3>Expenses by Cost Behaviour ($M)</h3>
      <div class="chart-wrap"><canvas id="cBeh"></canvas></div>
    </div>
    <div class="card span-12">
      <h3>Cost Centre P&amp;L Breakdown (4-Wall Stores vs. DC &amp; HQ Overhead)</h3>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Code</th><th>Cost Centre</th><th>Type</th><th>Region</th><th class="num">Revenue</th><th class="num">Direct Expenses</th><th class="num">Net Contribution</th></tr></thead>
          <tbody id="tCentres"></tbody>
        </table>
      </div>
    </div>
  </div>
  <div class="foot">Source: Kaggle findi360 General Ledger &amp; Trial Balance (4,469 zero-sum balanced journal lines, Jan–Mar 2024). Note: Cash Flow chart responds to Month/Region/Format filters.</div>
</div>

<script>
const DATA = {json.dumps(payload)};
const fmtUSD = v => (v < 0 ? "-$" : "$") + Math.abs(v).toLocaleString("en-US", {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }});

const fMonth = document.getElementById("fMonth");
const fRegion = document.getElementById("fRegion");
const fFmt = document.getElementById("fFmt");
const fBeh = document.getElementById("fBeh");

DATA.months.forEach(x => fMonth.add(new Option(x, x)));
DATA.regions.forEach(x => fRegion.add(new Option(x, x)));
DATA.formats.forEach(x => fFmt.add(new Option(x, x)));
DATA.behaviours.forEach(x => fBeh.add(new Option(x, x)));

let charts = {{}};
function makeChart(id, cfg) {{
  if (charts[id]) charts[id].destroy();
  charts[id] = new Chart(document.getElementById(id), cfg);
}}

function render() {{
  const mo = fMonth.value, rg = fRegion.value, fm = fFmt.value, bh = fBeh.value;
  const rows = DATA.pnl.filter(r =>
    (mo === "ALL" || r.month_label === mo) &&
    (rg === "ALL" || r.region_name === rg) &&
    (fm === "ALL" || r.store_format === fm) &&
    (bh === "ALL" || r.cost_behaviour === bh)
  );
  const cfRows = DATA.cf.filter(r =>
    (mo === "ALL" || r.month_label === mo) &&
    (rg === "ALL" || r.region_name === rg) &&
    (fm === "ALL" || r.store_format === fm)
  );

  const totRev = rows.filter(r => r.account_class === "Revenue").reduce((a, r) => a + r.amount, 0);
  const totExp = rows.filter(r => r.account_class === "Expense").reduce((a, r) => a - r.amount, 0);
  const netInc = totRev - totExp;
  const margin = totRev ? (netInc * 100 / totRev) : 0;
  const netCF = cfRows.reduce((a, r) => a + r.net_cf, 0);

  document.getElementById("kRev").textContent = fmtUSD(totRev);
  document.getElementById("kExp").textContent = fmtUSD(totExp);
  document.getElementById("kNet").textContent = fmtUSD(netInc);
  document.getElementById("kMargin").textContent = "Net Margin: " + margin.toFixed(2) + "%";
  document.getElementById("kCF").textContent = fmtUSD(netCF);

  // Monthly Rev vs Exp
  const mRev = {{}}, mExp = {{}};
  DATA.months.forEach(m => {{ mRev[m] = 0; mExp[m] = 0; }});
  rows.forEach(r => {{
    if (r.account_class === "Revenue") mRev[r.month_label] += r.amount;
    else mExp[r.month_label] -= r.amount;
  }});
  makeChart("cRevExp", {{
    type: "bar",
    data: {{
      labels: DATA.months,
      datasets: [
        {{ label: "Revenue ($M)", data: DATA.months.map(m => +(mRev[m] / 1e6).toFixed(2)), backgroundColor: "#0F766E", borderRadius: 4 }},
        {{ label: "Expenses ($M)", data: DATA.months.map(m => +(mExp[m] / 1e6).toFixed(2)), backgroundColor: "#94A3B8", borderRadius: 4 }}
      ]
    }},
    options: {{ responsive: true, maintainAspectRatio: false, scales: {{ y: {{ beginAtZero: true }} }} }}
  }});

  // Cash Flow
  const cIn = {{}}, cOut = {{}};
  DATA.months.forEach(m => {{ cIn[m] = 0; cOut[m] = 0; }});
  cfRows.forEach(r => {{ cIn[r.month_label] += r.inflows; cOut[r.month_label] += r.outflows; }});
  makeChart("cCash", {{
    type: "bar",
    data: {{
      labels: DATA.months,
      datasets: [
        {{ label: "Inflows ($M)", data: DATA.months.map(m => +(cIn[m] / 1e6).toFixed(2)), backgroundColor: "#1D4ED8", borderRadius: 4 }},
        {{ label: "Outflows ($M)", data: DATA.months.map(m => +(cOut[m] / 1e6).toFixed(2)), backgroundColor: "#DC2626", borderRadius: 4 }}
      ]
    }},
    options: {{ responsive: true, maintainAspectRatio: false, scales: {{ y: {{ beginAtZero: true }} }} }}
  }});

  // Reporting Lines
  const lMap = {{}};
  rows.forEach(r => lMap[r.reporting_line_name] = (lMap[r.reporting_line_name] || 0) + r.amount);
  const lKeys = Object.keys(lMap).sort((a, b) => lMap[b] - lMap[a]);
  makeChart("cLine", {{
    type: "bar",
    data: {{
      labels: lKeys,
      datasets: [{{ label: "Net Impact ($M)", data: lKeys.map(k => +(lMap[k] / 1e6).toFixed(2)), backgroundColor: lKeys.map(k => lMap[k] >= 0 ? "#0F766E" : "#DC2626"), borderRadius: 4 }}]
    }},
    options: {{ indexAxis: "y", responsive: true, maintainAspectRatio: false, plugins: {{ legend: {{ display: false }} }} }}
  }});

  // Cost Behaviour
  const bMap = {{}};
  rows.filter(r => r.account_class === "Expense").forEach(r => {{
    const k = r.cost_behaviour === "Not applicable" ? "Tax / Statutory" : r.cost_behaviour;
    bMap[k] = (bMap[k] || 0) - r.amount;
  }});
  const bKeys = Object.keys(bMap).sort((a, b) => bMap[b] - bMap[a]);
  const legPos = window.innerWidth < 640 ? "bottom" : "right";
  makeChart("cBeh", {{
    type: "doughnut",
    data: {{ labels: bKeys, datasets: [{{ data: bKeys.map(k => +(bMap[k] / 1e6).toFixed(2)), backgroundColor: ["#64748B", "#1D4ED8", "#D97706", "#DC2626"] }}] }},
    options: {{ responsive: true, maintainAspectRatio: false, plugins: {{ legend: {{ position: legPos }} }} }}
  }});

  // Cost Centres Table
  const cRows = DATA.centres.filter(r =>
    (mo === "ALL" || r.month_label === mo) &&
    (rg === "ALL" || r.region_name === rg) &&
    (fm === "ALL" || r.store_format === fm)
  );
  const cAgg = {{}};
  cRows.forEach(r => {{
    if (!cAgg[r.cost_centre_code]) cAgg[r.cost_centre_code] = {{ code: r.cost_centre_code, name: r.cost_centre_name, type: r.cost_centre_type, region: r.region_name, rev: 0, exp: 0 }};
    if (r.account_class === "Revenue") cAgg[r.cost_centre_code].rev += r.amount;
    else cAgg[r.cost_centre_code].exp -= r.amount;
  }});
  const list = Object.values(cAgg).sort((a, b) => (b.rev - b.exp) - (a.rev - a.exp));
  document.getElementById("tCentres").innerHTML = list.length
    ? list.map(u => {{
        const net = u.rev - u.exp;
        const cls = net >= 0 ? "pos" : "neg";
        return `<tr><td>${{u.code}}</td><td>${{u.name}}</td><td>${{u.type}}</td><td>${{u.region}}</td><td class="num">${{fmtUSD(u.rev)}}</td><td class="num">${{fmtUSD(u.exp)}}</td><td class="num ${{cls}}">${{fmtUSD(net)}}</td></tr>`;
      }}).join("")
    : `<tr><td colspan="7" style="text-align:center;color:#64748B;padding:16px;">No cost-centre entries match the selected filters.</td></tr>`;
}}

[fMonth, fRegion, fFmt, fBeh].forEach(el => el.addEventListener("change", render));
document.getElementById("btnReset").addEventListener("click", () => {{
  fMonth.value = "ALL"; fRegion.value = "ALL"; fFmt.value = "ALL"; fBeh.value = "ALL"; render();
}});
window.addEventListener("resize", () => render());
render();
</script>
</body>
</html>
"""
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(html, encoding="utf-8")
    PAGES_HTML.parent.mkdir(parents=True, exist_ok=True)
    PAGES_HTML.write_text(html, encoding="utf-8")
    print("FINANCE_HTML_OK:", OUT_HTML, "and", PAGES_HTML)


if __name__ == "__main__":
    main()
