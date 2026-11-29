import math
import unittest
from types import SimpleNamespace as NS
from unittest.mock import Mock, patch

from team.src.ball_prediction import BallPredictor
from team.src.field_params import BALL_PRED_FRICTION, BALL_PRED_HORIZON_S, CHASE_BEHIND_M
from team.src.field_player import Player, _behind_ball
from team.src.field_logic import run
from team.src.framework.types import (
    ADULT_FIELD_DIMENSIONS as FIELD, BallState, Context, Pose2D,
    GameControlState, GameState, SetPlay,
)


class BallPredictionTest(unittest.TestCase):
    def moving(self, vx=2., vy=0., origin=(0., 0.)):
        predictor = BallPredictor()
        for i in range(9):
            t = i * .03
            ball = BallState(origin[0] + vx*t, origin[1] + vy*t, t)
            predictor.observe(ball, t)
        return predictor, ball

    def test_smoothed_fit_and_friction_capped_horizon(self):
        predictor, ball = self.moving()
        self.assertAlmostEqual(predictor.velocity[0], 2.)
        target = predictor.target(ball, Pose2D(-4., 0.), FIELD)
        expected = 2 * -math.expm1(-BALL_PRED_FRICTION * BALL_PRED_HORIZON_S) / BALL_PRED_FRICTION
        self.assertAlmostEqual(target[0] - ball.x, expected)
        self.assertLess(expected, 2 * BALL_PRED_HORIZON_S)
        self.assertLess(len(predictor.samples), 12)

    def test_stationary_slow_single_and_empty(self):
        for speed in (0., .1):
            predictor, ball = self.moving(speed)
            self.assertEqual(predictor.target(ball, Pose2D(-4, 0), FIELD), (ball.x, ball.y))
        predictor = BallPredictor()
        ball = BallState(1., 2., 1.)
        self.assertEqual(predictor.target(ball, None, FIELD), (1., 2.))
        predictor.observe(ball, 1.)
        self.assertEqual(predictor.velocity, (0., 0.))

    def test_missing_stale_invalid_phase_and_teleport_reset(self):
        for ball, now, enabled in (
            (None, .25, True), (BallState(1., 0., .24), 1., True),
            (BallState(float('nan'), 0., .25), .25, True),
            (BallState(1., 0., .25), .25, False),
            (BallState(0., 0., .1), .25, True),
            (BallState(7., 0., .25), .25, True),
            (BallState(1., 0., 2.), 2., True),
            (BallState(1., 0., 2.), .25, True),
        ):
            with self.subTest(ball=ball, enabled=enabled):
                predictor, _ = self.moving()
                predictor.observe(ball, now, enabled)
                self.assertEqual(predictor.velocity, (0., 0.))

    def test_duplicate_observation_does_not_add_samples(self):
        predictor, ball = self.moving()
        count = len(predictor.samples)
        predictor.observe(ball, .3)
        self.assertEqual(len(predictor.samples), count)
        self.assertAlmostEqual(predictor.velocity[0], 2.)

    def test_field_dispatch_clears_motion_on_goal_ready_and_kickoff(self):
        for game in (GameControlState(state=GameState.READY),
                     GameControlState(state=GameState.SET),
                     GameControlState(state=GameState.PLAYING, secondary_time=5, kicking_team=1)):
            predictor, ball = self.moving()
            store = NS(cur_phase=None, prev_phase=None, normal_attacker=None,
                       kickoff_taker=None, ball_predictor=predictor)
            context = Context(.24, .03, 1, FIELD, ball=ball, game=game)
            run(context, [], store)
            self.assertEqual(predictor.velocity, (0., 0.))

    def test_both_field_edges_clamped(self):
        for sign in (-1, 1):
            predictor, ball = self.moving(sign*2., sign*2., (sign*6., sign*3.5))
            x, y = predictor.target(ball, Pose2D(), FIELD)
            self.assertLessEqual(abs(x), 6.7)
            self.assertLessEqual(abs(y), 4.2)

    def test_roamer_chase_and_support_use_prediction_but_kick_uses_observation(self):
        predictor, ball = self.moving()
        player = Player(2, NS(team_id=1), Mock())
        player._ball_predictor = predictor
        player.context = Context(.24, .03, 1, FIELD, ball=ball,
                                 teammates={2: NS(pose=Pose2D(-4, 0))})
        with patch.object(player, 'walk_to') as walk:
            player.attack((7.25, 0.))
        self.assertGreater(walk.call_args.args[0][0], ball.x)
        with patch.object(player, 'move_to_position') as move:
            player.support()
        self.assertGreater(move.call_args.args[0][0], ball.x - 2.)
        player.context.teammates[2] = NS(pose=Pose2D(ball.x - .5, 0))
        with patch.object(player, 'kick') as kick:
            player.attack()
        kick.assert_called_once()
        self.assertEqual(player.context.ball, ball)

    def test_slow_ball_chase_identical(self):
        predictor, ball = self.moving(.1)
        player = Player(2, NS(team_id=1), Mock())
        player._ball_predictor = predictor
        player.context = Context(.24, .03, 1, FIELD, ball=ball,
                                 teammates={2: NS(pose=Pose2D(-4, 0))})
        with patch.object(player, 'walk_to') as walk:
            player.attack((7.25, 0.))
        self.assertEqual(walk.call_args.args[0], _behind_ball(ball.x, ball.y, (7.25, 0.), CHASE_BEHIND_M))


