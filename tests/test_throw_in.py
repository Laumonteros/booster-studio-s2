import math
import unittest
from dataclasses import replace
from types import SimpleNamespace as NS

from team.src import own_restart as throw_in
from team.src.own_restart_params import KICK_ATTEMPT_LIMIT, RESEAT_LIMIT, WAIT_LIMIT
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
        self.players = [Receiver(2, (-.73, 4.35, 0)), Receiver(3, (2.5, 3.85, 0))]
        self.bind()

    def bind(self):
        for p in self.players:
            p.context = self.context

    def step(self):
        self.bind()
        return throw_in.handle(self.context, self.players, self.store)

    def test_only_our_supported_restarts_start_handoff(self):
        for set_play in SetPlay:
            for team in (1, 2):
                self.store.own_restart = None
                self.context = replace(self.context, game=replace(self.context.game, set_play=set_play, kicking_team=team))
                self.assertEqual(self.step(), set_play == SetPlay.THROW_IN and team == 1)

    def test_kickoff_keeps_sample_kick_and_no_handoff(self):
        self.context = replace(self.context, ball=BallState(), game=replace(
            self.context.game, set_play=SetPlay.NONE, secondary_time=10))
        self.players[0].pose = Pose2D(-1, 0, 0)
        self.bind()
        run(self.context, self.players, self.store)
        self.assertEqual(self.players[0].calls[-1], ('kick', .1, 5.0))
        self.assertIsNone(self.store.own_restart)

    def test_first_pass_is_low_power_and_receiver_is_different(self):
        self.step()
        _, direction, power = self.players[0].calls[-1]
        self.assertAlmostEqual(direction, math.atan2(-.6, 2.5))
        self.assertEqual(power, 1.5)
        self.assertEqual(self.store.own_restart['receiver'], 3)
        self.assertEqual(self.players[1].calls[-1][0], 'velocity')

    def test_shallow_throw_in_lane_uses_infield_clear(self):
        for side in (-1, 1):
            with self.subTest(side=side):
                self.store.own_restart = None
                self.context = replace(self.context, ball=BallState(0, side * 4.0))
                taker, receiver = self.players
                taker.pose, receiver.pose = Pose2D(-.42, side * 4.35, 0), Pose2D(2.5, side * 3.85, 0)
                self.step()
                self.assertIsNone(self.store.own_restart['target'])
                action, direction, power = taker.calls[-1]
                self.assertEqual((action, power), ('kick', 5.0))
                self.assertAlmostEqual(direction, math.atan2(-side * 3, 2))

    def test_clear_near_attacking_end_line_aims_back_into_field(self):
        for side in (-1, 1):
            with self.subTest(side=side):
                self.store.own_restart = None
                ball = (6.95, side * 4.45)
                self.context = replace(self.context, ball=BallState(*ball), now=0)
                taker, receiver = self.players
                taker.pose, receiver.pose = Pose2D(6.85, side * 4.35, 0), Pose2D(0, 0, 0)
                self.step()
                action, direction, power = taker.calls[-1]
                self.assertEqual((action, power), ('kick', 5.0))
                self.assertAlmostEqual(direction, math.atan2(-side * 3, -1.45))
                self.assertFalse(throw_in.aims_at_own_goal(self.context, ball, (5.5, side * 1.45)))

    def test_clear_does_not_aim_at_own_goal_if_ball_is_near_centerline(self):
        ball = (6.9, .1)
        self.assertEqual(throw_in.clear_target(self.context, ball), (6.9, 0.))

    def test_short_pass_waits_for_an_infield_approach_then_clears_at_cap(self):
        taker = self.players[0]
        taker.pose = Pose2D(-.73, 4.48, 0)
        self.step()
        self.assertEqual(taker.calls[-1][0], 'walk')
        self.assertLessEqual(taker.calls[-1][1][1], FIELD.width / 2 - .15)
        self.context = replace(self.context, now=WAIT_LIMIT)
        self.step()
        action, direction, power = taker.calls[-1]
        self.assertEqual((action, power), ('kick', 5.0))
        self.assertLess(math.sin(direction), -.22)

    def test_pass_lane_is_rechecked_against_live_ball(self):
        self.step()
        taker = self.players[0]
        self.assertEqual(taker.calls[-1][-1], 1.5)
        self.context = replace(self.context, ball=BallState(0, 4.2))
        taker.pose = Pose2D(-.42, 4.35, 0)
        self.step()
        self.assertEqual(self.store.own_restart['mode'], 'clear')
        action, direction, power = taker.calls[-1]
        self.assertEqual((action, power), ('kick', 5.0))
        self.assertLess(math.sin(direction), -.22)

    def test_receiver_keeps_moving_after_ball_free_but_taker_does_not_kick(self):
        self.step()
        self.context = replace(self.context, now=100, game=GameControlState(state=GameState.PLAYING))
        self.step()
        self.assertEqual(self.players[1].calls[-1][0], 'velocity')
        self.assertGreater(math.hypot(*self.players[1].calls[-1][1][:2]), 0)
        self.assertEqual(self.players[0].calls[-1], ('stop',))
        self.context = replace(self.context, now=102)
        self.assertFalse(self.step())
        self.assertIsNone(self.store.own_restart)

    def test_receiver_shuttles_for_thirty_seconds_without_idle(self):
        self.step()
        positions = []
        for i in range(1000):
            self.context = replace(self.context, now=i * .03)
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
        t = throw_in.pass_target(self.context, (-6.9, 4.45))
        self.assertLessEqual(abs(t[0]) + .55, 6.65 + 1e-8)
        self.assertIsNone(throw_in.pass_target(self.context, (6.9, 4.45)))
        self.step()
        pending = self.store.own_restart
        self.players[1].pose = Pose2D(pending['target'][0] + .55, pending['target'][1], 0)
        self.step()
        self.assertEqual(pending['side'], -1)

    def test_near_ball_receiver_does_not_patrol_before_ready(self):
        self.players[1].pose = Pose2D(1, 4, 0)
        self.step()
        self.assertEqual(self.players[1].calls[-1], ('support', self.store.own_restart['target']))
        self.assertEqual(self.players[0].action, 'restart:wait_partner')

    def test_goal_kick_uses_normal_attack_and_support_instead_of_handoff(self):
        self.context = replace(self.context, ball=BallState(-6, -2),
                               game=replace(self.context.game, set_play=SetPlay.GOAL_KICK, secondary_time=45))
        taker, receiver = self.players
        taker.pose, receiver.pose = Pose2D(-6.5, -1.8, 0), Pose2D(-3.9, -1.2, 0)
        self.bind()
        run(self.context, self.players, self.store)
        self.assertIsNone(self.store.own_restart)
        self.assertEqual(taker.calls, [('attack', None, {})])
        self.assertEqual(receiver.calls[-1][0], 'support')

    def test_backward_throw_in_outlet_does_not_aim_between_own_posts(self):
        for side in (-1, 1):
            origin = (4.5, side * 4.45)
            receiver = Receiver(3, (2.0, side * 3.85, 0))
            x, y = throw_in.pass_target(self.context, origin, receiver)
            self.assertLess(x, origin[0])
            goal_y = origin[1] + (-FIELD.length / 2 - origin[0]) * (y - origin[1]) / (x - origin[0])
            self.assertGreater(side * goal_y, FIELD.goal_width / 2)

    def test_handoff_restricts_shot_then_uses_other_robot(self):
        self.step()
        self.context = replace(self.context, ball=BallState(.8, 4.25), game=GameControlState(state=GameState.PLAYING))
        self.step()
        self.assertEqual(self.players[1].calls[-1][-1], 1.5)
        self.context = replace(self.context, ball=BallState(1.2, 4.15))
        self.step()
        self.assertEqual(self.players[1].calls[-1][0], 'attack')
        self.assertNotEqual(self.players[0].calls[-1][0], 'attack')

    def test_other_restarts_cancel_old_latch(self):
        for set_play in (SetPlay.NONE, SetPlay.INDIRECT_FREE_KICK, SetPlay.GOAL_KICK):
            self.context = replace(self.context, game=replace(self.context.game, set_play=SetPlay.THROW_IN))
            self.step()
            self.context = replace(self.context, game=replace(self.context.game, set_play=set_play))
            self.assertFalse(self.step())
            self.assertIsNone(self.store.own_restart)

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

    def test_paused_throw_in_stops_instead_of_approaching(self):
        self.context = replace(self.context, game=replace(self.context.game, stopped=True))
        self.bind()
        run(self.context, self.players, self.store)
        self.assertIsNone(self.store.own_restart)
        self.assertTrue(all(p.calls == [('stop',)] for p in self.players))

    def test_waits_for_partner_until_eight_referee_seconds(self):
        self.players[0].pose = Pose2D(-6.8, 4.35, 0)
        self.players[1].pose = Pose2D(3, 0, 0)
        game = replace(self.context.game, secondary_time=45)
        self.context = replace(self.context, ball=BallState(-6.4, 4.45), game=game)
        self.step()
        self.assertEqual(self.players[0].action, 'restart:wait_partner')
        self.assertEqual(self.players[1].calls[-1][0], 'support')
        self.context = replace(self.context, now=12, game=replace(game, secondary_time=38))
        self.step()
        self.assertEqual(self.players[0].calls[-1][0], 'walk')
        self.context = replace(self.context, now=13, game=replace(game, secondary_time=37))
        self.step()
        action, direction, power = self.players[0].calls[-1]
        self.assertEqual((action, power), ('kick', 5.0))
        self.assertGreater(math.cos(direction), 0)
        self.assertLess(math.sin(direction), 0)
        self.assertLess(45 - self.context.game.secondary_time, 45)

    def test_watchdog_reseats_at_corner_and_keeps_retrying_without_partner(self):
        self.context = replace(self.context, ball=BallState(6.4, 4.45))
        self.players = [Receiver(2, (6.85, 4.35, 0))]
        self.step()
        taker = self.players[0]
        self.assertEqual(taker.action, 'restart:wait_partner')
        stage = taker.calls[-1][1]
        self.context = replace(self.context, now=WAIT_LIMIT)
        self.step()
        self.assertEqual(taker.calls[-1][0], 'kick')
        for attempt in range(1, 5):
            now = WAIT_LIMIT + (attempt - 1) * (KICK_ATTEMPT_LIMIT + RESEAT_LIMIT) + KICK_ATTEMPT_LIMIT
            self.context = replace(self.context, now=now)
            self.step()
            self.assertEqual(taker.calls[-1][0], 'walk')
            self.assertGreater(math.dist(taker.calls[-1][1], stage), .3)
            self.context = replace(self.context, now=now + RESEAT_LIMIT)
            self.step()
            self.assertEqual(taker.calls[-1][0], 'kick')
            self.assertLess(self.context.now, 45)


if __name__ == '__main__':
    unittest.main()
