"""Clear opponent set plays without rotating into an endline post."""
import math

from .field_params import ARRIVE_DIST, OPP_SET_PLAY_FIELD_MARGIN_M
from .field_utils import clamp_inside_field, own_goal
from .framework.types import SetPlay
from .opponent_exit_params import *


def target(context, pose, ball):
    hx = context.field.length / 2 - OPP_SET_PLAY_FIELD_MARGIN_M
    hy = context.field.width / 2 - OPP_SET_PLAY_FIELD_MARGIN_M
    post = context.field.goal_width / 2
    if (context.game is not None and context.game.set_play == SetPlay.GOAL_KICK
            and abs(pose.x) > hx and abs(pose.y) >= post):
        return math.copysign(hx, pose.x), math.copysign(hy, pose.y)
    direction = math.atan2(pose.y - ball.y, pose.x - ball.x)
    points = [(ball.x + EXIT_CLEARANCE * math.cos(direction),
               ball.y + EXIT_CLEARANCE * math.sin(direction))]
    for x in (-hx, hx):
        rest = EXIT_CLEARANCE ** 2 - (x - ball.x) ** 2
        if rest >= 0:
            points.extend((x, ball.y + sign * math.sqrt(rest)) for sign in (-1, 1))
    for y in (-hy, hy):
        rest = EXIT_CLEARANCE ** 2 - (y - ball.y) ** 2
        if rest >= 0:
            points.extend((ball.x + sign * math.sqrt(rest), y) for sign in (-1, 1))
    points = [p for p in points if p == clamp_inside_field(
        context, *p, margin=OPP_SET_PLAY_FIELD_MARGIN_M)]
    return min(points, key=lambda p: math.hypot(p[0] - pose.x, p[1] - pose.y)) if points else None


def throw_in_mark_target(context, ball):
    if context.game.set_play != SetPlay.THROW_IN or ball.x >= 0:
        return None
    far_side = -math.copysign(1., ball.y)
    candidates = [
        (r.pose.x, r.pose.y) for r in context.opponents.values()
        if r.pose is not None and r.pose.x < 0 and far_side * r.pose.y > 0
    ]
    ball_xy = ball.x, ball.y
    receiver = min(candidates, key=lambda p: math.dist(p, ball_xy),
                   default=(ball.x, far_side * context.field.width / 4))
    gx, gy = own_goal(context)
    dx, dy = gx - receiver[0], gy - receiver[1]
    if receiver[0] <= gx + OPP_SET_PLAY_FIELD_MARGIN_M:
        return None
    ratio = min(1., THROW_IN_MARK_GOALSIDE_M / math.hypot(dx, dy))
    return clamp_inside_field(context, receiver[0] + ratio * dx,
                              receiver[1] + ratio * dy, margin=OPP_SET_PLAY_FIELD_MARGIN_M)


def mark_route_is_clear(pose, goal, ball):
    dx, dy = goal[0] - pose.x, goal[1] - pose.y
    length_sq = dx * dx + dy * dy
    closest = ((ball.x - pose.x) * dx + (ball.y - pose.y) * dy) / length_sq if length_sq else 0.
    fraction = max(0., min(1., closest))
    return math.hypot(pose.x + fraction * dx - ball.x,
                      pose.y + fraction * dy - ball.y) >= EXIT_CLEARANCE


def move_straight(player, goal, speed):
    pose = player.pose
    dx, dy = goal[0] - pose.x, goal[1] - pose.y
    length = math.hypot(dx, dy)
    if length == 0:
        player.stop()
        return
    vx, vy = speed * dx / length, speed * dy / length
    c, s = math.cos(pose.theta), math.sin(pose.theta)
    player.release_kick()
    player.set_velocity(c * vx + s * vy, -s * vx + c * vy, 0.)


def clear(context, players):
    ball = context.ball
    mark = throw_in_mark_target(context, ball) if context.game is not None and ball is not None else None
    marker = None
    if mark is not None:
        eligible = (p for p in players if p.pose is not None and mark_route_is_clear(p.pose, mark, ball))
        marker = min(eligible, key=lambda p: (math.dist((p.pose.x, p.pose.y), mark), p.id),
                     default=None)
    for p in players:
        p.action = 'opp_set:wait'
        pose = p.pose
        if p is marker:
            p.action = 'opp_set:mark_far'
            distance = math.dist((pose.x, pose.y), mark)
            if distance <= ARRIVE_DIST:
                p.stop()
            else:
                move_straight(p, mark, min(EXIT_SPEED, distance))
            continue
        if ball is None or pose is None or math.hypot(pose.x-ball.x, pose.y-ball.y) >= EXIT_CLEARANCE:
            p.stop()
            continue
        goal = target(context, pose, ball)
        if goal is None:
            p.stop()
            continue
        p.action = 'opp_set:retreat'
        move_straight(p, goal, EXIT_SPEED)
