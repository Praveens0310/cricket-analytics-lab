"""Print a short analyst-style report from the synthetic dataset."""
from cricket_lab.dataset import generate_dataset
from cricket_lab.metrics import (batting_metrics, bowling_metrics,
                                 phase_splits, chase_trajectory)


def main():
    rows = generate_dataset(n_matches=40, seed=42)
    print(f"Synthetic dataset: {len(rows)} deliveries across 40 simulated T20 innings\n")

    print("Top batters by strike rate (min 100 balls):")
    bat = batting_metrics(rows)
    for name, m in sorted(bat.items(), key=lambda kv: -kv[1]["strike_rate"]):
        if m["balls"] >= 100:
            print(f"  {name:14s} runs={m['runs']:4d} balls={m['balls']:4d} "
                  f"avg={m['average']} SR={m['strike_rate']} boundary%={m['boundary_pct']}")

    print("\nBowlers by economy (min 100 balls):")
    bowl = bowling_metrics(rows)
    for name, m in sorted(bowl.items(), key=lambda kv: kv[1]["economy"]):
        if m["balls"] >= 100:
            print(f"  {name:14s} wkts={m['wickets']:3d} econ={m['economy']} "
                  f"balls/wicket={m['bowling_strike_rate']}")

    print("\nPhase splits:")
    for phase in ("powerplay", "middle", "death"):
        p = phase_splits(rows)[phase]
        print(f"  {phase:10s} run_rate={p['run_rate']} balls/wicket={p['balls_per_wicket']}")

    match1 = [r for r in rows if r["match_id"] == 1]
    final = match1[-1]["score_after"]
    traj = chase_trajectory(match1, target=final + 1)
    print(f"\nMatch 1 finished on {final}; win-probability-lite for a chase of "
          f"{final + 1} at balls 30/60/90/end: "
          + ", ".join(str(traj[i]["win_prob"]) for i in (29, 59, 89, len(traj) - 1)))


if __name__ == "__main__":
    main()
