# Methodology and scoring rules - Cricket Match Results Analysis

- Aggregate player totals by player name across all batting innings.
- Strike rate is recalculated as `sum(runs) / sum(balls faced) * 100`; Q2 includes only players with at least 50 balls faced.
- Boundary runs are `4 × fours + 6 × sixes`.
- Team win totals are counted at unique match/team level to avoid multiplying each win by the number of batsmen in the innings.
- Cricket overs are converted to balls: 3.5 overs means 3 × 6 + 5 = 23 legal balls. Economy is `runs conceded / (balls / 6)`.
- Player Performance Score (0-100) is a weighted sum of percentile ranks: runs 40%, strike rate 25%, boundary runs 25%, balls faced 10%.
- Match Impact Score for players with batting runs and bowling wickets: runs 25%, wickets 25%, strike rate 15%, lower economy 15%, boundary runs 10%, batting win rate 10%. Each component is ranked by percentile.

## Data limitations

- The source has no unique match ID. Matches are grouped by date plus the unordered pair of teams, so same-day repeat fixtures between the same teams cannot be told apart.
- Team innings totals estimated from player rows may not include extras.
- Strike rate is recalculated as total runs / total balls x 100. Q2 only includes players with at least 50 balls faced.
- A team's win is counted once per match, not once per batter. Bowling economy is recalculated from runs and legal balls using cricket overs notation.
