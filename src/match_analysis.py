from __future__ import annotations

import pandas as pd
import numpy as np
from .common import ROOT, numeric, save_table, plot_bar, percentile, match_key, overs_to_balls


def run_match_analysis() -> tuple[dict[str, pd.DataFrame], list[str]]:
    csv_path = ROOT / "data" / "raw" / "batting_dataset.csv"
    xlsx_path = ROOT / "data" / "raw" / "match_results_dataset.xlsx"
    if not csv_path.exists() or not xlsx_path.exists():
        raise FileNotFoundError("Match section needs batting_dataset.csv and match_results_dataset.xlsx in data/raw.")

    batting = pd.read_csv(csv_path)
    batting.columns = batting.columns.str.strip()
    batting = batting.dropna(subset=["Player"]).copy()
    batting["Player"] = batting["Player"].astype(str).str.strip()
    batting = numeric(batting, ["R", "B", "4s", "6s", "SR", "Chase", "Win"])
    batting = batting.dropna(subset=["Team", "Vs", "Date", "R", "B"])
    batting["Match"] = match_key(batting)
    batting["BoundaryRuns"] = batting["4s"].fillna(0) * 4 + batting["6s"].fillna(0) * 6

    results: dict[str, pd.DataFrame] = {}
    notes: list[str] = []

    # Q1: cumulative runs across all innings.
    batsmen = batting.groupby("Player", as_index=False).agg(
        total_runs=("R", "sum"), innings=("R", "size"), balls_faced=("B", "sum"),
        fours=("4s", "sum"), sixes=("6s", "sum")
    ).sort_values("total_runs", ascending=False)
    results["Q1 Top 10 batsmen by total runs"] = save_table(batsmen.head(10), "match", "q01_top_batsmen.csv")
    plot_bar(batsmen, "Player", "total_runs", "Top 10 batsmen by total runs", "match_top_batsmen.png", top_n=10)

    # Q2: aggregate strike rate = total runs / total balls, only >= 50 balls.
    strike = batsmen.loc[batsmen["balls_faced"] >= 50].copy()
    strike["strike_rate"] = np.where(strike["balls_faced"] > 0, strike["total_runs"] / strike["balls_faced"] * 100, np.nan)
    strike = strike.sort_values("strike_rate", ascending=False)
    results["Q2 Top 10 strike rates (minimum 50 balls)"] = save_table(strike.head(10), "match", "q02_top_strike_rates.csv")

    # Q3: most fours and most sixes.
    boundary = batsmen.sort_values("fours", ascending=False).head(10).merge(
        batsmen.sort_values("sixes", ascending=False).head(10), on="Player", how="outer", suffixes=("_fours", "_sixes")
    )
    boundary = boundary.fillna(0)
    # Separate compact leader table for both categories.
    four_leaders = batsmen.sort_values("fours", ascending=False).head(10)[["Player", "fours", "total_runs"]].assign(boundary_type="Fours")
    six_leaders = batsmen.sort_values("sixes", ascending=False).head(10)[["Player", "sixes", "total_runs"]].rename(columns={"sixes": "count"}).assign(boundary_type="Sixes")
    four_leaders = four_leaders.rename(columns={"fours": "count"})
    results["Q3 Leading boundary hitters"] = save_table(pd.concat([four_leaders, six_leaders], ignore_index=True), "match", "q03_boundary_leaders.csv")

    # Q4: count each team win once per match, not once per player row.
    team_match = batting.groupby(["Match", "Team"], as_index=False).agg(win=("Win", "max"))
    wins = team_match.groupby("Team", as_index=False).agg(matches_recorded=("Match", "nunique"), matches_won=("win", "sum"))
    wins["win_rate_pct"] = np.where(wins["matches_recorded"] > 0, wins["matches_won"] / wins["matches_recorded"] * 100, 0)
    wins = wins.sort_values(["matches_won", "win_rate_pct"], ascending=False)
    results["Q4 Teams ranked by match wins"] = save_table(wins, "match", "q04_team_wins.csv")

    # Q5: one leading scorer per match, matching the two teams independent of innings.
    top_match = batting.sort_values(["Match", "R"], ascending=[True, False]).groupby("Match", as_index=False).head(1)
    top_match = top_match[["Date", "Match", "Player", "Team", "Vs", "R"]].rename(columns={"R": "runs_scored"}).sort_values(["Date", "runs_scored"], ascending=[True, False])
    results["Q5 Highest run scorer in each match"] = save_table(top_match, "match", "q05_top_scorer_each_match.csv")

    # Q6: TeamBat contains summary rows (Vs is blank) with the complete innings total.
    team_bat = pd.read_excel(xlsx_path, sheet_name="TeamBat")
    team_bat.columns = team_bat.columns.str.strip()
    team_bat = numeric(team_bat, ["Total", "Chase", "Win"])
    innings = team_bat[team_bat["Vs"].isna()].copy()
    innings = innings[innings["Chase"].isin([0, 1]) & innings["Win"].isin([0, 1])].dropna(subset=["Date", "Team", "Total"])
    chase_summary = innings.groupby("Chase", as_index=False).agg(
        innings_count=("Date", "size"), average_team_runs=("Total", "mean"),
        total_wins=("Win", "sum"), win_rate_pct=("Win", "mean")
    )
    chase_summary["situation"] = chase_summary["Chase"].map({0: "Batting first", 1: "Chasing"}).fillna("Unknown")
    chase_summary["win_rate_pct"] *= 100
    results["Q6 Batting first versus chasing"] = save_table(chase_summary[["situation", "innings_count", "average_team_runs", "total_wins", "win_rate_pct"]], "match", "q06_chase_vs_batting_first.csv")

    # Q7: bowling summaries; cricket overs are converted to balls before calculating economy.
    book = pd.ExcelFile(xlsx_path)
    if "Bowling" not in book.sheet_names:
        raise ValueError("The workbook has no 'Bowling' sheet.")
    bowling = pd.read_excel(xlsx_path, sheet_name="Bowling")
    bowling.columns = bowling.columns.str.strip()
    bowling = bowling.dropna(subset=["Bowler"]).copy()
    bowling["Bowler"] = bowling["Bowler"].astype(str).str.strip()
    for c in ["R", "W", "O", "Econ"]:
        bowling[c] = pd.to_numeric(bowling[c], errors="coerce")
    bowling["balls_bowled"] = bowling["O"].apply(overs_to_balls)
    bowling = bowling.dropna(subset=["Bowler", "R", "W", "balls_bowled"])
    bowlers = bowling.groupby("Bowler", as_index=False).agg(
        wickets=("W", "sum"), runs_conceded=("R", "sum"), balls_bowled=("balls_bowled", "sum"),
        bowling_innings=("Bowler", "size"), mean_match_economy=("Econ", "mean")
    )
    bowlers["average_economy_rate"] = np.where(bowlers["balls_bowled"] > 0, bowlers["runs_conceded"] / (bowlers["balls_bowled"] / 6), np.nan)
    bowlers = bowlers.sort_values(["wickets", "average_economy_rate"], ascending=[False, True])
    results["Q7 Top 10 bowlers by wickets"] = save_table(bowlers.head(10), "match", "q07_top_bowlers.csv")
    plot_bar(bowlers, "Bowler", "wickets", "Top bowlers by wickets", "match_top_bowlers.png", top_n=10)

    # Q8: runs through boundaries and aggregated strike rate.
    boundary_runs = batting.groupby("Player", as_index=False).agg(
        total_runs=("R", "sum"), fours=("4s", "sum"), sixes=("6s", "sum"), balls_faced=("B", "sum")
    )
    boundary_runs["runs_from_boundaries"] = boundary_runs["fours"] * 4 + boundary_runs["sixes"] * 6
    boundary_runs["strike_rate"] = np.where(boundary_runs["balls_faced"] > 0, boundary_runs["total_runs"] / boundary_runs["balls_faced"] * 100, np.nan)
    boundary_runs = boundary_runs.sort_values("runs_from_boundaries", ascending=False)
    results["Q8 Players with most boundary runs and strike rate"] = save_table(boundary_runs.head(10), "match", "q08_boundary_runs_and_strike_rate.csv")

    # Q9: weighted normalized performance score (min-max scaled to 0-100).
    perf = batting.groupby("Player", as_index=False).agg(
        runs=("R", "sum"), balls=("B", "sum"), fours=("4s", "sum"), sixes=("6s", "sum")
    )
    perf["strike_rate"] = np.where(perf["balls"] > 0, perf["runs"] / perf["balls"] * 100, 0)
    perf["boundary_runs"] = perf["fours"] * 4 + perf["sixes"] * 6
    components = {
        "runs_score": ("runs", True, 0.40), "strike_rate_score": ("strike_rate", True, 0.25),
        "boundary_score": ("boundary_runs", True, 0.25), "balls_score": ("balls", True, 0.10)
    }
    perf["performance_score"] = 0.0
    for out_col, (src, high, weight) in components.items():
        perf[out_col] = percentile(perf[src], high) * 100
        perf["performance_score"] += perf[out_col] * weight
    perf = perf.sort_values("performance_score", ascending=False)
    results["Q9 Top 20 batsmen by Player Performance Score"] = save_table(perf.head(20), "match", "q09_player_performance_score_top20.csv")

    # Q10: all-round score uses batting + bowling, inverse economy, boundaries and win rate.
    bat_ar = batting.groupby("Player", as_index=False).agg(
        runs=("R", "sum"), balls=("B", "sum"), fours=("4s", "sum"), sixes=("6s", "sum"), batting_win_rate=("Win", "mean")
    )
    bat_ar["strike_rate"] = np.where(bat_ar["balls"] > 0, bat_ar["runs"] / bat_ar["balls"] * 100, 0)
    bat_ar["boundary_runs"] = bat_ar["fours"] * 4 + bat_ar["sixes"] * 6
    bowl_ar = bowling.groupby("Bowler", as_index=False).agg(
        wickets=("W", "sum"), bowl_runs=("R", "sum"), balls_bowled=("balls_bowled", "sum")
    ).rename(columns={"Bowler": "Player"})
    bowl_ar["economy_rate"] = np.where(bowl_ar["balls_bowled"] > 0, bowl_ar["bowl_runs"] / (bowl_ar["balls_bowled"] / 6), np.nan)
    allround = bat_ar.merge(bowl_ar[["Player", "wickets", "economy_rate"]], on="Player", how="inner")
    allround = allround[(allround["runs"] > 0) & (allround["wickets"] > 0)].copy()
    score_config = [
        ("runs", True, 0.25), ("wickets", True, 0.25), ("strike_rate", True, 0.15),
        ("economy_rate", False, 0.15), ("boundary_runs", True, 0.10), ("batting_win_rate", True, 0.10)
    ]
    allround["match_impact_score"] = 0.0
    for col, hi, weight in score_config:
        allround[col + "_pct"] = percentile(allround[col], hi) * 100
        allround["match_impact_score"] += allround[col + "_pct"] * weight
    allround = allround.sort_values("match_impact_score", ascending=False)
    results["Q10 Top 10 all-rounders by Match Impact Score"] = save_table(allround.head(10), "match", "q10_all_rounders_match_impact_top10.csv")

    notes.extend([
        "Strike rate is recalculated from aggregate runs and balls faced; players must have faced at least 50 balls for Q2.",
        "For Q4, a team's win is counted once per unique match/team rather than once per player row.",
        "A match is keyed by the listed date plus the unordered pair of teams. If the source contains same-day duplicate fixtures with the same teams, the source has no match ID to distinguish them.",
        "Q6 uses the TeamBat sheet team-summary rows (where opponent is blank), which contain the recorded team total and match win flag. One non-binary Chase/Win summary row is excluded as invalid.",
        "Bowling economy is recalculated from runs conceded and legal balls after converting cricket over notation (e.g. 3.5 = 23 balls).",
        "Q9 uses percentile ranks: runs 40%, strike rate 25%, boundary runs 25%, balls faced 10%.",
        "Q10 includes players with both at least one recorded run and one wicket. Match Impact Score weights runs 25%, wickets 25%, strike rate 15%, inverse economy 15%, boundary runs 10%, and batting win rate 10%.",
    ])
    return results, notes
