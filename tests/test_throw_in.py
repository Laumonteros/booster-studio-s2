import math
import unittest
from dataclasses import replace
from types import SimpleNamespace as NS

from team.src import throw_in
from team.src.field_logic import run
from team.src.framework.types import (
    ADULT_FIELD_DIMENSIONS as FIELD, BallState, Context, GameControlState,
    GameState, Pose2D, SetPlay,
)
from test_team_dispatch import FakePlayer


class Receiver(FakePlayer):
    def release_kick(self):
        self.calls.append(('release',))

    def set_velocity(self, *velocity):
        self.calls.append(('velocity', velocity))


class ThrowInTest(unittest.TestCase):
    def setUp(self):
        self.store = NS(cur_phase=None, prev_phase=None, normal_attacker=None, kickoff_taker=None)
        self.context = Context(0, .03, 1, FIELD, ball=BallState(0, 4.45), game=GameControlState(
            state=GameState.PLAYING, kicking_team=1, set_play=SetPlay.THROW_IN))
        self.players = [Receiver(2, (-.5, 4, 0)), Receiver(3, (0, 2.65, 0))]
        self.bind()

    def bind(self):
        for p in self.players:
            p.context = self.context

    def step(self):
        self.bind()
        return throw_in.handle(self.context, self.players, self.store)

    def test_only_our_throw_in_starts_handoff(self):
        for set_play in SetPlay:
            for team in (1, 2):
                self.store.throw_in = None
                self.context = replace(self.context, game=replace(self.context.game, set_play=set_play, kicking_team=team))
                self.assertEqual(self.step(), set_play == SetPlay.THROW_IN and team == 1)

    def test_kickoff_keeps_sample_kick_and_no_handoff(self):
        self.context = replace(self.context, ball=BallState(), game=replace(
            self.context.game, set_play=SetPlay.NONE, secondary_time=10))
        self.players[0].pose = Pose2D(-1, 0, 0)
        self.bind()
        run(self.context, self.players, self.store)
        self.assertEqual(self.players[0].calls[-1], ('kick', .1, 5.0))
        self.assertIsNone(self.store.throw_in)

    def test_first_pass_is_low_power_and_receiver_is_different(self):
        self.step()
        self.assertEqual(self.players[0].calls[-1], ('kick', -math.pi / 2, 1.5))
        self.assertEqual(self.store.throw_in['receiver'], 3)
        self.assertEqual(self.players[1].calls[-1][0], 'velocity')

    def test_receiver_keeps_moving_after_ball_free_and_timeout(self):
        self.step()
        self.context = replace(self.context, now=100, game=GameControlState(state=GameState.PLAYING))
        self.step()
        self.assertEqual(self.players[1].calls[-1][0], 'velocity')
        self.assertGreater(math.hypot(*self.players[1].calls[-1][1][:2]), 0)
        self.assertEqual(self.players[0].calls[-1][-1], 1.5)

    def test_receiver_shuttles_for_thirty_seconds_without_idle(self):
        self.step()
        positions = []
        for i in range(1000):
            self.context = replace(self.context, now=i * .03,
                                   game=GameControlState(state=GameState.PLAYING))
            self.step()
            p = self.players[1]
            vx, vy, yaw = p.calls[-1][1]
            self.assertLessEqual(math.hypot(vx, vy), .25 + 1e-8)
            self.assertEqual(yaw, 0)
            p.pose = Pose2D(p.pose.x + vx * .03, p.pose.y + vy * .03, 0)
            positions.append(p.pose.x)
        for i in range(0, 700, 100):
            self.assertGreater(max(positions[i:i+300]) - min(positions[i:i+300]), .8)

    def test_patrol_endpoints_and_field_boundaries(self):
        for x in (-6.9, 6.9):
            t = throw_in.pass_target(self.context, (x, 4.45))
            self.assertLessEqual(abs(t[0]) + .55, 6.65 + 1e-8)
        self.step()
        pending = self.store.throw_in
        self.players[1].pose = Pose2D(pending['target'][0] + .55, pending['target'][1], 0)
        self.step()
        self.assertEqual(pending['side'], -1)

    def test_near_ball_approach_never_waits_for_planner_at_center(self):
        self.players[1].pose = Pose2D(1, 4, 0)
        self.step()
        self.assertEqual(self.players[1].calls[-1][0], 'velocity')
        self.assertGreater(math.hypot(*self.players[1].calls[-1][1][:2]), 0)

    def test_handoff_restricts_shot_then_uses_other_robot(self):
        self.step()
        self.context = replace(self.context, ball=BallState(0, 3.65), game=GameControlState(state=GameState.PLAYING))
        self.step()
        self.assertEqual(self.players[1].calls[-1][-1], 1.5)
        self.context = replace(self.context, ball=BallState(0, 3.2))
        self.step()
        self.assertEqual(self.players[1].calls[-1][0], 'attack')
        self.assertNotEqual(self.players[0].calls[-1][0], 'attack')

    def start_defensive_throw(self, y=4.45, receiver_x=-3):
        side = math.copysign(1, y)
        self.context = replace(self.context, ball=BallState(-3, y))
        self.players[0].pose = Pose2D(-3, 4 * side, 0)
        self.players[1].pose = Pose2D(receiver_x, 2.65 * side, 0)
        self.step()

    def test_own_half_cover_approaches_inside_without_changing_pass_target_or_gate(self):
        for side in (-1, 1):
            with self.subTest(side=side):
                self.store.throw_in = None
                self.start_defensive_throw(4.45 * side, receiver_x=3)
                self.assertEqual(self.players[0].calls[-1], ('stop',))
                action, cover = self.players[1].calls[-1]
                self.assertEqual(action, 'support')
                self.assertEqual(self.players[1].action, 'restart:inside_cover')
                self.assertLess(cover[0], -3)
                self.assertLess(abs(cover[1]), 2.65)
                target = self.store.throw_in['target']
                self.assertEqual(target[0], -3)
                self.assertAlmostEqual(target[1], 2.65 * side)
                self.assertLessEqual(math.dist(cover, target) + throw_in.COVER_PATROL_HALF_SPAN,
                                     throw_in.RECEIVER_READY)
                self.players[1].pose = Pose2D(*cover, 0)
                self.step()
                self.assertEqual(self.players[0].calls[-1], ('kick', -side * math.pi / 2, 1.5))

    def test_cover_keeps_receiver_in_gate_until_first_pass_moves(self):
        self.start_defensive_throw()
        self.context = replace(self.context, now=3, ball=BallState(-3, 4.15),
                               game=GameControlState(state=GameState.PLAYING))
        self.step()
        self.assertEqual(self.players[1].calls[-1][0], 'velocity')
        self.assertEqual(self.players[0].calls[-1], ('kick', -math.pi / 2, 1.5))

    def test_live_cover_holds_goal_side_until_timeout_or_midfield(self):
        for exit_on_midfield in (False, True):
            with self.subTest(exit_on_midfield=exit_on_midfield):
                self.store.throw_in = None
                self.context = replace(self.context, now=0, game=GameControlState(
                    state=GameState.PLAYING, kicking_team=1, set_play=SetPlay.THROW_IN))
                self.start_defensive_throw()
                self.context = replace(self.context, now=25, ball=BallState(-3, 3.2))
                self.step()
                self.assertEqual(self.players[1].action, 'restart:inside_cover')
                self.assertEqual(self.players[1].calls[-1][0], 'velocity')
                self.context = replace(self.context, now=30, game=GameControlState(state=GameState.PLAYING))
                self.step()
                action, target = self.players[1].calls[-1]
                self.assertEqual(action, 'support')
                self.assertLess(target[0], -3)
                self.assertLess(abs(target[1]), 3.2)
                self.assertAlmostEqual(math.dist(target, (-3, 3.2)), 2.5)
                self.assertEqual(self.players[0].action, 'support')
                if exit_on_midfield:
                    self.context = replace(self.context, now=31, ball=BallState(0, 2))
                else:
                    self.context = replace(self.context, now=30 + throw_in.COVER_AFTER_RELEASE_SECONDS)
                self.step()
                self.assertEqual(self.players[1].calls[-1][0], 'attack')
                self.context = replace(self.context, ball=BallState(-2, 2))
                self.step()
                self.assertNotEqual(self.players[1].action, 'restart:inside_cover')

    def test_cover_does_not_latch_on_attacking_half_throw(self):
        self.context = replace(self.context, ball=BallState(3, 4.45))
        self.players[0].pose = Pose2D(3, 4, 0)
        self.players[1].pose = Pose2D(3, 2.65, 0)
        self.step()
        self.assertFalse(self.store.throw_in['inside_cover'])
        self.assertEqual(self.players[1].action, 'restart:receive_position')

    def test_following_throw_selects_new_taker_after_release(self):
        self.start_defensive_throw()
        self.context = replace(self.context, game=GameControlState(state=GameState.PLAYING),
                               ball=BallState(-3, 3.2))
        self.step()
        self.context = replace(self.context, ball=BallState(-3, -4.45), game=GameControlState(
            state=GameState.PLAYING, kicking_team=1, set_play=SetPlay.THROW_IN))
        self.players[1].pose = Pose2D(-3, -4, 0)
        self.step()
        self.assertEqual(self.store.throw_in['taker'], self.players[1].id)
        self.assertEqual(self.store.throw_in['origin'], (-3, -4.45))
        self.assertIsNone(self.store.throw_in['released_at'])

    def test_live_cover_stops_when_ball_is_missing_or_game_is_paused(self):
        self.start_defensive_throw()
        self.context = replace(self.context, game=GameControlState(state=GameState.PLAYING),
                               ball=BallState(-3, 3.2))
        self.step()
        self.assertEqual(self.players[1].action, 'restart:inside_cover')
        self.context = replace(self.context, ball=None)
        self.assertTrue(self.step())
        self.assertTrue(all(p.calls[-1] == ('stop',) for p in self.players))
        self.context = replace(self.context, game=replace(self.context.game, stopped=True))
        self.assertFalse(self.step())
        self.assertIsNone(self.store.throw_in)

    def test_other_restarts_cancel_old_latch(self):
        for set_play in (SetPlay.NONE, SetPlay.GOAL_KICK, SetPlay.INDIRECT_FREE_KICK):
            self.context = replace(self.context, game=replace(self.context.game, set_play=SetPlay.THROW_IN))
            self.step()
            self.context = replace(self.context, game=replace(self.context.game, set_play=set_play))
            self.assertFalse(self.step())
            self.assertIsNone(self.store.throw_in)

    def test_pauses_missing_game_ball_and_empty_roster(self):
        self.step()
        self.context = replace(self.context, ball=None)
        self.assertTrue(self.step())
        self.assertTrue(all(p.calls[-1] == ('stop',) for p in self.players))
        self.context = replace(self.context, game=replace(self.context.game, stopped=True))
        self.assertFalse(self.step())
        self.context = replace(self.context, game=None)
        self.assertFalse(self.step())
        self.players = []
        self.assertFalse(self.step())


if __name__ == '__main__':
    unittest.main()
