"""Variance analysis of the Los Angeles General Fund, fiscal years 2024 to 2026.

Ranks department gaps for fiscal 2025, breaks the Fire Department's gap into accounts,
traces it over three years and tests five possible causes against the records.
Writes output/results.json and output/fire_chart.png.
"""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent
CSV = ROOT / "data" / "la_general_fund_budget_vs_actual_2024_2026.csv"
YEAR, DEPT = 2025, "Fire"
AMOUNTS = ["adopted_budget", "final_budget", "actual_spending"]
M = 1e6


def load():
    return pd.read_csv(CSV)


def totals(df):
    return {int(y): {k: round(v / M, 1) for k, v in r.items()} for y, r in df.groupby("fiscal_year")[AMOUNTS].sum().iterrows()}


def kind_of_gap(row):
    if row.actual_spending == 0 and row.adopted_budget > 0:
        return "holding account, $0 spent"
    return "spending above plan" if row.gap_adopted > 0 else "spending below plan"


def ranking(df, year=YEAR, n=15):
    g = df[df.fiscal_year == year].groupby("department")[AMOUNTS].sum()
    g["gap_adopted"] = g.actual_spending - g.adopted_budget
    g["gap_final"] = g.actual_spending - g.final_budget
    g["pct_adopted"] = 100 * g.gap_adopted / g.adopted_budget
    g["pct_final"] = 100 * g.gap_final / g.final_budget
    g["added_during_year"] = g.final_budget - g.adopted_budget
    g["kind"] = g.apply(kind_of_gap, axis=1)
    top = g.reindex(g.gap_adopted.abs().sort_values(ascending=False).index).head(n)
    rows = [{"department": d, **{k: (round(v / M, 2) if k not in ("pct_adopted", "pct_final", "kind") else (v if k == "kind" else round(v, 1)))
                                 for k, v in r.items()}} for d, r in top.iterrows()]
    return rows, {k: round(g[k].sum() / M, 1) for k in AMOUNTS + ["gap_adopted", "gap_final"]}


def accounts(df, year=YEAR, dept=DEPT):
    a = df[(df.fiscal_year == year) & (df.department == dept)].copy()
    a["gap"] = a.actual_spending - a.adopted_budget
    return a.sort_values("gap", key=abs, ascending=False)


def trace(df, names, dept=DEPT):
    f = df[(df.department == dept) & (df.account.isin(names))]
    out = {}
    for name in names:
        r = f[f.account == name].set_index("fiscal_year")
        out[name] = {int(y): {"adopted": round(r.loc[y, "adopted_budget"] / M, 1), "actual": round(r.loc[y, "actual_spending"] / M, 1)} for y in r.index}
    return out


def dept_by_year(df, dept):
    g = df[df.department == dept].groupby("fiscal_year")[AMOUNTS].sum() / M
    return {int(y): {k: round(v, 1) for k, v in r.items()} for y, r in g.iterrows()}


def salary_group(df, dept):
    s = df[(df.department == dept) & (df.account_group == "Salaries And Benefits")].groupby("fiscal_year")[["adopted_budget", "actual_spending"]].sum() / M
    return {int(y): {"adopted": round(r.adopted_budget, 1), "actual": round(r.actual_spending, 1)} for y, r in s.iterrows()}


def causes(t, fire_years, police_sal, fire_sal):
    ot, sal, con = t["Overtime Sworn"], t["Salaries Sworn"], t["Contractual Services"]
    return [
        {"cause": "One-time event: the January 2025 windstorm and wildfires",
         "prediction": "Overtime jumps in 2025 and falls back in 2026",
         "found": f"Sworn overtime went from ${ot[2024]['actual']}M (2024) to ${ot[2025]['actual']}M (2025) and stayed at ${ot[2026]['actual']}M (2026)",
         "verdict": "Explains part of 2025 only; the overtime didn't fade"},
        {"cause": "Pay rates rose: new sworn labor agreement",
         "prediction": "Salary accounts rise at the same time, in Police too",
         "found": f"Fire salaries and benefits spent ${fire_sal[2025]['actual']}M against ${fire_sal[2025]['adopted']}M adopted; Police spent ${police_sal[2025]['actual']}M against ${police_sal[2025]['adopted']}M",
         "verdict": "Fits, and the city's reports name it"},
        {"cause": "Budget set low",
         "prediction": "The adopted budget falls while spending doesn't",
         "found": f"Sworn salaries' adopted budget was cut from ${sal[2024]['adopted']}M to ${sal[2025]['adopted']}M while spending rose from ${sal[2024]['actual']}M to ${sal[2025]['actual']}M",
         "verdict": "Fits; the city restored it to ${}M in 2026, and spending still beat it".format(sal[2026]['adopted'])},
        {"cause": "Known cost budgeted elsewhere: ambulance program payments",
         "prediction": "Contractual Services is over every year by a similar amount",
         "found": "Contractual Services spent " + ", ".join(f"${con[y]['actual']}M vs ${con[y]['adopted']}M ({y})" for y in (2024, 2025, 2026)),
         "verdict": "Fits; the reports fund these payments from a citywide reserve, not Fire's budget"},
        {"cause": "Spending moved between years",
         "prediction": "A year over budget next to a year under it",
         "found": "Fire spent more than adopted in all three years: " + ", ".join(f"{y} +${round(r['actual_spending'] - r['adopted_budget'], 1)}M" for y, r in fire_years.items()),
         "verdict": "Ruled out"},
    ]


