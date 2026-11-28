import math
import unittest
from dataclasses import replace
from types import SimpleNamespace as NS

from team.src import opponent_exit
from team.src.field_logic import run
from team.src.framework.types import (
    ADULT_FIELD_DIMENSIONS as FIELD, BallState, Context,
    GameControlState, GameState, Pose2D, RobotState, SetPlay,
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

    def test_defensive_throw_in_marks_observed_receiver_on_either_side(self):
        game=replace(self.context.game,set_play=SetPlay.THROW_IN)
        for side in (1,-1):
            with self.subTest(side=side):
                context=replace(self.context,game=game,ball=BallState(-6,4.45*side),
                                opponents={1:RobotState(1,Pose2D(-5,4*side,0)),
                                           2:RobotState(2,Pose2D(-3,-2*side,0)),
                                           3:RobotState(3)})
                marker=Receiver(2,(-2.5,1*side,0))
                other=Receiver(3,(-5,2.3*side,0))
                for p in (marker,other):
                    p.context=context
                store=NS(cur_phase=None,prev_phase=None,normal_attacker=None,kickoff_taker=None)
                run(context,[marker,other],store)
                self.assertEqual(marker.action,'opp_set:mark_far')
                self.assertEqual(marker.calls[-1][0],'velocity')
                vx,vy,yaw=marker.calls[-1][1]
                self.assertLess(vx,0)
                self.assertLess(vy*side,0)
                self.assertEqual(yaw,0)
                self.assertEqual(other.calls,[('stop',)])

                mark,_=opponent_exit.throw_in_mark(context,context.ball)
                self.assertLess(mark[0],-3)
                self.assertTrue(0 < -mark[1]*side < 2)
                marker.pose=Pose2D(*mark,0)
                opponent_exit.clear(context,[marker,other])
                self.assertEqual(marker.calls[-1],('stop',))

    def test_throw_in_mark_never_crosses_clearance_and_falls_back_to_sector(self):
        context=replace(self.context,ball=BallState(-5,4.45),game=replace(
            self.context.game,set_play=SetPlay.THROW_IN))
        blocked=Receiver(2,(-2.9,4.45,0))
        clear=Receiver(3,(-2,-1,0))
        opponent_exit.clear(context,[blocked,clear])
        self.assertEqual(blocked.calls,[('stop',)])
        self.assertEqual(clear.action,'opp_set:mark_far')
        mark,_=opponent_exit.throw_in_mark(context,context.ball)
        self.assertLess(mark[0],context.ball.x)
        self.assertLess(mark[1],0)

        blocked.pose=Pose2D(-5,4.1,0)
        opponent_exit.clear(context,[blocked,clear])
        self.assertEqual(blocked.action,'opp_set:retreat')
        self.assertEqual(clear.action,'opp_set:mark_far')

    def test_attacking_half_and_non_throw_in_keep_existing_wait(self):
        p=Receiver(2,(-2,0,0))
        for x,set_play in ((1,SetPlay.THROW_IN),(0,SetPlay.THROW_IN),
                           (-1,SetPlay.CORNER_KICK)):
            with self.subTest(x=x,set_play=set_play):
                context=replace(self.context,ball=BallState(x,4.45),game=replace(
                    self.context.game,set_play=set_play))
                opponent_exit.clear(context,[p])
                self.assertEqual(p.action,'opp_set:wait')
                self.assertEqual(p.calls[-1],('stop',))

    def test_receiver_behind_infield_margin_does_not_get_non_goalside_mark(self):
        context=replace(self.context,ball=BallState(-5,4.45),game=replace(
            self.context.game,set_play=SetPlay.THROW_IN),
            opponents={2:RobotState(2,Pose2D(-6.8,-1.5,0))})
        p=Receiver(2,(-5,0,0))
        opponent_exit.clear(context,[p])
        self.assertEqual(p.action,'opp_set:wait')
        self.assertEqual(p.calls,[('stop',)])

        context=replace(context,opponents={2:RobotState(2,Pose2D(-6.6,-1.5,0))})
        mark,_=opponent_exit.throw_in_mark(context,context.ball)
        self.assertAlmostEqual(mark[0],-6.7)

    def test_marker_goes_around_receiver_blocking_direct_approach(self):
        context=replace(self.context,ball=BallState(-6,4.45),game=replace(
            self.context.game,set_play=SetPlay.THROW_IN),
            opponents={2:RobotState(2,Pose2D(-3,-2,0))})
        mark,receiver=opponent_exit.throw_in_mark(context,context.ball)
        start=tuple(2*r-g for r,g in zip(receiver,mark))
        p=Receiver(2,(*start,0))
        opponent_exit.clear(context,[p])
        self.assertEqual(p.action,'opp_set:mark_far')
        _,(vx,vy,_)=p.calls[-1]
        waypoint=opponent_exit.mark_waypoint(context,start,mark,receiver,context.ball)
        self.assertNotEqual(waypoint,mark)
        self.assertAlmostEqual(math.atan2(vy,vx),math.atan2(waypoint[1]-start[1],waypoint[0]-start[0]))
        self.assertGreaterEqual(opponent_exit.segment_gap(start,waypoint,receiver),.55)
        self.assertGreaterEqual(opponent_exit.segment_gap(waypoint,mark,receiver),.55)
        self.assertEqual(opponent_exit.mark_waypoint(context,waypoint,mark,receiver,context.ball),mark)

    def test_marker_keeps_moving_inside_detour_arrival_radius(self):
        context=replace(self.context,ball=BallState(-6,4.45),game=replace(
            self.context.game,set_play=SetPlay.THROW_IN),
            opponents={2:RobotState(2,Pose2D(-6.4,-1,0))})
        mark,receiver=opponent_exit.throw_in_mark(context,context.ball)
        start=(-5.511844409415785,-.7364773147262025)
        waypoint=opponent_exit.mark_waypoint(context,start,mark,receiver,context.ball)
        self.assertNotEqual(waypoint,mark)
        self.assertLess(math.dist(start,waypoint),.15)
        p=Receiver(2,(*start,0))
        for _ in range(250):
            opponent_exit.clear(context,[p])
            if p.calls[-1]==('stop',):
                break
            vx,vy,_=p.calls[-1][1]
            p.pose=Pose2D(p.pose.x+vx*.03,p.pose.y+vy*.03,0)
            self.assertGreaterEqual(math.dist((p.pose.x,p.pose.y),receiver),.55)
        self.assertEqual(p.calls[-1],('stop',))
        self.assertLessEqual(math.dist((p.pose.x,p.pose.y),mark),.15)

    def test_marker_can_use_goal_offset_detour_by_endline(self):
        context=replace(self.context,ball=BallState(-6,4.45),game=replace(
            self.context.game,set_play=SetPlay.THROW_IN),
            opponents={2:RobotState(2,Pose2D(-6.45,-.5,0))})
        mark,receiver=opponent_exit.throw_in_mark(context,context.ball)
        start=(-6.2,-4.1)
        self.assertAlmostEqual(mark[0],-6.7)
        self.assertLess(opponent_exit.segment_gap(start,mark,receiver),.55)
        p=Receiver(2,(*start,0))
        opponent_exit.clear(context,[p])
        self.assertEqual(p.action,'opp_set:mark_far')
        self.assertEqual(p.calls[-1][0],'velocity')
        waypoint=opponent_exit.mark_waypoint(context,start,mark,receiver,context.ball)
        self.assertNotEqual(waypoint,mark)
        self.assertGreaterEqual(opponent_exit.segment_gap(start,waypoint,receiver),.55)
        self.assertGreaterEqual(opponent_exit.segment_gap(waypoint,mark,receiver),.55)


if __name__=='__main__':
    unittest.main()
