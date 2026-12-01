import importlib
import math
import sys
import unittest
from types import ModuleType, SimpleNamespace
from unittest.mock import patch

from sparring.yyc_3961.src.framework.types import (
    ADULT_FIELD_DIMENSIONS, BallState, Context, GameControlState, GameState, Pose2D, SetPlay,
)
from sparring.yyc_3961.src.tactics import (
    RESTART_CLEARANCE, WALK_SPEED, keeper_target, open_support, pick_chaser, restart_slots,
    stagger, walk_velocity,
)


class Robot:
    def __init__(self, ident, x, y):
        self.id = ident
        self.pose = Pose2D(x, y, 0)
        self.is_penalized = False
        self.is_kicking = False
        self.velocity = None
        self.shot = None

    def ensure_ready(self):
        return True

    def release_kick(self):
        self.shot = None

    def set_velocity(self, *velocity):
        self.velocity = velocity

    def stop(self):
        self.release_kick()
        self.set_velocity(0, 0, 0)

    def kick(self, direction, power):
        self.shot = direction, power


class SparringTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sdk = ModuleType("booster_agent_framework")
        sdk.AgentBase = type("AgentBase", (), {})
        mixin = ModuleType("sparring.yyc_3961.src.framework.agent")
        mixin.SoccerAgentMixin = type("SoccerAgentMixin", (), {})
        with patch.dict(sys.modules, {sdk.__name__: sdk, mixin.__name__: mixin}):
            cls.agent = importlib.import_module("sparring.yyc_3961.src.main").SoccerSimAgent

    def setUp(self):
        self.store = SimpleNamespace()
        with patch.dict("os.environ", {"YYC_TELEMETRY_FILE": ""}):
            self.agent().init_store(self.store)
        self.players = [Robot(1, 0, -1.8), Robot(2, 0, 2.2), Robot(3, -5, 0)]

    def play(self, ball, team=255, set_play=SetPlay.NONE, stopped=False):
        context = Context(1, 0.033, 2, ADULT_FIELD_DIMENSIONS,
                          GameControlState(state=GameState.PLAYING, stopped=stopped,
                                           set_play=set_play, kicking_team=team),
                          None if ball is None else BallState(*ball))
        self.agent.play(context, self.players, self.store)

    def test_alternates_press_between_restarts_and_sends_nearest_on_release(self):
        for expected in (0, 1):
            self.play((0, 0), 1, SetPlay.THROW_IN)
            self.assertEqual(self.players[expected].action, "press")
            self.assertEqual(self.players[1 - expected].action, "barrier")
            self.assertTrue(all(p.shot is None for p in self.players))
            self.play((0, 0), 1, SetPlay.THROW_IN)
            self.assertEqual(self.players[expected].action, "press")
            self.play((0, 1.1))
            self.assertEqual(self.players[1].action, "attack")
            self.assertEqual(self.players[1].shot[1], 5.5)
            self.assertIsNone(self.players[0].shot)

    def test_own_throw_uses_one_forward_diagonal_hard_kick(self):
        self.play((0, 3.7), 2, SetPlay.THROW_IN)
        direction, power = self.players[1].shot
        self.assertGreater(math.cos(direction), 0)
        self.assertLess(math.sin(direction), 0)
        self.assertEqual(power, 5.5)
        self.assertTrue(all(self.players[i].shot is None for i in (0, 2)))

    def test_keeper_clears_when_nearest_only_in_defensive_zone(self):
        self.play((-4.8, 0.2))
        self.assertEqual(self.players[2].action, "keeper_clear")
        self.assertEqual(self.players[2].shot[1], 5.5)
        self.play((2, 0))
        self.assertEqual(self.players[2].action, "keeper")
        self.assertIsNone(self.players[2].shot)
        self.assertEqual(keeper_target(None, 7), (-5, 0))

    def test_missing_ball_penalty_and_stoppage_cannot_produce_a_kick(self):
        self.players[0].is_penalized = True
        self.players[1].pose = None
        for ball, stopped in [(None, False), ((-5, 0), True)]:
            self.play(ball, 1, SetPlay.THROW_IN, stopped)
            self.assertTrue(all(p.shot is None and p.velocity == (0, 0, 0) for p in self.players))
        self.assertIsNone(pick_chaser({}, (0, 0), 7))

    def test_restart_slots_and_chord_keep_legal_clearance(self):
        for ball in ((0, 0), (6.9, 4.45), (-6.9, -4.45)):
            front, back = restart_slots(ball, (2, 0), 7, 4.5)
            self.assertAlmostEqual(math.dist(ball, front), 2.0)
            self.assertAlmostEqual(math.dist(ball, back), 2.4)
            self.assertGreaterEqual(math.dist(front, back), 1.4)
        vx, vy, _ = walk_velocity((2, 0), 0, (-2, 0), (0, 0), (0, 0))
        self.assertGreater(vx, 0)
        self.assertNotEqual(vy, 0)
        self.assertAlmostEqual(math.hypot(vx, vy), WALK_SPEED)
        vx, _, _ = walk_velocity((RESTART_CLEARANCE - 0.1, 0), 0, (0, 0), (0, 0), (0, 0))
        self.assertGreater(vx, 0)

    def test_second_roamer_supports_higher_and_to_left(self):
        ball = (2, 0)
        first, second = [stagger(i, ball, 7, 4.5) for i in (1, 2)]
        self.assertGreater(second[0], first[0])
        self.assertGreater(second[1], first[1])
        self.assertGreater(math.dist(second, ball), 2)

    def test_open_play_second_roamer_stays_left_and_does_not_follow_the_ball_high(self):
        for ball, expected in [((6, 0), (1.0, 1.2)), ((4, -4), (0.9, 0.65))]:
            with self.subTest(ball=ball):
                target = open_support(2, ball, 7, 4.5)
                self.assertAlmostEqual(target[0], expected[0])
                self.assertAlmostEqual(target[1], expected[1])
                self.assertGreater(math.dist(target, ball), 3)
                self.assertEqual(open_support(1, ball, 7, 4.5), stagger(1, ball, 7, 4.5))

    def test_open_play_second_roamer_keeps_lateral_space_when_depth_is_clamped(self):
        for ball in ((-6.8, 1.2), (-6.8, 2.8)):
            self.assertGreaterEqual(math.dist(open_support(2, ball, 7, 4.5), ball), 2.6)
