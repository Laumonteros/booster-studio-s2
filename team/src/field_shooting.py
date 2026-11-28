"""Normal-play goal-mouth selection without changing native task ownership."""
import math

from .field_params import POST_RADIUS
from .field_shooting_params import (
    CLEARANCE_BALL_RADIUS_M, CLEARANCE_FORWARD_M, CLEARANCE_GOAL_LINE_M,
    SHOT_LANE_RADIUS, SHOT_POST_MARGIN, SHOT_RANGE, SHOT_SWITCH_MARGIN,
)
from .framework.types import GameState, KICKING_TEAM_NONE, SetPlay
from .field_utils.geom import opponent_goal


def clearance(ball, target, opponents):
    dx, dy = target[0]-ball.x, target[1]-ball.y
    length2 = dx*dx+dy*dy
    if length2 <= 1e-9:
        return 0.
    gaps = []
    for state in opponents.values():
        pose = state.pose
        if pose is None:
            continue
        t = ((pose.x-ball.x)*dx+(pose.y-ball.y)*dy)/length2
        if 0 < t <= 1:
            gaps.append(math.hypot(pose.x-ball.x-t*dx, pose.y-ball.y-t*dy))
    return min(gaps, default=math.inf)


def post_clearance(ball, target, post):
    dx, dy = target[0] - ball.x, target[1] - ball.y
    px, py = post[0] - ball.x, post[1] - ball.y
    t = max(0., min(1., (px * dx + py * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - t * dx, py - t * dy)


def defensive_clearance_target(field, ball):
    goal_x = -field.length / 2
    posts = [(goal_x, sign * field.goal_width / 2) for sign in (-1, 1)]
    touchline_y = math.copysign(field.width / 2, ball.y)
    forward_x = goal_x + field.goal_area_length
    candidates = ((ball.x + CLEARANCE_FORWARD_M, touchline_y),
                  (forward_x, touchline_y), (forward_x, 0.))
    start_gap = min(math.hypot(x - ball.x, y - ball.y) for x, y in posts)
    required_gap = min(POST_RADIUS + CLEARANCE_BALL_RADIUS_M, start_gap)
    gaps = [min(post_clearance(ball, target, post) for post in posts) for target in candidates]
    best = max(range(len(gaps)), key=gaps.__getitem__)
    return candidates[best] if gaps[best] >= required_gap else None


def normal_attack(player):
    context = player.context
    if player.id==1 or player.action!='attack' or context is None or player.pose is None:
        return False
    game = context.game
    return (game is not None and context.ball is not None and game.state==GameState.PLAYING
            and not game.stopped and game.set_play==SetPlay.NONE
            and game.kicking_team==KICKING_TEAM_NONE and game.secondary_time<=0)


def kick_aim(player):
    context = player.context
    field, ball = context.field, context.ball
    if (normal_attack(player) and ball.x <= -field.length / 2 + CLEARANCE_GOAL_LINE_M
            and abs(ball.y) <= field.goal_width / 2):
        player._normal_shot_y = 0.
        return defensive_clearance_target(field, ball)
    return shot_target(player) or opponent_goal(context)


def shot_target(player):
    if not normal_attack(player):
        return None
    context = player.context
    ball = context.ball
    goal_x = context.field.length/2
    if ball.x>=goal_x or math.hypot(goal_x-ball.x,ball.y)>SHOT_RANGE:
        player._normal_shot_y = 0.
        return None
    side_y = max(0., context.field.goal_width/2-SHOT_POST_MARGIN)
    center = opponent_goal(context)
    center_y = ball.y+(goal_x-ball.x)*(center[1]-ball.y)/(center[0]-ball.x)
    targets = [center, (goal_x,-side_y), (goal_x,side_y)]
    endpoints = [(goal_x,center_y), *targets[1:]]
    scores = [clearance(ball,t,context.opponents) for t in endpoints]
    previous = getattr(player,'_normal_shot_y',0.)
    current = next((i for i,t in enumerate(targets) if t[1]==previous),0)
    best = max(range(len(targets)),key=lambda i:scores[i])
    if scores[0]>=SHOT_LANE_RADIUS+SHOT_SWITCH_MARGIN or (current==0 and scores[0]>=SHOT_LANE_RADIUS):
        chosen = 0
    elif (scores[best]>=SHOT_LANE_RADIUS>scores[current]
          or scores[best]>scores[current]+SHOT_SWITCH_MARGIN):
        chosen = best
    else:
        chosen = current
    player._normal_shot_y = targets[chosen][1]
    return targets[chosen]
