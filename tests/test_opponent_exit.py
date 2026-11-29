import math
import unittest
from dataclasses import replace
from types import SimpleNamespace as NS

from team.src import opponent_exit
from team.src.field_logic import run
from team.src.framework.types import (
    ADULT_FIELD_DIMENSIONS as FIELD, BallState, Context,
    GameControlState, GameState, Pose2D, SetPlay,
)
import test_team_dispatch as dispatch_tests
from test_throw_in import Receiver


class OpponentExitTest(unittest.TestCase):
    def setUp(self):
        self.context = Context(0, .03, 1, FIELD, game=GameControlState(
            state=GameState.PLAYING, set_play=SetPlay.GOAL_KICK, kicking_team=2),
            ball=BallState(6, 2))

    def test_recorded_endline_exits_move_away_from_post_without_yaw(self):
        for pose in ((7.1618285855,1.7254352588,2.9258986605),
                     (7.1010279964,1.5072479574,2.7708129467)):
            for mirror in (1,-1):
                p=Receiver(2,(pose[0]*mirror,pose[1]*mirror,pose[2]))
                context=replace(self.context,ball=BallState(6*mirror,2*mirror))
                goal=opponent_exit.target(context,p.pose,context.ball)
                self.assertLessEqual(abs(goal[0]),6.7)
                self.assertLessEqual(abs(goal[1]),4.2)
                self.assertGreater(goal[1]*mirror,p.pose.y*mirror)
                legal_after=None
                for step in range(150):
                    opponent_exit.clear(context,[p])
                    if p.calls[-1][0]=='stop':break
                    vx,vy,yaw=p.calls[-1][1]
                    self.assertEqual(yaw,0)
                    self.assertAlmostEqual(math.hypot(vx,vy),.75)
                    c,s=math.cos(p.pose.theta),math.sin(p.pose.theta)
                    wx,wy=c*vx-s*vy,s*vx+c*vy
                    self.assertGreater(wy*mirror,0)
                    p.pose=Pose2D(p.pose.x+wx*.03,p.pose.y+wy*.03,p.pose.theta)
                    if math.hypot(p.pose.x-context.ball.x,p.pose.y-context.ball.y)>1.45 and legal_after is None:
                        legal_after=(step+1)*.03
                self.assertIsNotNone(legal_after)
                self.assertLess(legal_after,3)

    def test_recorded_goal_kick_wait_does_not_stop_with_five_cm_margin(self):
        p=Receiver(3,(4.4291053726,1.8925605968,.3636921062))
        opponent_exit.clear(self.context,[p])
        self.assertEqual(p.calls[-1][0],'velocity')
        moved_ball=replace(self.context,ball=BallState(5.8183894316,1.9801350631))
        opponent_exit.clear(moved_ball,[p])
        self.assertEqual(p.calls[-1][0],'velocity')
        self.assertLess(p.calls[-1][1][0],0)

    def test_throw_in_recovery_filter_remains_in_force(self):
        dispatch_tests.DispatchTest.setUpClass()
        agent=dispatch_tests.DispatchTest.Agent();store=NS();agent.init_store(store)
        p=Receiver(3,(.2858526861,4.4286126436,-.097273708))
        p.ready=False
        context=replace(self.context,ball=BallState(-.4836078015,4.4183193271),game=replace(
            self.context.game,set_play=SetPlay.THROW_IN))
        p.context=context
        agent.play(context,[p],store)
        self.assertEqual(p.action,'recovering')
        self.assertEqual(p.calls,[('stop',)])

    def test_clear_players_stop_and_radial_exit_points_outward(self):
        p=Receiver(2,(3.9,2,0))
        opponent_exit.clear(self.context,[p])
        self.assertEqual(p.calls[-1],('stop',))
        p.pose=Pose2D(5,2,0)
        opponent_exit.clear(self.context,[p])
        self.assertEqual(p.calls[-1][0],'velocity')
        for actual,expected in zip(p.calls[-1][1],(-.75,0.,0.)):
            self.assertAlmostEqual(actual,expected)

    def test_missing_ball_pose_and_empty_roster(self):
        p=Receiver(2,None)
        opponent_exit.clear(self.context,[p])
        self.assertEqual(p.calls[-1],('stop',))
        p.pose=Pose2D(6,2,0)
        opponent_exit.clear(replace(self.context,ball=None),[p])
        self.assertEqual(p.calls[-1],('stop',))
        opponent_exit.clear(self.context,[])

    def test_kickoffs_never_use_exit_controller(self):
        p=Receiver(2,(5,2,0));p.context=self.context
        store=NS(cur_phase=None,prev_phase=None,normal_attacker=None,kickoff_taker=None)
        context=replace(self.context,game=replace(self.context.game,set_play=SetPlay.NONE,secondary_time=10))
        run(context,[p],store)
        self.assertEqual(p.calls[-1][0],'walk')

    def test_dangerous_throw_in_moves_into_mirrored_goal_side_slots(self):
        for mirror in (-1, 1):
            with self.subTest(mirror=mirror):
                context = replace(self.context, ball=BallState(.54, 4.45 * mirror), game=replace(
                    self.context.game, set_play=SetPlay.THROW_IN))
                players = [Receiver(2, (.94, 1.34 * mirror, .4)),
                           Receiver(3, (2.71, -.16 * mirror, -.3))]
                store = NS(cur_phase=None, normal_attacker=None)
                for step in range(280):
                    run(context, players, store)
                    for player in players:
                        cmd = player.calls[-1]
                        if cmd[0] == 'velocity':
                            vx, vy, yaw = cmd[1]
                            self.assertEqual(yaw, 0.)
                            x, y, heading = player.pose.x, player.pose.y, player.pose.theta
                            c, s = math.cos(heading), math.sin(heading)
                            player.pose = Pose2D(x+(c*vx-s*vy)*.03, y+(s*vx+c*vy)*.03, heading)
                            self.assertGreaterEqual(math.hypot(
                                player.pose.x-context.ball.x, player.pose.y-context.ball.y), 1.99)
                        else:
                            self.assertEqual(cmd[0], 'stop')
                            self.assertGreater(math.hypot(
                                player.pose.x-context.ball.x, player.pose.y-context.ball.y), 3.)
                    if step == 150:
                        inside = next(p for p in players if p.action == 'opp_throw_in:inside')
                        self.assertEqual(inside.calls[-1][0], 'stop')
                inside = next(p for p in players if p.action == 'opp_throw_in:inside')
                central = next(p for p in players if p.action == 'opp_throw_in:central')
                self.assertEqual([p.calls[-1][0] for p in players], ['stop', 'stop'])
                self.assertLess(central.pose.x, inside.pose.x)
                self.assertLess(abs(central.pose.y), abs(inside.pose.y))
                line_y = context.ball.y * (7 + inside.pose.x) / (7 + context.ball.x)
                self.assertAlmostEqual(inside.pose.y, line_y, delta=.16)

    def test_stagger_detours_and_reassigns_to_remaining_available_player(self):
        context = replace(self.context, ball=BallState(.54, -4.45), game=replace(
            self.context.game, set_play=SetPlay.THROW_IN))
        store = NS(cur_phase=None)
        active = Receiver(3, (2.8, -4.15, 0.))
        partner = Receiver(2, (-2.34, -2.75, 0.))
        run(context, [active, partner], store)
        self.assertEqual(partner.action, 'opp_throw_in:inside')
        self.assertEqual(active.action, 'opp_throw_in:central')
        for _ in range(250):
            run(context, [active], store)
            self.assertEqual(active.action, 'opp_throw_in:inside')
            if active.calls[-1][0] == 'stop':
                break
            vx, vy, _ = active.calls[-1][1]
            active.pose = Pose2D(active.pose.x+vx*.03, active.pose.y+vy*.03, 0.)
            self.assertGreaterEqual(math.hypot(active.pose.x-.54, active.pose.y+4.45), 1.99)
        self.assertEqual(active.calls[-1][0], 'stop')
        self.assertLess(active.pose.x, -2.)

    def test_stagger_does_not_run_for_far_throw_ins_other_set_plays_or_pause(self):
        for set_play, x, y, stopped, expected in (
                (SetPlay.THROW_IN, 4., -4.45, False, 'opp_set:wait'),
                (SetPlay.THROW_IN, .54, -2., False, 'opp_set:wait'),
                (SetPlay.CORNER_KICK, .54, -4.45, False, 'opp_set:wait'),
                (SetPlay.GOAL_KICK, .54, -4.45, False, 'opp_set:wait'),
                (SetPlay.THROW_IN, .54, -4.45, True, 'stopped')):
            with self.subTest(set_play=set_play, x=x, y=y, stopped=stopped):
                context = replace(self.context, ball=BallState(x, y), game=replace(
                    self.context.game, set_play=set_play, stopped=stopped))
                player = Receiver(2, (2.71, .16, 0.))
                store = NS(cur_phase=None, throw_in_cover_ids=(2,))
                run(context, [player], store)
                self.assertEqual(player.action, expected)
                self.assertEqual(player.calls, [('stop',)])
                self.assertEqual(store.throw_in_cover_ids, ())


if __name__=='__main__':
    unittest.main()
