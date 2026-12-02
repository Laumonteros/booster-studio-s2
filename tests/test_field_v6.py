import ast
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch

from team.src.field_player import Player as FieldPlayer
from team.src.player import Player as KeeperPlayer
from team.src.roster import PlayerRoster
from team.src.framework.types import ADULT_FIELD_DIMENSIONS as FIELD, Context, BallState, Pose2D
from team.src import field_params, param


class FieldV6Test(unittest.TestCase):
    def test_sample_player_unchanged_outside_shooting_and_predictive_movement(self):
        root=Path(__file__).parents[1]
        source=root/'sim-3v3-simple-framework/src'
        expected=(source/'player.py').read_text().replace('from .param import','from .field_params import').replace('from .utils.','from .field_utils.')
        expected=expected.replace('from .field_params import *','from .field_params import *\nfrom .field_shooting import shot_target, clearance')
        expected=expected.replace('\n        kick_target = opponent_goal(ctx)\n','\n        kick_target = shot_target(self) or opponent_goal(ctx)\n')
        expected=expected.replace("Aim from the current ball position toward the opponent's goal center.", 'Aim from the current ball position toward the selected goal-mouth point.')
        actual = (root/'team/src/field_player.py').read_text()
        def without_predictive_movement(text):
            tree = ast.parse(text)
            tree.body = [node for node in tree.body
                         if not isinstance(node, ast.FunctionDef) or node.name != '_movement_ball']
            player = next(node for node in tree.body if isinstance(node, ast.ClassDef))
            player.body = [node for node in player.body
                           if not isinstance(node, ast.FunctionDef) or node.name not in ('attack', 'support')]
            return ast.dump(tree)
        self.assertEqual(without_predictive_movement(actual), without_predictive_movement(expected))
        for p in (source/'utils').glob('*.py'):
            self.assertEqual((root/'team/src/field_utils'/p.name).read_text(),p.read_text().replace('from ..param import','from ..field_params import'))
        self.assertEqual((root/'team/src/field_params.py').read_text().split('\nBALL_PRED_WINDOW_S')[0],(source/'param.py').read_text().replace('SUPPORT_DIST_M = 3.0','SUPPORT_DIST_M = 2.0'))

    def test_roster_keeps_original_keeper_and_sample_field_players(self):
        self.assertIs(type(PlayerRoster(1,NS(team_id=1))),KeeperPlayer)
        self.assertIs(type(PlayerRoster(2,NS(team_id=1))),FieldPlayer)
        self.assertIs(type(PlayerRoster(3,NS(team_id=1))),FieldPlayer)
        self.assertEqual(field_params.KICK_ENTER_M,2.0)
        self.assertEqual(param.KICK_ENTER_M,1.5)

    def test_support_two_metres_goalward_in_both_halves(self):
        p=FieldPlayer(3,NS(team_id=1),None)
        for x,y in ((3,2),(-3,2)):
            p.context=Context(0,.03,1,FIELD,ball=BallState(x,y))
            with patch.object(p,'move_to_position') as move:
                p.support()
            tx,ty=move.call_args.args[0]
            self.assertAlmostEqual(((tx-x)**2+(ty-y)**2)**.5,2)
            self.assertLess(tx,x)
            self.assertLess(abs(ty),abs(y))

    def test_missing_ball_support_stops(self):
        p=FieldPlayer(3,NS(team_id=1),None)
        with patch.object(p,'stop') as stop:
            p.support()
        stop.assert_called_once()

    def test_deep_open_play_support_chooses_the_clear_inside_lane(self):
        p = FieldPlayer(3, NS(team_id=1), None)
        for flank in (-1, 1):
            ball = BallState(5, 3 * flank)
            for blocked in (False, True):
                with self.subTest(flank=flank, blocked=blocked):
                    opponents = {1: NS(pose=Pose2D(3, .9 * flank, 0))} if blocked else {}
                    p.context = Context(0, .03, 1, FIELD, ball=ball, opponents=opponents)
                    with patch.object(p, 'move_to_position') as move:
                        p.support(open_play=True)
                    side = flank if blocked else -flank
                    move.assert_called_once_with((field_params.SUPPORT_OUTLET_MAX_X_M,
                                                  side * field_params.SUPPORT_OUTLET_OFFSET_M))

    def test_open_play_support_accounts_for_an_opponent_just_beyond_the_outlet(self):
        p = FieldPlayer(3, NS(team_id=1), None)
        x = field_params.SUPPORT_OUTLET_MAX_X_M
        offset = field_params.SUPPORT_OUTLET_OFFSET_M
        for gap, expected_y in ((.1, offset), (.8, -offset)):
            with self.subTest(gap=gap):
                opponents = {1: NS(pose=Pose2D(x - gap, -offset, 0)), 2: NS(pose=None)}
                p.context = Context(0, .03, 1, FIELD, ball=BallState(5, 3), opponents=opponents)
                with patch.object(p, 'move_to_position') as move:
                    p.support(open_play=True)
                move.assert_called_once_with((x, expected_y))

    def test_open_play_support_keeps_default_target_outside_deep_attack(self):
        p = FieldPlayer(3, NS(team_id=1), None)
        for x in (-3, 0, 2):
            with self.subTest(x=x):
                p.context = Context(0, .03, 1, FIELD, ball=BallState(x, 2))
                with patch.object(p, 'move_to_position') as move:
                    p.support()
                    p.support(open_play=True)
                self.assertEqual(*move.call_args_list)

    def test_open_play_support_stops_without_ball(self):
        p = FieldPlayer(3, NS(team_id=1), None)
        with patch.object(p, 'stop') as stop:
            p.support(open_play=True)
        stop.assert_called_once()


if __name__=='__main__':unittest.main()
