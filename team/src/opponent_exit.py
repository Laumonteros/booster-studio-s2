"""Clear opponent set plays without rotating into an endline post."""
import math

from .field_params import OPP_SET_PLAY_FIELD_MARGIN_M
from .field_utils import clamp_inside_field
from .framework.types import SetPlay
from .opponent_exit_params import *


def target(context, pose, ball, radius=EXIT_CLEARANCE):
    hx = context.field.length / 2 - OPP_SET_PLAY_FIELD_MARGIN_M
    hy = context.field.width / 2 - OPP_SET_PLAY_FIELD_MARGIN_M
    post = context.field.goal_width / 2
    if (context.game is not None and context.game.set_play == SetPlay.GOAL_KICK
            and abs(pose.x) > hx and abs(pose.y) >= post):
        return math.copysign(hx, pose.x), math.copysign(hy, pose.y)
    direction = math.atan2(pose.y - ball.y, pose.x - ball.x)
    points = [(ball.x + radius * math.cos(direction),
               ball.y + radius * math.sin(direction))]
    for x in (-hx, hx):
        rest = radius ** 2 - (x - ball.x) ** 2
        if rest >= 0:
            points.extend((x, ball.y + sign * math.sqrt(rest)) for sign in (-1, 1))
    for y in (-hy, hy):
        rest = radius ** 2 - (y - ball.y) ** 2
        if rest >= 0:
            points.extend((ball.x + sign * math.sqrt(rest), y) for sign in (-1, 1))
    points = [p for p in points if p == clamp_inside_field(
        context, *p, margin=OPP_SET_PLAY_FIELD_MARGIN_M)]
    return min(points, key=lambda p: math.hypot(p[0] - pose.x, p[1] - pose.y)) if points else None


def _move(player, pose, goal, speed=EXIT_SPEED):
    dx, dy = goal[0]-pose.x, goal[1]-pose.y
    length = math.hypot(dx, dy)
    if length == 0:
        player.stop()
        return
    vx, vy = speed*dx/length, speed*dy/length
    c, s = math.cos(pose.theta), math.sin(pose.theta)
    player.release_kick()
    player.set_velocity(c*vx+s*vy, -s*vx+c*vy, 0.)


def _stagger_slots(context, ball):
    gx = -context.field.length / 2
    half_width = context.field.width / 2
    dx = ball.x - gx
    distance = math.hypot(dx, ball.y)
    back = min(STAGGER_BACK_M, distance - STAGGER_KEEPER_SPACE_M)
    if (dx <= 0 or distance > STAGGER_MAX_KICK_M
            or abs(abs(ball.y) - half_width) > STAGGER_TOUCHLINE_MARGIN_M
            or back < STAGGER_FRONT_M + STAGGER_MIN_GAP_M):
        return None
    def slot(along, y_scale):
        return clamp_inside_field(
            context, ball.x - along * dx / distance,
            ball.y * (1 - along / distance) * y_scale,
            margin=OPP_SET_PLAY_FIELD_MARGIN_M,
        )
    return slot(STAGGER_FRONT_M, 1.), slot(back, STAGGER_BACK_Y_SCALE)


def _segment_clear(start, end, ball):
    dx, dy = end[0] - start[0], end[1] - start[1]
    length2 = dx*dx + dy*dy
    if length2 == 0:
        return False
    t = max(0., min(1., ((ball.x-start[0])*dx + (ball.y-start[1])*dy) / length2))
    return math.hypot(start[0]+t*dx-ball.x, start[1]+t*dy-ball.y) >= EXIT_CLEARANCE


def _stagger_waypoint(context, pose, ball, goal):
    start = pose.x, pose.y
    distance = math.hypot(pose.x-ball.x, pose.y-ball.y)
    if distance < EXIT_CLEARANCE:
        return target(context, pose, ball, radius=STAGGER_FRONT_M)
    if _segment_clear(start, goal, ball):
        return goal
    rx, ry = (pose.x-ball.x) / distance, (pose.y-ball.y) / distance
    points = [
        clamp_inside_field(context, pose.x-sign*ry*STAGGER_TANGENT_STEP_M,
                           pose.y+sign*rx*STAGGER_TANGENT_STEP_M,
                           margin=OPP_SET_PLAY_FIELD_MARGIN_M)
        for sign in (-1, 1)
    ]
    safe = [p for p in points if _segment_clear(start, p, ball)]
    if safe:
        return min(safe, key=lambda p: math.dist(p, goal))
    retreat = target(context, pose, ball, radius=STAGGER_FRONT_M)
    return retreat if retreat is not None and _segment_clear(start, retreat, ball) else None


def stagger(context, players, store):
    ball = context.ball
    slots = _stagger_slots(context, ball) if ball is not None else None
    active = {p.id: p for p in players if p.pose is not None}
    if slots is None or not active:
        store.throw_in_cover_ids = ()
        return False
    ids = getattr(store, 'throw_in_cover_ids', ())
    if active.keys() != set(ids):
        ids = tuple(sorted(active))
        if len(ids) == 2:
            def cost(order):
                return sum(math.dist((active[i].pose.x, active[i].pose.y), goal)
                           for i, goal in zip(order, slots))
            if cost(ids[::-1]) < cost(ids):
                ids = ids[::-1]
        store.throw_in_cover_ids = ids
    for i, goal, role in zip(ids, slots, ('inside', 'central')):
        p = active[i]
        p.action = 'opp_throw_in:' + role
        pose = p.pose
        waypoint = _stagger_waypoint(context, pose, ball, goal)
        if waypoint is None or math.hypot(pose.x-goal[0], pose.y-goal[1]) <= STAGGER_ARRIVAL_M:
            p.stop()
        else:
            _move(p, pose, waypoint, STAGGER_SPEED if waypoint == goal else EXIT_SPEED)
    return True


def clear(context, players):
    ball = context.ball
    for p in players:
        p.action = 'opp_set:wait'
        pose = p.pose
        if ball is None or pose is None or math.hypot(pose.x-ball.x, pose.y-ball.y) >= EXIT_CLEARANCE:
            p.stop()
            continue
        goal = target(context, pose, ball)
        if goal is None:
            p.stop()
            continue
        if (pose.x, pose.y) == goal:
            p.stop()
            continue
        p.action = 'opp_set:retreat'
        _move(p, pose, goal)
