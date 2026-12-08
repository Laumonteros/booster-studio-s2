from contextlib import redirect_stderr, redirect_stdout
import gzip
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import analyze_yyc_goals
from scripts.analyze_yyc_goals import CATEGORIES, LOSS_TYPES, Match, Touch, classify, render, restart_loss


class GoalOriginTest(unittest.TestCase):
    def test_cli_uses_recording_clock_and_rejects_missing_or_nonfinite_offset(self):
        batch = Path("candidate-vs-yyc")
        argv = ["analyze_yyc_goals.py", str(batch)]
        stderr = StringIO()
        with patch.object(analyze_yyc_goals, "render") as run, redirect_stderr(stderr):
            for flags in ([], ["--wall-offset", "nan"]):
                with self.subTest(flags=flags), patch("sys.argv", argv + flags):
                    with self.assertRaises(SystemExit) as raised:
                        analyze_yyc_goals.main()
                    self.assertEqual(raised.exception.code, 2)
            run.assert_not_called()
            with patch("sys.argv", argv + ["--wall-offset", "1700000000.25"]):
                analyze_yyc_goals.main()
            run.assert_called_once_with(batch.resolve(), 1700000000.25, "candidate")
        self.assertIn("--wall-offset", stderr.getvalue())

    def test_confirmed_restart_takes_precedence_up_to_ten_seconds(self):
        touches = [Touch(12, 0, 2, (4, 0)), Touch(13, 1, 2, (3, 0))]
        category, evidence = classify(1, 20, (10, 0, "throwIn"), touches, None)
        self.assertEqual(category, CATEGORIES[0])
        self.assertIn("de main", evidence)
        self.assertEqual(classify(1, 20.1, (10, 0, "throwIn"), touches, None)[0], CATEGORIES[1])

    def test_counter_requires_both_contacts_in_the_same_half_and_no_recovery(self):
        other_half = Touch(12, 1, 2, (-3, 0))
        turnover = Touch(13, 0, 2, (-2, 0))
        self.assertEqual(classify(0, 20, None, [other_half, turnover], None)[0], CATEGORIES[1])
        self.assertEqual(classify(0, 23, None, [other_half, turnover], None)[0], CATEGORIES[3])
        midfield = Touch(13, 0, 2, (1, 0))
        self.assertEqual(classify(0, 20, None, [other_half, midfield], None)[0], CATEGORIES[3])
        recovery = Touch(18, 1, 2, (4, 0))
        self.assertEqual(classify(0, 20, None, [other_half, turnover, recovery], None)[0], CATEGORIES[3])

    def test_keeper_needs_late_touch_near_goal_or_measured_proximity(self):
        self.assertEqual(classify(1, 5, None, [Touch(4, 0, 1, (-6, 0))], None)[0], CATEGORIES[2])
        self.assertEqual(classify(1, 5, None, [Touch(4, 0, 1, None)], None)[0], CATEGORIES[3])
        self.assertEqual(classify(0, 5, None, [], 0.65)[0], CATEGORIES[2])
        self.assertEqual(classify(0, 5, None, [], 0.66)[0], CATEGORIES[3])
        self.assertEqual(classify(1, 5, None, [], None)[0], CATEGORIES[3])

    def test_restart_loss_uses_first_rival_touch_and_observed_travel(self):
        before_release = Touch(9.0, 1, 1, (2, 0))
        cut = Touch(11.5, 1, 2, (1, 0))
        later = Touch(15, 1, 1, (3, 0))
        self.assertEqual(restart_loss(10, (0, 0), [before_release, cut, later]), (LOSS_TYPES[0], cut))
        self.assertEqual(restart_loss(10, (0, 0), [later]), (LOSS_TYPES[1], later))
        self.assertEqual(restart_loss(10, None, [cut]), (LOSS_TYPES[2], cut))
        self.assertEqual(restart_loss(10, (0, 0), [before_release]), (LOSS_TYPES[3], None))

    def test_open_play_pressure_excludes_restart_wait(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)
            events = [
                dict(type="throw_in_setup", simTime=5, wallTime=105),
                dict(type="goal", simTime=20, wallTime=120),
            ]
            (path / "events.jsonl").write_text("\n".join(map(json.dumps, events)))
            frames = [(t, -4, "opponent_restart") for t in range(13, 18)]
            frames += [(18, 0, "open"), (19, 0, "open"), (19.9, -7.2, "open")]
            with gzip.open(path / "opponent-telemetry.jsonl.gz", "wt") as stream:
                for t, x, phase in frames:
                    stream.write(json.dumps(dict(time=t, ball=[x, 0], phase=phase,
                                                 robots=[dict(id=3, pose=None, role="keeper")])) + "\n")
            match = Match(path, "home", 100, "candidate")
            category, evidence, crossing, _ = match.goal(1, 0, None, None, [], 5)
            self.assertEqual(category, CATEGORIES[3])
            self.assertTrue(crossing)
            self.assertIn("sin presión sostenida: balón en tercio de ataque en 1/3 cuadros", evidence)

    def test_custom_cohort_reads_retry_and_counts_kickoff_after_conceding(self):
        with TemporaryDirectory() as tmp:
            output = Path(tmp)
            cohort = output / "candidate-vs-yyc"
            match = output / "candidate-vs-yyc-retry-01" / "match-02"
            cohort.mkdir()
            match.mkdir(parents=True)
            (cohort / "consolidated-summary.json").write_text(json.dumps([
                dict(match="match-02", batch=match.parent.name, side="away", goals_for=0, goals_against=1,
                     outcome="loss"),
            ]))
            events = [
                dict(type="match_started", simTime=None),
                dict(type="goal", simTime=10, wallTime=100, actor={"side": "home"}, timing={"timeRemaining": 590}),
                dict(type="state_changed", simTime=11, wallTime=101, game={"setPlay": "kickOff", "kickingSide": "away"}),
                dict(type="ball_free", simTime=12, wallTime=102, outcome={"reason": "kicking_side_touch"}),
            ]
            (match / "events.jsonl").write_text("\n".join(map(json.dumps, events)))
            with gzip.open(match / "opponent-telemetry.jsonl.gz", "wt"):
                pass
            generated = StringIO()
            with redirect_stdout(generated):
                render(cohort, 0, "PR #24")
            self.assertIn("### En contra de PR #24", generated.getvalue())
            self.assertIn("| Centro tras conceder | 1 | 0 |", generated.getvalue())
            self.assertIn("| Otro saque de centro | 0 | 0 |", generated.getvalue())
