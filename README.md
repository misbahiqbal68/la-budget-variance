# Explaining a gap in Los Angeles's $9 billion budget

In fiscal 2025, the Los Angeles Fire Department spent **$118.8 million (14.5%) more than its adopted budget**. This project ranks every department's gap between budget and spending, sets aside the ones that are only bookkeeping, traces the Fire gap through three years and tests five possible causes against the city's own financial reports. The result is a one-page variance memo for the city's budget director.

![One-page variance memo](output/memo.png)

## How the gap was chosen
The ten largest fiscal 2025 gaps against the adopted budget include holding accounts that always show $0 spent (the Unappropriated Balance, -$338.5M) and citywide accounts whose money moves elsewhere during the year. Fire's gap is real overspending: it finished $30.8M under its *final* budget only because the city moved money in during the year. Liability Claims had a larger gap (+$199.2M) but is driven by lawsuits, so it was left aside.

## What drives it
Three accounts explain $102.8M, or 87% of the gap:

| Account | FY 2024 adopted / spent | FY 2025 adopted / spent | FY 2026 adopted / spent |
|---|---|---|---|
| Salaries Sworn | $494.0M / $471.5M | $473.2M / $518.7M | $524.9M / $543.5M |
| Contractual Services | $13.4M / $53.1M | $17.4M / $54.3M | $14.8M / $63.0M |
| Overtime Sworn | $6.5M / $7.6M | $4.5M / $24.8M | $6.5M / $25.0M |

## Causes tested
| Cause | What it predicts | Result |
|---|---|---|
| One-time event (January 2025 wildfires) | Overtime jumps, then falls back | **Only partly.** Sworn overtime stayed at $25M in 2026 |
| New sworn labor agreement | Salaries rise, in Police too | **Fits.** Named in the city's February 2025 report |
| Budget set low | Budget falls while spending doesn't | **Fits.** Sworn salaries cut 4% while spending rose 10% |
| Known cost budgeted elsewhere | Same account over every year | **Fits.** Ambulance program payments are funded from a citywide reserve |
| Spending moved between years | Over one year, under the next | **Ruled out.** Fire was over in all three years |

About $16M of the gap sits in smaller accounts and isn't explained here.

## How it was checked
14 tests check that:
- the row count and every year's totals match the data's README
- the account gaps add up to the department gap
- two figures match the CSV when recalculated by hand
- every quotation in the memo appears word for word on the cited page of the city's reports

## Limits
- The city's reports compare spending with the budget as it stood on each report's date, so their figures differ from the gaps here. They're used for causes, not amounts.
- FEMA reimbursement for wildfire costs isn't in this data, so the net cost of the fires isn't known.
- The memo's headline, evidence and recommendation are drafts for the analyst to put in their own words.

## Run it
Needs Python 3.11 or later.
```
pip install pandas matplotlib pypdf pytest
python download_reports.py   # the city's four reports, about 28 MB, checked against checksums
python analysis.py
python make_memo.py          # writes output/memo.html; print it to PDF
pytest
```

## Credits
Built for the Handshake mission *Explain the Gaps in a $9 Billion Budget*.
- **Data:** Los Angeles City Controller, *City Budget and Expenditures* (General Fund, fiscal 2024 to 2026), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), as prepared for the mission.
- **Reports:** City Administrative Officer, Financial Status Reports.

Built with help from Claude Code.
