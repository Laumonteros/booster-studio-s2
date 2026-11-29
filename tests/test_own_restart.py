import math
import unittest
from dataclasses import replace
from types import SimpleNamespace as NS

from team.src import own_restart
from team.src.field_logic import run
from team.src.field_params import RESTART_KICK_RETRY_S, RESTART_PREPARE_S, RESTART_RESEAT_S
from team.src.framework.types import (
    ADULT_FIELD_DIMENSIONS as FIELD, BallState, Context, GameControlState,
    GameState, KICKING_TEAM_NONE, Pose2D, SetPlay,
)
from test_team_dispatch import FakePlayer


class OwnRestartTest(unittest.TestCase):
    def setUp(self):
        self.store = NS(cur_phase=None, prev_phase=None, normal_attacker=None, kickoff_taker=None)
        self.context = Context(0, .03, 1, FIELD, ball=BallState(0, 4.45), game=GameControlState(
            state=GameState.PLAYING, kicking_team=1, set_play=SetPlay.THROW_IN))
        self.players = [FakePlayer(2, (-.75, 4.35, 0)), FakePlayer(3, (-6, 0, 0))]

    def step(self, *, now=None, ball=None, **game):
        self.context = replace(
            self.context,
            game=replace(self.context.game, **game) if self.context.game is not None else None,
            now=self.context.now if now is None else now,
            ball=self.context.ball if ball is None else BallState(*ball),
        )
        for player in self.players:
            player.context = self.context
        return run(self.context, self.players, self.store)

    def test_only_own_throw_ins_and_goal_kicks_start_clearance(self):
        for set_play in SetPlay:
            for team in (1, 2):
                self.step(set_play=set_play, kicking_team=team)
                self.assertEqual(self.store.own_restart is not None,
                                 set_play in (SetPlay.THROW_IN, SetPlay.GOAL_KICK) and team == 1)

    def test_kickoff_keeps_sample_kick_and_no_clearance(self):
        self.players[0].pose = Pose2D(-1, 0, 0)
        self.step(ball=(0, 0), set_play=SetPlay.NONE, secondary_time=10)
        self.assertEqual(self.players[0].calls[-1], ('kick', .1, 5.0))
        self.assertIsNone(self.store.own_restart)

    def test_kicker_does_not_wait_for_outlet_and_is_replaced_if_unavailable(self):
        taker, outlet = self.players
        self.assertEqual(self.step(), 2)
        self.assertEqual(taker.calls[-1][0], 'kick')
        self.assertEqual(outlet.calls[-1][0], 'support')
        outlet.pose = Pose2D(-.3, 4.2, 0)
        self.assertEqual(self.step(), 2)
        self.players = [outlet]
        self.assertEqual(self.step(now=RESTART_PREPARE_S), 3)
        self.assertEqual(outlet.calls[-1][0], 'kick')

    def test_clearance_stays_wide_on_either_side_including_corners(self):
        for side in (-1, 1):
            for x, y in ((-6, 2), (-6.4, 4.45), (0, 4.45), (6.4, 4.45)):
                tx, ty = own_restart.clearance_target(self.context, (x, y * side))
                self.assertGreater(ty * side, FIELD.width / 2 - 1)
                self.assertLess(abs(tx), FIELD.length / 2)
                self.assertGreaterEqual(abs(tx - x), 3.9)
                if x < 0:
                    self.assertGreater(tx, x)

    def test_expired_goal_kick_geometry_walks_then_falls_back_before_expiry(self):
        self.players = [FakePlayer(2, (-6.78, -.3, 0)), FakePlayer(3, (-6.8, -1.28, 0))]
        self.assertEqual(self.step(ball=(-6, -2), set_play=SetPlay.GOAL_KICK), 3)
        taker = self.players[1]
        self.assertEqual(taker.calls[-1][0], 'walk')
        _, stage, options = taker.calls[-1]
        self.assertLess(math.dist(stage, (-6, -2)), math.dist((-6.8, -1.28), (-6, -2)))
        self.assertLess(options['face'], 0)
        self.step(now=RESTART_PREPARE_S)
        action, direction, power = taker.calls[-1]
        self.assertEqual(action, 'kick')
        self.assertEqual(taker.action, 'restart:clear_fallback')
        self.assertLess(direction, 0)
        self.assertGreater(math.cos(direction), 0)
        self.assertGreater(power, 1.5)
        self.step(now=RESTART_PREPARE_S + RESTART_KICK_RETRY_S)
        self.assertEqual(taker.calls[-1][0], 'walk')
        taker.pose = Pose2D(*taker.calls[-1][1], direction)
        self.step(now=RESTART_PREPARE_S + RESTART_KICK_RETRY_S + .03)
        self.assertEqual(taker.calls[-1], ('kick', direction, power))

    def test_reseat_timeout_retries_even_if_approach_stalls(self):
        self.players = [FakePlayer(3, (-6.8, -1.28, 0))]
        self.step(ball=(-6, -2), set_play=SetPlay.GOAL_KICK)
        self.step(now=RESTART_PREPARE_S)
        self.assertEqual(self.players[0].calls[-1][0], 'kick')
        reset_time = RESTART_PREPARE_S + RESTART_KICK_RETRY_S
        self.step(now=reset_time)
        self.assertEqual(self.players[0].calls[-1][0], 'walk')
        self.step(now=reset_time + RESTART_RESEAT_S)
        self.assertEqual(self.players[0].calls[-1][0], 'kick')

    def test_free_ball_and_other_restarts_cancel_old_latch(self):
        for kicking_team, set_play in ((KICKING_TEAM_NONE, SetPlay.NONE), (1, SetPlay.INDIRECT_FREE_KICK),
                                       (2, SetPlay.THROW_IN)):
            self.step(set_play=SetPlay.THROW_IN, kicking_team=1)
            self.step(set_play=set_play, kicking_team=kicking_team)
            self.assertIsNone(self.store.own_restart)
        self.step(set_play=SetPlay.THROW_IN, kicking_team=1)
        self.step(set_play=SetPlay.GOAL_KICK)
        self.assertEqual(self.store.own_restart.kind, SetPlay.GOAL_KICK)

    def test_pause_and_missing_game_release_kick_and_missing_ball_stops(self):
        self.step()
        self.context = replace(self.context, ball=None)
        self.step()
        self.assertTrue(all(p.calls[-1] == ('stop',) for p in self.players))
        self.step(stopped=True)
        self.assertIsNone(self.store.own_restart)
        self.context = replace(self.context, game=None)
        self.players = []
        self.assertIsNone(self.step())