class InterceptAssignmentTest(unittest.TestCase):
    def moving(self, speed=3.0, samples=5):
        predictor = BallPredictor()
        for i in range(samples):
            t = i * .04
            ball = BallState(speed * (t - (samples - 1) * .04), 0., t)
            predictor.observe(ball, t)
        return predictor, ball

    def play(self, *, speed=3.0, samples=5, age=0.0, preferred=2, kicking=False,
             game=None, poses=None):
        predictor, ball = self.moving(speed, samples)
        sign = 1 if speed >= 0 else -1
        poses = poses or [Pose2D(-2.1 * sign, 0., 0. if sign > 0 else math.pi),
                          Pose2D(2.7 * sign, 0., math.pi if sign > 0 else 0.)]
        players = [NS(id=i, pose=pose, is_fallen=False, is_kicking=kicking and i == 2,
                      attack=Mock(), support=Mock()) for i, pose in enumerate(poses, 2)]
        store = NS(cur_phase=None, prev_phase=None, normal_attacker=preferred,
                   kickoff_taker=None, ball_predictor=predictor)
        context = Context(ball.last_seen_at + age, .03, 1, FIELD, ball=ball,
                          game=game or GameControlState(state=GameState.PLAYING))
        attacker = run(context, players, store)
        for player in players:
            if player.id == attacker:
                player.attack.assert_called_once_with()
                player.support.assert_not_called()
            else:
                player.support.assert_called_once_with()
                player.attack.assert_not_called()
        return attacker

    def test_rolling_toward_farther_roamer_switches_in_both_directions(self):
        for speed in (-3.0, 3.0):
            with self.subTest(speed=speed):
                self.assertEqual(self.play(speed=speed), 3)

    def test_turn_time_breaks_a_tie_in_distance_to_the_lead(self):
        poses = [Pose2D(1.35, -2.4, -math.pi / 2), Pose2D(1.35, 2.4, -math.pi / 2)]
        self.assertEqual(self.play(poses=poses), 3)

    def test_time_margin_keeps_incumbent_for_small_advantage(self):
        poses = [Pose2D(1.35, -2.4, math.pi / 2), Pose2D(1.35, 2.3, -math.pi / 2)]
        self.assertEqual(self.play(poses=poses), 2)
        self.assertEqual(self.play(poses=poses, preferred=99), 3)

    def test_distance_fallback_preserves_hysteresis(self):
        poses = [Pose2D(-2.1, 0.), Pose2D(2.3, 0., math.pi)]
        for overrides in (dict(speed=.8), dict(age=.25), dict(samples=2), dict(kicking=True)):
            with self.subTest(overrides=overrides):
                self.assertEqual(self.play(poses=poses, preferred=3, **overrides), 3)
                self.assertEqual(self.play(preferred=2, **overrides), 2)

    def test_own_restart_and_unknown_restart_owner_do_not_use_eta(self):
        for owner in (1, 255):
            with self.subTest(owner=owner):
                game = GameControlState(state=GameState.PLAYING, set_play=SetPlay.GOAL_KICK,
                                        kicking_team=owner)
                self.assertEqual(self.play(game=game), 2)

    def test_single_available_roamer_is_selected(self):
        self.assertEqual(self.play(poses=[Pose2D(-2.1, 0.)], preferred=3), 2)


if __name__ == '__main__':
    unittest.main()
