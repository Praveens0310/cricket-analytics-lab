"""Seeded SYNTHETIC ball-by-ball T20 dataset generator.

The data is simulated with fixed random seed and per-player skill ratings —
it is NOT real match data and must never be presented as such. It exists so
the analytics (player metrics, phase splits, win-probability-lite) can be
developed and tested reproducibly.
"""
import csv
import random

# (name, batting_skill 0-1, bowling_skill 0-1) — fictional players
PLAYERS = [
    ("A. Opener", 0.82, 0.30), ("B. Anchor", 0.78, 0.25),
    ("C. Finisher", 0.80, 0.35), ("D. Allrounder", 0.70, 0.72),
    ("E. Keeper", 0.72, 0.10), ("F. Spinner", 0.45, 0.80),
    ("G. Pacer", 0.35, 0.82), ("H. Seamer", 0.40, 0.75),
    ("I. Tailender", 0.30, 0.55), ("J. Parttimer", 0.55, 0.50),
    ("K. Youngster", 0.65, 0.45),
]
BOWLERS = [p for p in PLAYERS if p[2] >= 0.45]


def _ball_outcome(rng, bat_skill, bowl_skill, phase):
    """Return (runs_off_bat, is_wicket). Phase: 'powerplay'|'middle'|'death'."""
    edge = bat_skill - bowl_skill
    aggression = {"powerplay": 0.06, "middle": 0.0, "death": 0.10}[phase]
    p_wicket = max(0.015, 0.055 - 0.05 * edge + aggression * 0.4)
    if rng.random() < p_wicket:
        return 0, True
    weights = {
        0: 0.40 - 0.08 * edge - aggression,
        1: 0.38,
        2: 0.07 + 0.02 * edge,
        3: 0.01,
        4: 0.08 + 0.06 * edge + aggression * 0.7,
        6: 0.035 + 0.04 * edge + aggression * 0.8,
    }
    runs = rng.choices(list(weights), weights=list(weights.values()))[0]
    return runs, False


def phase_of(over):
    if over < 6:
        return "powerplay"
    if over < 15:
        return "middle"
    return "death"


def generate_match(rng, match_id):
    """Simulate one T20 innings (120 balls max, 10 wickets). Returns rows."""
    rows = []
    batting_order = PLAYERS[:]
    striker, non_striker, next_in = 0, 1, 2
    wickets = score = 0
    for ball_no in range(120):
        if wickets >= 10:
            break
        over, ball_in_over = divmod(ball_no, 6)
        phase = phase_of(over)
        bowler = BOWLERS[over % len(BOWLERS)]
        batter = batting_order[striker]
        runs, wicket = _ball_outcome(rng, batter[1], bowler[2], phase)
        score += runs
        rows.append({
            "match_id": match_id, "over": over, "ball": ball_in_over + 1,
            "phase": phase, "batter": batter[0], "bowler": bowler[0],
            "runs": runs, "wicket": int(wicket),
            "score_after": score, "wickets_after": wickets + int(wicket),
        })
        if wicket:
            wickets += 1
            if wickets >= 10 or next_in >= len(batting_order):
                break
            striker, next_in = next_in, next_in + 1
        elif runs % 2 == 1:
            striker, non_striker = non_striker, striker
        if ball_in_over == 5:
            striker, non_striker = non_striker, striker
    return rows


def generate_dataset(n_matches=40, seed=42):
    rng = random.Random(seed)
    rows = []
    for m in range(1, n_matches + 1):
        rows.extend(generate_match(rng, m))
    return rows


def write_csv(rows, path):
    with open(path, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    data = generate_dataset()
    write_csv(data, "data/synthetic_ball_by_ball.csv")
    print(f"wrote {len(data)} synthetic deliveries")
