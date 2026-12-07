"""Tests for experiment-level comparison (v25).

Pinned: pairing on shared tasks (never blending different exams), intervals
before verdicts, harness failures excluded, and the outcome/behaviour
distinction — including the two cases that make it worth having: behaviour
moves while scores do not, and scores move while behaviour does not.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agentdiff import Trajectory
from agentdiff.experiments import (
    compare_experiments,
    diff,
    load_experiment,
    harness_failures,
    summarise,
)


def run(task, agent="a", success=True, steps=("search", "read"), tokens=100,
        run_id="r1", termination=None):
    body = [{"index": i, "type": s, "name": s, "input": f"{s}()", "output": "ok",
             "tokens": tokens // (len(steps) + 1), "latency_s": 1.0}
            for i, s in enumerate(steps)]
    body.append({"index": len(body), "type": "answer", "name": "final",
                 "input": "done", "output": "done",
                 "tokens": tokens // (len(steps) + 1), "latency_s": 1.0})
    data = {
        "trace_id": f"{task}-{agent}-{run_id}", "run_id": run_id,
        "agent": {"name": agent, "model": "m"},
        "task": {"id": task, "prompt": "p"},
        "outcome": {"success": success, "answer": "done"},
        "totals": {"input_tokens": tokens, "output_tokens": tokens,
                   "cost_usd": tokens * 1e-5, "latency_s": float(len(body))},
        "steps": body,
    }
    if termination:
        data["outcome"]["termination"] = termination
    return Trajectory.from_json(data)


class TestSummarise(unittest.TestCase):
    def test_harness_failures_are_excluded_and_counted(self):
        runs = [run("t1"), run("t2", termination="infrastructure_error")]
        summary = summarise("e", runs)
        self.assertEqual(summary["runs"], 1)
        self.assertEqual(summary["excluded_harness_failures"], 1)

    def test_success_rate_carries_a_wilson_interval(self):
        summary = summarise("e", [run("t1"), run("t2", success=False)])
        self.assertEqual(summary["success_rate"], 0.5)
        low, high = summary["success_interval"]
        self.assertLess(low, 0.5)
        self.assertGreater(high, 0.5)


class TestPairing(unittest.TestCase):
    def test_no_shared_tasks_refuses_rather_than_blending(self):
        result = diff("A", [run("t1")], "B", [run("t2")])
        self.assertEqual(result["shared_tasks"], 0)
        self.assertIn("different exams", result["reason"])

    def test_unshared_tasks_are_listed_not_averaged(self):
        result = diff("A", [run("t1"), run("t2")], "B", [run("t1"), run("t3")])
        self.assertEqual(result["only_in_a"], ["t2"])
        self.assertEqual(result["only_in_b"], ["t3"])
        self.assertEqual(result["shared_tasks"], 1)

    def test_a_task_passes_only_if_every_kept_run_passed(self):
        # the pass^k reading, not the friendliest run
        left = [run("t1", run_id="r1"), run("t1", run_id="r2")]
        right = [run("t1", run_id="r1"), run("t1", run_id="r2", success=False)]
        result = diff("A", left, "B", right)
        self.assertEqual(result["success_diff"]["observed"], 1.0)


class TestUncertaintyFirst(unittest.TestCase):
    def test_a_large_gap_on_few_tasks_is_reported_as_noise(self):
        left = [run(f"t{i}") for i in range(4)]
        right = [run(f"t{i}", success=(i > 0)) for i in range(4)]
        result = diff("A", left, "B", right)
        self.assertFalse(result["success_diff"]["significant"])
        self.assertIn("noise-level", result["narrative"])

    def test_a_consistent_resource_shift_clears_its_interval(self):
        left = [run(f"t{i}", tokens=100) for i in range(8)]
        right = [run(f"t{i}", tokens=300) for i in range(8)]
        result = diff("A", left, "B", right)
        self.assertTrue(result["metric_diffs"]["tokens"]["significant"])
        self.assertGreater(result["metric_diffs"]["tokens"]["observed"], 0)


class TestBehaviourVsOutcome(unittest.TestCase):
    def test_behaviour_change_is_seen_when_scores_agree(self):
        # Same outcomes, different action sequences: the case scores miss.
        left = [run(f"t{i}", run_id=r, steps=("search", "read"))
                for i in range(3) for r in ("r1", "r2")]
        right = [run(f"t{i}", run_id=r,
                     steps=("plan", "tool_call", "tool_call", "reason"))
                 for i in range(3) for r in ("r1", "r2")]
        result = diff("A", left, "B", right)
        self.assertFalse(result["success_diff"]["significant"])
        self.assertTrue(result["similarity"]["behaviour_changed"])
        self.assertLess(result["similarity"]["cross"],
                        result["similarity"]["within"])

    def test_identical_behaviour_is_not_called_a_change(self):
        left = [run(f"t{i}", run_id=r) for i in range(3) for r in ("r1", "r2")]
        right = [run(f"t{i}", run_id=r) for i in range(3) for r in ("r1", "r2")]
        result = diff("A", left, "B", right)
        self.assertFalse(result["similarity"]["behaviour_changed"])

    def test_without_repeats_there_is_no_baseline_and_it_says_so(self):
        left = [run("t1")]
        right = [run("t1", steps=("plan", "reason"))]
        result = diff("A", left, "B", right)
        self.assertIsNone(result["similarity"]["behaviour_changed"])
        self.assertIn("no", result["similarity"]["note"][:60].lower())

    def test_scores_moving_without_behaviour_points_at_the_grader(self):
        left = [run(f"t{i}", run_id=r, success=True)
                for i in range(8) for r in ("r1", "r2")]
        right = [run(f"t{i}", run_id=r, success=False)
                 for i in range(8) for r in ("r1", "r2")]
        result = diff("A", left, "B", right)
        self.assertTrue(result["success_diff"]["significant"])
        self.assertFalse(result["similarity"]["behaviour_changed"])
        self.assertIn("grader", result["narrative"])


class TestDeterminismAndLoading(unittest.TestCase):
    def test_comparison_is_deterministic(self):
        left = [run(f"t{i}") for i in range(4)]
        right = [run(f"t{i}", tokens=200) for i in range(4)]
        one = compare_experiments([("A", left), ("B", right)])
        two = compare_experiments([("A", left), ("B", right)])
        self.assertEqual(one, two)

    def test_loader_skips_invalid_files_and_keeps_valid_ones(self):
        import tempfile, json
        with tempfile.TemporaryDirectory() as tmp:
            good = run("t1").to_dict()
            (Path(tmp) / "good.json").write_text(json.dumps(good))
            (Path(tmp) / "bad.json").write_text("{not json")
            runs = load_experiment(Path(tmp))
            self.assertEqual(len(runs), 1)


if __name__ == "__main__":
    unittest.main()


class TestHarnessFailures(unittest.TestCase):
    """The runs diff() leaves out, arm by arm, and whether its reading needs them."""

    def arms(self, tasks, b_timeouts):
        """Four runs per task; A passes every run, B passes the runs it finishes
        and its first ``b_timeouts[task]`` runs are harness failures."""
        a = [run(t, "A", run_id=f"r{i}") for t in tasks for i in range(4)]
        b = [run(t, "B", run_id=f"r{i}", success=i >= b_timeouts.get(t, 0),
                 termination="infrastructure_error" if i < b_timeouts.get(t, 0) else None)
             for t in tasks for i in range(4)]
        return a, b

    def test_nothing_left_out_says_so(self):
        a, b = self.arms(["t1", "t2"], {})
        h = diff("A", a, "B", b)["harness_failures"]
        self.assertEqual((h["a"]["excluded"], h["b"]["excluded"]), (0, 0))
        self.assertTrue(h["holds"])
        self.assertIsNone(h["p"])
        self.assertIn("nothing was left out", h["says"])

    def test_counts_per_arm_and_termination(self):
        a, b = self.arms(["t1", "t2"], {"t1": 2})
        h = diff("A", a, "B", b)["harness_failures"]
        self.assertEqual(h["b"]["excluded"], 2)
        self.assertEqual(h["b"]["of_runs"], 8)
        self.assertEqual(h["b"]["by_termination"], {"infrastructure_error": 2})
        self.assertEqual(h["tasks_more_excluded"], {"a": [], "b": ["t1"]})

    def test_one_sided_exclusions_on_many_tasks_are_flagged(self):
        tasks = [f"t{i}" for i in range(8)]
        a, b = self.arms(tasks, {t: 1 for t in tasks})
        h = diff("A", a, "B", b)["harness_failures"]
        self.assertAlmostEqual(h["p"], 2 / 2 ** 8, places=6)
        self.assertIn("may be causing them", h["says"])

    def test_a_reading_that_needs_the_excluded_runs_says_so(self):
        # Dropped, B's timeouts leave every task passing under both arms: no drop.
        # Counted as B's failures, every task fails under B: a clear drop.
        tasks = [f"t{i}" for i in range(10)]
        a, b = self.arms(tasks, {t: 1 for t in tasks})
        d = diff("A", a, "B", b)
        self.assertFalse(d["success_diff"]["significant"])
        h = d["harness_failures"]
        self.assertTrue(h["bounds"]["against_b"]["significant"])
        self.assertFalse(h["bounds"]["for_b"]["significant"])
        self.assertFalse(h["holds"])
        self.assertIn("depends on the 10 excluded", h["says"])
        self.assertIn(h["says"], d["narrative"])

    def test_a_reading_that_survives_both_ends_holds(self):
        tasks = [f"t{i}" for i in range(10)]
        a, b = self.arms(tasks, {"t0": 1})
        h = diff("A", a, "B", b)["harness_failures"]
        self.assertTrue(h["holds"])
        self.assertIn("holds whatever they were", h["says"])

    def test_tasks_with_every_run_excluded_still_count_at_the_ends(self):
        a, b = self.arms(["t1", "t2"], {"t1": 4})
        d = diff("A", a, "B", b)
        self.assertEqual(d["shared_tasks"], 1)  # t1 has nothing left under B
        h = d["harness_failures"]
        self.assertEqual(h["bounds"]["against_b"]["observed"], 0.5)
        self.assertEqual(h["excluded_on_shared_tasks"], 4)

    def test_the_primary_reading_is_untouched(self):
        tasks = [f"t{i}" for i in range(6)]
        a, b = self.arms(tasks, {"t0": 2, "t3": 1})
        d = diff("A", a, "B", b)
        kept_b = [t for t in b if t.outcome.termination is None]
        self.assertEqual(d["success_diff"], diff("A", a, "B", kept_b)["success_diff"])

    def test_direct_call_matches_the_block_in_diff(self):
        a, b = self.arms(["t1", "t2", "t3"], {"t2": 3})
        d = diff("A", a, "B", b)
        self.assertEqual(harness_failures("A", a, "B", b, d["success_diff"]["significant"]),
                         d["harness_failures"])

