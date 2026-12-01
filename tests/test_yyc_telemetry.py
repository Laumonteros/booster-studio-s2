import gzip
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts.compare_yyc_telemetry import compare, load_batch, restart_touches
from scripts.run_team_batch import opponent_agent_id


def robot(ident, pose, role="support", power=None, velocity=None):
    return dict(id=ident, pose=pose, role=role, kick=None if power is None else {"power": power},
                velocity=velocity)


def frame(robots, phase="open", ball=(0, 0)):
    return dict(robots=robots, phase=phase, ball=ball)


def event(kind, time, side="away", play="throwIn", actor=None, **outcome):
    return dict(type=kind, simTime=time, game=dict(setPlay=play, kickingSide=side, stopped=False),
                actor=dict(side=actor), outcome=outcome)


class CompareTest(unittest.TestCase):
    def test_pooled_frame_metrics_and_command_sessions(self):
        first = [robot(1, (1, 0, 0), power=5.5), robot(2, (3, 0, 0), velocity=(0.8, 0, 0)),
                 robot(3, (-5, 0, 0))]
        second = [robot(1, (1, 0, 0), power=5.5), robot(2, (1.2, 0, 0)), robot(3, (-4, 0, 0))]
        telemetry = [frame(first), frame(second),
                     frame([robot(1, (2, 0, 0), "press"), robot(2, (0, 2.4, 0), "barrier")],
                           "opponent_restart"),
                     frame(first, ball=None)]
        result = compare([(telemetry, [], "away"), ([frame(first, "our_restart")], [], "home")])
        self.assertEqual(result["frames"], 2)
        self.assertEqual(result["keeper_x"], (-4.5, 0.5))
        self.assertEqual(result["median_2"], (2.1, 0))
        self.assertEqual(result["both"], 50)
        self.assertEqual(result["near_2"], 50)
        self.assertEqual(result["closest_1"], 100)
        self.assertEqual(result["powers"], {5.5: 3})
        self.assertEqual((result["speed"], result["press"], result["barrier"]), (0.8, 2.0, 2.4))

    def test_first_touch_releases_and_expiries_use_referee_timestamps(self):
        events = [
            event("throw_in_start", 20, setPlay="throwIn"),
            event("ball_touch", 24, actor="home"),
            event("set_play_retake", 25),
            event("throw_in_start", 26, setPlay="throwIn"),
            event("ball_touch", 31, actor="away"),
            event("ball_free", 31, None, "noSetPlay", reason="kicking_side_touch"),
            event("goal_kick_start", 40, play="goalKick", setPlay="goalKick"),
            event("set_play_expired", 85, play="goalKick"),
            event("throw_in_start", 90, "home", setPlay="throwIn"),
            event("ball_free", 99, None, "noSetPlay", reason="kicking_side_touch"),
        ]
        self.assertEqual(list(restart_touches(events, "away")),
                         [("throwIn", None), ("throwIn", 5), ("goalKick", None)])
        result = compare([([], events, "away")])
        self.assertEqual(result["throw_times"], (5, 5, 5))
        self.assertEqual((result["touched"], result["attempts"]), (1, 3))

    def test_only_referee_confirmed_releases_count_after_a_taker_touch(self):
        events = [
            event("throw_in_start", 20, setPlay="throwIn"),
            event("ball_touch", 24, actor="away"),
            event("set_play_retake", 25),
            event("throw_in_start", 26, setPlay="throwIn"),
            event("ball_touch", 31, actor="away"),
            event("ball_free", 31.25, None, "noSetPlay", reason="kicking_side_touch"),
            event("throw_in_start", 40, setPlay="throwIn"),
            event("ball_touch", 45, actor="away"),
        ]
        result = compare([([], events, "away")])
        self.assertEqual((result["touched"], result["attempts"]), (1, 3))
        self.assertEqual(result["throw_times"], (5.25, 5.25, 5.25))

    def test_empty_samples_are_not_reported_as_zero(self):
        result = compare([([frame([robot(1, None)])], [], "home")])
        self.assertEqual(result["frames"], 0)
        self.assertIsNone(result["both"])
        self.assertIsNone(result["median_1"])
        self.assertIsNone(result["restart_times"])

    def test_batch_skips_failed_matches_and_requires_finished_telemetry(self):
        with tempfile.TemporaryDirectory() as base:
            path = Path(base)
            summary = path / "summary.json"
            summary.write_text("[]")
            with self.assertRaisesRegex(ValueError, "no completed matches"):
                compare(load_batch(path))
            summary.write_text(json.dumps([
                dict(match="failed-match", status="failed", side="away"),
                dict(match="finished-match", status="finished", side="away"),
            ]))
            match = path / "finished-match"
            match.mkdir()
            with self.assertRaises(FileNotFoundError):
                compare(load_batch(path))
            with gzip.open(match / "opponent-telemetry.jsonl.gz", "wt") as file:
                file.write(json.dumps(frame([])))
            (match / "events.jsonl").write_text(json.dumps(event("throw_in_start", 1, "home", setPlay="throwIn")))
            self.assertEqual(compare(load_batch(path))["attempts"], 1)

    def test_opponent_package_requires_a_distinct_single_agent_id(self):
        with tempfile.TemporaryDirectory() as base:
            path = Path(base) / "local.agent"
            with zipfile.ZipFile(path, "w") as file:
                file.writestr("agent/custom/lib/custom/pyagent_x86_64", b"")
            self.assertEqual(opponent_agent_id(path), "custom")
            with zipfile.ZipFile(path, "w") as file:
                file.writestr("agent/laumonteros_team_v1/lib/laumonteros_team_v1/pyagent_x86_64", b"")
            with self.assertRaisesRegex(ValueError, "distinct"):
                opponent_agent_id(path)
            with zipfile.ZipFile(path, "w"):
                pass
            with self.assertRaises(ValueError):
                opponent_agent_id(path)
