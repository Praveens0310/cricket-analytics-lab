# Cricket Analytics Lab

Ball-by-ball T20 analytics in pure Python (stdlib only): player performance
metrics, phase splits and a match-situation win-probability model.

**Honest scope:** the dataset is **synthetic** — simulated with a fixed seed
(`seed=42`) from fictional players with skill ratings, documented in
`cricket_lab/dataset.py`. It is not real match data, and the win-probability
model is a deliberately simple "lite" model (resource-scaled run-rate
projection + logistic squash), not a fitted/production model. This is a
learning lab demonstrating the analytical workflow, not professional
match-strategy experience.

## What's inside

- `cricket_lab/dataset.py` — seeded simulator: 40 T20 innings, per-ball rows
  (over, phase, batter, bowler, runs, wicket, running score/wickets).
  Outcome probabilities depend on batter-vs-bowler skill edge and phase
  (powerplay / middle / death aggression).
- `cricket_lab/metrics.py`
  - **Batting:** runs, balls, dismissals, average, strike rate, boundary %
  - **Bowling:** economy, wickets, balls-per-wicket (bowling strike rate)
  - **Phase splits:** run rate and balls-per-wicket by powerplay/middle/death
  - **Win-probability-lite:** chase projection scaled by wickets in hand,
    exact 0/1 at terminal states; `chase_trajectory` gives ball-by-ball values
- `analyze.py` — prints an analyst-style report (top strike rates, best
  economies, phase splits, sample chase trajectory)
- `data/synthetic_ball_by_ball.csv` — the generated dataset, committed for
  reproducibility

## Run

```bash
python3 analyze.py
python3 -m unittest discover -s tests -v   # 7 tests, exact-value fixtures
python3 -m cricket_lab.dataset             # regenerate the CSV
```

## Analytical questions this answers

- Which batters score fastest, and how boundary-dependent are they?
- Which bowlers are cheapest, and how often do they strike?
- How do scoring and wicket rates shift across powerplay/middle/death —
  i.e. where is risk cheapest and where is it most expensive?
- Given target, score, wickets and balls left, how likely is the chase?

## Next steps with real data

Swap the simulator for a real ball-by-ball feed (e.g. Cricsheet), add
matchup splits (batter vs bowler type), venue par scores, and fit the
win-probability model (logistic regression on historical chases) instead of
the hand-set projection.
