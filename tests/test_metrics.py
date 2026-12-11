import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from cricket_lab.dataset import generate_dataset, phase_of
from cricket_lab.metrics import (batting_metrics, bowling_metrics, phase_splits,
                                 win_probability_lite, chase_trajectory)


def row(batter="A", bowler="G", runs=0, wicket=0, phase="powerplay",
        score_after=0, wickets_after=0):
    return {"match_id": 1, "over": 0, "ball": 1, "phase": phase,
            "batter": batter, "bowler": bowler, "runs": runs,
            "wicket": wicket, "score_after": score_after,
            "wickets_after": wickets_after}


class MetricsTest(unittest.TestCase):
    def test_batting_metrics_exact(self):
        rows = [row(runs=4), row(runs=6), row(runs=1), row(runs=0, wicket=1)]
        m = batting_metrics(rows)["A"]
        self.assertEqual((m["runs"], m["balls"], m["dismissals"]), (11, 4, 1))
        self.assertEqual(m["average"], 11.0)
        self.assertEqual(m["strike_rate"], 275.0)
        self.assertEqual(m["boundary_pct"], 50.0)

    def test_bowling_metrics_exact(self):
        rows = [row(runs=4), row(runs=0, wicket=1), row(runs=1),
                row(runs=0), row(runs=6), row(runs=1)]  # 12 runs, 1 wkt, 1 over
        m = bowling_metrics(rows)["G"]
        self.assertEqual(m["economy"], 12.0)
        self.assertEqual(m["bowling_strike_rate"], 6.0)

    def test_phase_splits(self):
        rows = [row(runs=6, phase="death"), row(runs=0, wicket=1, phase="death"),
                row(runs=1, phase="middle")]
        splits = phase_splits(rows)
        self.assertEqual(splits["death"]["run_rate"], 18.0)
        self.assertEqual(splits["death"]["balls_per_wicket"], 2.0)
        self.assertEqual(splits["middle"]["run_rate"], 6.0)

    def test_phase_of(self):
        self.assertEqual([phase_of(o) for o in (0, 5, 6, 14, 15, 19)],
                         ["powerplay", "powerplay", "middle", "middle", "death", "death"])

    def test_win_probability_terminals_and_monotonicity(self):
        self.assertEqual(win_probability_lite(180, 180, 3, 10), 1.0)
        self.assertEqual(win_probability_lite(180, 100, 10, 30), 0.0)
        self.assertEqual(win_probability_lite(180, 100, 3, 0), 0.0)
        # more wickets down -> lower probability, all else equal
        self.assertGreater(win_probability_lite(180, 100, 1, 60),
                           win_probability_lite(180, 100, 7, 60))
        # higher score -> higher probability
        self.assertGreater(win_probability_lite(180, 140, 3, 60),
                           win_probability_lite(180, 90, 3, 60))

    def test_dataset_reproducible_and_sane(self):
        a, b = generate_dataset(5, seed=7), generate_dataset(5, seed=7)
        self.assertEqual(a, b)  # seeded => reproducible
        for match_id in range(1, 6):
            innings = [r for r in a if r["match_id"] == match_id]
            self.assertLessEqual(len(innings), 120)
            self.assertLessEqual(innings[-1]["wickets_after"], 10)
            self.assertEqual(innings[-1]["score_after"],
                             sum(r["runs"] for r in innings))

    def test_chase_trajectory_length(self):
        rows = generate_dataset(1, seed=3)
        traj = chase_trajectory(rows, target=200)
        self.assertEqual(len(traj), len(rows))
        self.assertTrue(all(0.0 <= t["win_prob"] <= 1.0 for t in traj))


if __name__ == "__main__":
    unittest.main()