def chart(fire_years, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    years = list(fire_years)
    adopted = [fire_years[y]["adopted_budget"] for y in years]
    actual = [fire_years[y]["actual_spending"] for y in years]
    blue, orange, ink, ink2 = "#257de0", "#f47230", "#191919", "#666666"
    fig, ax = plt.subplots(figsize=(5.2, 2.3), dpi=200)
    w = 0.36
    xs = range(len(years))
    for i, (a, s) in enumerate(zip(adopted, actual)):
        ax.bar(i - w / 2 - 0.01, a, w, color=blue, label="Adopted budget" if i == 0 else None)
        ax.bar(i + w / 2 + 0.01, s, w, color=orange, label="Actual spending" if i == 0 else None)
        ax.text(i - w / 2 - 0.01, a + 12, f"${a:,.0f}M", ha="center", va="bottom", fontsize=7, color=ink)
        ax.text(i + w / 2 + 0.01, s + 12, f"${s:,.0f}M", ha="center", va="bottom", fontsize=7, color=ink)
    ax.set_xticks(list(xs), [f"FY {y}" for y in years], fontsize=8, color=ink)
    ax.set_ylim(0, max(actual) * 1.18)
    ax.yaxis.set_visible(False)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color("#cccccc")
    ax.tick_params(axis="x", length=0)
    ax.legend(frameon=False, fontsize=7.5, loc="upper left", ncol=2, labelcolor=ink2, bbox_to_anchor=(0, 1.12))
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def analyse():
    df = load()
    rank, all_depts = ranking(df)
    acc = accounts(df)
    top3 = acc.account.head(3).tolist()
    t = trace(df, top3)
    fire_years = dept_by_year(df, DEPT)
    gap = acc.gap.sum() / M
    return {
        "rows": len(df),
        "totals": totals(df),
        "ranking_2025": rank,
        "all_departments_2025": all_depts,
        "fire_2025": {
            "gap_adopted": round(gap, 2),
            "gap_pct": round(100 * acc.gap.sum() / acc.adopted_budget.sum(), 1),
            "gap_final": round((acc.actual_spending.sum() - acc.final_budget.sum()) / M, 2),
            "accounts": [{"account": r.account, "group": r.account_group, "adopted": round(r.adopted_budget / M, 2),
                          "final": round(r.final_budget / M, 2), "actual": round(r.actual_spending / M, 2), "gap": round(r.gap / M, 2)}
                         for r in acc.itertuples()],
            "top3": top3,
            "top3_gap": round(acc.gap.head(3).sum() / M, 2),
            "top3_share_pct": round(100 * acc.gap.head(3).sum() / acc.gap.sum(), 1),
            "rest_gap": round((acc.gap.sum() - acc.gap.head(3).sum()) / M, 2),
        },
        "fire_by_year": fire_years,
        "top3_by_year": t,
        "causes": causes(t, fire_years, salary_group(df, "Police"), salary_group(df, DEPT)),
    }


def main():
    r = analyse()
    out = ROOT / "output"
    out.mkdir(exist_ok=True)
    (out / "results.json").write_text(json.dumps(r, indent=2))
    chart(r["fire_by_year"], out / "fire_chart.png")
    f = r["fire_2025"]
    print(f"{r['rows']} rows; totals {r['totals']}")
    print(f"Fire FY2025: ${f['gap_adopted']}M over adopted ({f['gap_pct']}%), ${f['gap_final']}M against final; "
          f"top 3 accounts {f['top3']} explain ${f['top3_gap']}M ({f['top3_share_pct']}%)")
    for c in r["causes"]:
        print(f"- {c['cause']}: {c['verdict']}")


if __name__ == "__main__":
    main()
