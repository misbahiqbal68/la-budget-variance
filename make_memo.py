"""Build the one-page variance memo (output/memo.html) from results.json, quotes.json and memo_text.json."""
import base64
import html
import json
from pathlib import Path

ROOT = Path(__file__).parent
e = html.escape


def main():
    r = json.loads((ROOT / "output" / "results.json").read_text())
    q = {x["id"]: x for x in json.loads((ROOT / "quotes.json").read_text())}
    t = json.loads((ROOT / "memo_text.json").read_text(encoding="utf-8"))
    f, years = r["fire_2025"], r["top3_by_year"]
    img = base64.b64encode((ROOT / "output" / "fire_chart.png").read_bytes()).decode()

    rows = "".join(
        f"<tr><td>{e(a)}</td>" + "".join(f"<td>${years[a][str(y)]['adopted']:,.1f}M</td><td>${years[a][str(y)]['actual']:,.1f}M</td>" for y in (2024, 2025, 2026)) + "</tr>"
        for a in f["top3"])
    causes = "".join(f"<li><b>{e(c['cause'])}.</b> {e(c['verdict'])}.</li>" for c in r["causes"])
    cite = lambda k: f"&ldquo;{e(q[k]['text'])}&rdquo; <small>({e(q[k]['title'])}, {e(q[k]['date'])}, p.&nbsp;{q[k]['page']})</small>"

    body = f"""
<table class="head"><tr><td>To</td><td>{e(t['to'])}</td></tr><tr><td>From</td><td>{e(t['from'])}</td></tr>
<tr><td>Date</td><td>{e(t['date'])}</td></tr><tr><td>Subject</td><td>Fire Department General Fund variance, fiscal year 2025</td></tr></table>
<p class="headline">{e(t['headline'])}</p>
<div class="cols"><div>
<h2>Evidence</h2><ul>{''.join(f'<li>{e(x)}</li>' for x in t['evidence'])}</ul>
<h2>Three years</h2><p>{e(t['trend'])}</p>
</div><div><img src="data:image/png;base64,{img}" alt="Fire Department adopted budget and actual spending, fiscal 2024 to 2026"></div></div>
<table class="num"><tr><th>Account</th><th colspan="2">FY 2024</th><th colspan="2">FY 2025</th><th colspan="2">FY 2026</th></tr>
<tr><th></th><th>Adopted</th><th>Spent</th><th>Adopted</th><th>Spent</th><th>Adopted</th><th>Spent</th></tr>{rows}</table>
<h2>Causes tested</h2><ul class="small">{causes}</ul>
<h2>What the city's reports say</h2><ul class="small"><li>{cite('labor_and_wildfire')}</li><li>{cite('gemt_budgeted_elsewhere')}</li></ul>
<h2>Recommendation</h2><p class="rec">{e(t['recommendation'])}</p>
<p class="small"><b>Follow up:</b> {e(t['follow_up'])}</p>
<p class="src">Sources: Los Angeles City Controller, City Budget and Expenditures (General Fund, FY 2024-2026, CC BY 4.0); City Administrative Officer,
Financial Status Reports of February 28 and May 30, 2025. The reports measure against the budget on their own dates, so their figures differ from the gaps above.
Analysis: github.com/misbahiqbal68/la-budget-variance</p>"""
    page = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Fire Department variance memo</title><style>
@page {{ size: letter; margin: 0.5in; }}
body {{ font: 9.6pt/1.33 Arial, sans-serif; color: #191919; }}
.head td {{ padding: 0 10px 0 0; font-size: 9pt; }} .head td:first-child {{ font-weight: bold; color: #666; }}
.headline {{ font: bold 12pt/1.3 Georgia, serif; border-left: 3px solid #191919; background: #f4f4f2; padding: 6px 10px; margin: 8px 0 4px; }}
h2 {{ font-size: 9pt; text-transform: uppercase; letter-spacing: .05em; color: #444; margin: 8px 0 2px; }}
ul {{ margin: 2px 0; padding-left: 16px; }} li {{ margin: 1px 0; }} p {{ margin: 3px 0; }}
.cols {{ display: flex; gap: 14px; align-items: flex-start; }} .cols > div:first-child {{ flex: 1.15; }} .cols > div:last-child {{ flex: 1; }} img {{ width: 100%; }}
.num {{ border-collapse: collapse; font-size: 8.6pt; margin: 6px 0 2px; width: 100%; }} .num th, .num td {{ border-bottom: 1px solid #ddd; padding: 2px 6px; text-align: right; }}
.num td:first-child, .num th:first-child {{ text-align: left; }} .num th[colspan] {{ text-align: center; }} .small {{ font-size: 8.8pt; }} small {{ color: #666; }}
.rec {{ font-weight: bold; }} .src {{ font-size: 7.6pt; color: #666; margin-top: 8px; }}
</style></head><body>{body}</body></html>"""
    (ROOT / "output" / "memo.html").write_text(page, encoding="utf-8")
    print("Wrote output/memo.html")


if __name__ == "__main__":
    main()
