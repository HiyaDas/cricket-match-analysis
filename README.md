# Cricket Match Results Analysis

Exploratory data analysis of T20 cricket match data: batting, team results and bowling. It answers 10 questions using player totals, strike rates, boundary analysis, team win counts and two custom scores (Player Performance Score and Match Impact Score).

## Questions answered

1. Top 10 batsmen by total runs
2. Top 10 strike rates (minimum 50 balls)
3. Leading boundary hitters
4. Teams ranked by match wins
5. Highest run scorer in each match
6. Batting first versus chasing
7. Top 10 bowlers by wickets
8. Players with most boundary runs and strike rate
9. Top 20 batsmen by Player Performance Score
10. Top 10 all-rounders by Match Impact Score

## Dataset

`data/raw/match_results_dataset.xlsx` (sheets `Batting`, `TeamBat`, `Bowling`) and `data/raw/batting_dataset.csv`, both supplied for the lab by the student.

## Folder structure

```text
.
├── data/
│   ├── raw/batting_dataset.csv
│   └── raw/match_results_dataset.xlsx
├── notebooks/match_walkthrough.ipynb
├── reports/
│   ├── analysis_summary.md     # question-wise result previews
│   └── methodology.md          # formulas, score weights, assumptions
├── results/
│   ├── match/                  # Q1-Q10 answer tables (CSV)
│   └── figures/                # PNG charts
├── src/
│   ├── common.py               # shared helper functions
│   └── match_analysis.py       # the analysis
├── tests/test_helpers.py
├── run_analysis.py
├── run.bat
└── requirements.txt
```

## How to run

**Windows, easiest:** double-click `run.bat`. It creates a virtual environment, installs packages and runs the analysis.

**Windows PowerShell, step by step:**

```powershell
# 1. Create and activate a virtual environment
py -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install packages
python -m pip install -r requirements.txt

# 3. Run the analysis
python run_analysis.py
```

On macOS or Linux, activate the environment with `source .venv/bin/activate` and use `python3`.

Run the tests with `python -m unittest discover tests`.

## Outputs

- `reports/analysis_summary.md`: the first rows of each answer table, plus methodology notes.
- `results/match/`: full answer tables as CSV files (open them in Excel).
- `results/figures/`: charts (`match_top_batsmen.png`, `match_top_bowlers.png`).

## Assumptions and limitations

- The source has no unique match ID. Matches are grouped by date plus the unordered pair of teams, so same-day repeat fixtures between the same teams cannot be told apart.
- Team innings totals estimated from player rows may not include extras.
- Strike rate is recalculated as total runs / total balls x 100. Q2 only includes players with at least 50 balls faced.
- A team's win is counted once per match, not once per batter. Bowling economy is recalculated from runs and legal balls using cricket overs notation.

Full scoring rules are in [`reports/methodology.md`](reports/methodology.md).
