"""Player-performance and match-situation metrics over ball-by-ball rows.

Rows are dicts as produced by dataset.generate_dataset (synthetic data).
All functions are pure so they can be unit-tested on hand-built fixtures.
"""
from collections import defaultdict


def batting_metrics(rows):
    """Per-batter: runs, balls, dismissals, average, strike rate, boundary %."""
    agg = defaultdict(lambda: {"runs": 0, "balls": 0, "dismissals": 0, "boundaries": 0})
    for r in rows:
        a = agg[r["batter"]]
        a["runs"] += r["runs"]
        a["balls"] += 1
        a["dismissals"] += r["wicket"]
        if r["runs"] in (4, 6):
            a["boundaries"] += 1
    out = {}
    for name, a in agg.items():
        out[name] = {
            **a,
            "average": round(a["runs"] / a["dismissals"], 2) if a["dismissals"] else None,
            "strike_rate": round(100 * a["runs"] / a["balls"], 2) if a["balls"] else 0.0,
            "boundary_pct": round(100 * a["boundaries"] / a["balls"], 2) if a["balls"] else 0.0,
        }
    return out


def bowling_metrics(rows):
    """Per-bowler: balls, runs conceded, wickets, economy, bowling strike rate."""
    agg = defaultdict(lambda: {"balls": 0, "runs": 0, "wickets": 0})
    for r in rows:
        a = agg[r["bowler"]]
        a["balls"] += 1
        a["runs"] += r["runs"]
        a["wickets"] += r["wicket"]
    out = {}
    for name, a in agg.items():
        out[name] = {
            **a,
            "economy": round(6 * a["runs"] / a["balls"], 2) if a["balls"] else 0.0,
            "bowling_strike_rate": round(a["balls"] / a["wickets"], 2) if a["wickets"] else None,
        }
    return out


def phase_splits(rows):
    """Scoring rate + wicket rate per phase (powerplay/middle/death)."""
    agg = defaultdict(lambda: {"balls": 0, "runs": 0, "wickets": 0})
    for r in rows:
        a = agg[r["phase"]]
        a["balls"] += 1
        a["runs"] += r["runs"]
        a["wickets"] += r["wicket"]
    return {
        phase: {
            **a,
            "run_rate": round(6 * a["runs"] / a["balls"], 2) if a["balls"] else 0.0,
            "balls_per_wicket": round(a["balls"] / a["wickets"], 2) if a["wickets"] else None,
        }
        for phase, a in agg.items()
    }


def win_probability_lite(target, score, wickets_down, balls_remaining,
                         base_run_rate=8.0):
    """Deliberately simple chase model ('lite' — not a fitted model).

    Projected score = current score + expected remaining runs, where the
    expected run rate is scaled down as wickets fall (fewer resources).
    Probability is a logistic squash of (projected - target); terminal
    states return exactly 0 or 1.
    """
    import math
    if score >= target:
        return 1.0
    if wickets_down >= 10 or balls_remaining <= 0:
        return 0.0
    resources = (10 - wickets_down) / 10.0
    expected_rr = base_run_rate * (0.55 + 0.45 * resources)
    projected = score + expected_rr * balls_remaining / 6.0
    return round(1.0 / (1.0 + math.exp(-(projected - target) / 12.0)), 4)


def chase_trajectory(rows, target):
    """Win-probability after every ball of an innings chasing `target`."""
    traj = []
    for i, r in enumerate(rows):
        balls_remaining = 120 - (i + 1)
        traj.append({
            "ball": i + 1,
            "score": r["score_after"],
            "wickets": r["wickets_after"],
            "win_prob": win_probability_lite(
                target, r["score_after"], r["wickets_after"], balls_remaining),
        })
    return traj
