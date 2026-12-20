import json
import re
import sys
from functools import lru_cache
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import analysis  # noqa: E402

R = analysis.analyse()
README_TOTALS = {2024: (9275.7, 10086.3, 9307.8), 2025: (9384.0, 10196.1, 9514.0), 2026: (9559.9, 10188.2, 9551.3)}


def test_row_count():
    assert R["rows"] == 2420


@pytest.mark.parametrize("year", [2024, 2025, 2026])
def test_totals_match_the_data_readme(year):
    t = R["totals"][year]
    assert (t["adopted_budget"], t["final_budget"], t["actual_spending"]) == README_TOTALS[year]


def test_ranking_total_matches_the_year():
    assert R["all_departments_2025"]["adopted_budget"] == README_TOTALS[2025][0]


def test_account_gaps_add_up_to_the_department_gap():
    f = R["fire_2025"]
    assert sum(a["gap"] for a in f["accounts"]) == pytest.approx(f["gap_adopted"], abs=0.05)


def test_two_numbers_by_hand_from_the_csv():
    df = pd.read_csv(analysis.CSV)
    row = df[(df.fiscal_year == 2025) & (df.department == "Fire") & (df.account == "Salaries Sworn")].iloc[0]
    assert R["top3_by_year"]["Salaries Sworn"][2025] == {"adopted": round(row.adopted_budget / 1e6, 1), "actual": round(row.actual_spending / 1e6, 1)}
    fire = df[(df.fiscal_year == 2025) & (df.department == "Fire")]
    assert R["fire_by_year"][2025]["actual_spending"] == round(fire.actual_spending.sum() / 1e6, 1)


def test_fire_was_over_its_adopted_budget_every_year():
    assert all(r["actual_spending"] > r["adopted_budget"] for r in R["fire_by_year"].values())


@lru_cache(maxsize=None)
def page_text(report, page):
    from pypdf import PdfReader
    return re.sub(r"\s+", " ", PdfReader(ROOT / "reports" / report).pages[page - 1].extract_text())


@pytest.mark.parametrize("quote", json.loads((ROOT / "quotes.json").read_text()), ids=lambda q: q["id"])
def test_every_quote_is_on_its_page(quote):
    if not (ROOT / "reports" / quote["report"]).exists():
        pytest.skip("run download_reports.py first")
    assert quote["text"] in page_text(quote["report"], quote["page"])
