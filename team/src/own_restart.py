"""Capped wide receiving handoffs for our throw-ins."""
import math

from .field_utils import clamp_inside_field
from .framework.types import GameState, KICKING_TEAM_NONE, SetPlay
from .own_restart_params import *


RESTART_TYPES = (SetPlay.THROW_IN,)


def position(player):
    return player.pose.x, player.pose.y


def clear_target(context, ball):
    x, y = ball
    end = context.field.length / 2 - CLEAR_END_MARGIN
    target = min(x + CLEAR_LENGTH, end), math.copysign(max(0., abs(y) - CLEAR_INWARD_M), y)
    return (x, target[1]) if aims_at_own_goal(context, ball, target) else target


def aims_at_own_goal(context, ball, target):
    dx = target[0] - ball[0]
    if dx >= 0:
        return False
    goal_y = ball[1] + (-context.field.length / 2 - ball[0]) * (target[1] - ball[1]) / dx
    return abs(goal_y) <= context.field.goal_width / 2 + OWN_GOAL_MARGIN


def inward_pass(ball, target):
    inward = math.copysign(1., ball[1]) * (ball[1] - target[1])
    return inward > 0 and inward >= PASS_MIN_INWARD_COMPONENT * math.dist(ball, target)


def pass_target(context, origin, receiver=None):
    x, y = origin
    field = context.field
    end = field.length / 2 - FIELD_MARGIN - PATROL_HALF_SPAN
    nearest_to = position(receiver) if receiver is not None else clear_target(context, origin)
    candidates = []
    for inset in THROW_IN_LANE_INSETS:
        lane_y = math.copysign(field.width / 2 - inset, y)
        for length in PASS_LENGTHS:
            for sign in (1, -1):
                lane_x = max(-end, min(end, x + sign * length))
                target = lane_x, lane_y
                if aims_at_own_goal(context, origin, target):
                    continue
                if (PASS_MIN_DISTANCE <= math.dist(origin, target) <= PASS_MAX_DISTANCE
                        and inward_pass(origin, target)):
                    candidates.append(target)
    return min(candidates, key=lambda target: math.dist(nearest_to, target), default=None)


def approach_target(context, ball, direction, retry):
    dx, dy = math.cos(direction), math.sin(direction)
    primary = clamp_inside_field(context, ball[0] - APPROACH_DISTANCE * dx,
                                 ball[1] - APPROACH_DISTANCE * dy, margin=STAGE_MARGIN)
    if not retry:
        return primary
    reseat = clamp_inside_field(context, ball[0] - RESEAT_DISTANCE * dx,
                               ball[1] - RESEAT_DISTANCE * dy, margin=STAGE_MARGIN)
    if math.dist(primary, reseat) < STAGE_TOLERANCE:
        return reseat[0], reseat[1] - math.copysign(RESEAT_SIDE_STEP, ball[1])
    return reseat


def move_receiver(context, player, pending):
    center = pending['target']
    player.action = 'restart:receive_position'
    if math.dist(position(player), center) > RECEIVER_READY:
        pending['velocity'] = (0., 0.)
        player.move_to_position(center)
        return
    target = center[0] + pending['side'] * PATROL_HALF_SPAN, center[1]
    if math.dist(position(player), target) <= PATROL_ARRIVAL:
        pending['side'] *= -1
        target = center[0] + pending['side'] * PATROL_HALF_SPAN, center[1]
    dx, dy = target[0] - player.pose.x, target[1] - player.pose.y
    length = math.hypot(dx, dy)
    vx, vy = PATROL_SPEED * dx / length, PATROL_SPEED * dy / length
    c, s = math.cos(player.pose.theta), math.sin(player.pose.theta)
    wanted = c * vx + s * vy, -s * vx + c * vy
    old = pending['velocity']
    change = math.dist(wanted, old)
    limit = PATROL_ACCELERATION * max(0., min(context.dt, MAX_CONTROL_DT))
    ratio = min(1., limit / change) if change else 1.
    velocity = tuple(a + (b - a) * ratio for a, b in zip(old, wanted))
    pending['velocity'] = velocity
    player.release_kick()
    player.set_velocity(*velocity, 0.)


def elapsed(context, pending):
    if pending['secondary'] > 0:
        return pending['secondary'] - context.game.secondary_time
    return context.now - pending['started']


def take_restart(context, taker, receiver, pending, ball):
    outlet = pending['target']
    safe_lane = outlet is not None and inward_pass(ball, outlet)
    if receiver is not None and safe_lane:
        move_receiver(context, receiver, pending)
    elif receiver is not None:
        receiver.action = 'support'
        receiver.support()
    ready = receiver is not None and safe_lane and math.dist(position(receiver), outlet) <= RECEIVER_READY
    capped = elapsed(context, pending) >= WAIT_LIMIT
    taker_pos = position(taker)
    infield = taker_pos == clamp_inside_field(context, *taker_pos, margin=STAGE_MARGIN)
    force_clear = (receiver is not None and not safe_lane
                   or capped and not infield
                   or pending['mode'] == 'pass' and receiver is None)
    if force_clear and pending['mode'] == 'pass':
        pending.update(mode='clear', kick_since=None)
    mode = 'clear' if force_clear else pending['mode'] or ('pass' if ready else 'clear' if capped else None)

    target = clear_target(context, ball) if mode == 'clear' or not safe_lane else outlet
    direction = math.atan2(target[1] - ball[1], target[0] - ball[0])
    since = pending['kick_since']
    reset = since is not None and context.now - since >= KICK_ATTEMPT_LIMIT
    if reset:
        pending['kick_since'], pending['reseat_since'] = None, context.now
    reseat = pending['reseat_since']
    stage = approach_target(context, ball, direction, reseat is not None)
    staged = math.dist(taker_pos, stage) <= STAGE_TOLERANCE
    retry_ready = reseat is not None and context.now - reseat >= RESEAT_LIMIT
    if not reset and mode is not None and (mode != 'pass' or infield) and (
        pending['kick_since'] is not None or staged or retry_ready or (capped and reseat is None)
    ):
        if pending['kick_since'] is None:
            pending['kick_since'], pending['mode'] = context.now, mode
        power = CLEAR_POWER if mode == 'clear' else PASS_POWER
        taker.action = 'restart:clear' if mode == 'clear' else 'restart:short_pass'
        taker.kick(direction, power)
    else:
        taker.action = 'restart:approach' if mode else 'restart:wait_partner'
        behind_ball = (taker.pose.x - ball[0]) * math.cos(direction) + (taker.pose.y - ball[1]) * math.sin(direction) < 0
        taker.walk_to(stage, face=direction, avoid_ball=reseat is None or not behind_ball, avoid_robots=True)


def handle(context, players, store):
    game = context.game
    pending = getattr(store, 'own_restart', None)
    if game is None or game.state != GameState.PLAYING or game.stopped:
        store.own_restart = None
        return False
    ours = game.set_play in RESTART_TYPES and game.kicking_team == context.team_id
    free = game.set_play == SetPlay.NONE and game.kicking_team == KICKING_TEAM_NONE
    if not ours and (not free or pending is None or pending['mode'] != 'pass' or pending['kick_since'] is None):
        store.own_restart = None
        return False
    ball = context.ball
    if ours and (pending is None or pending['kind'] != game.set_play or pending['released'] is not None):
        pending = store.own_restart = dict(
            kind=game.set_play, started=context.now, secondary=game.secondary_time,
            origin=None, target=None, taker=None, receiver=None, mode=None, contact=None,
            kick_since=None, reseat_since=None, released=None, side=1, velocity=(0., 0.),
        )
    if ball is None:
        for p in players:
            p.stop()
        return True
    b = ball.x, ball.y
    if pending['origin'] is None:
        pending['origin'] = b
    taker = next((p for p in players if p.id == pending['taker']), None)
    if ours and taker is None and players:
        taker = min(players, key=lambda p: (math.dist(position(p), b), p.id))
        pending.update(taker=taker.id, kick_since=None, reseat_since=None)
    receiver = next((p for p in players if p is not taker and p.id == pending['receiver']), None)
    if ours and receiver is None:
        receiver = next((p for p in players if p is not taker), None)
        if pending['mode'] == 'pass':
            pending['mode'] = 'clear'
            pending['kick_since'] = None
        pending.update(receiver=receiver.id if receiver else None,
                       target=pass_target(context, pending['origin'], receiver) if receiver else None,
                       side=1, velocity=(0., 0.))
    if ours:
        if taker is not None:
            store.normal_attacker = taker.id
            take_restart(context, taker, receiver, pending, b)
        return True
    if receiver is None:
        store.own_restart = None
        return False

    if pending['released'] is None:
        pending['released'] = context.now
    moved = math.dist(b, pending['origin'])
    direction = math.atan2(pending['target'][1] - pending['origin'][1],
                           pending['target'][0] - pending['origin'][0])
    if moved < HANDOFF_DISTANCE:
        if context.now - pending['released'] >= POST_PASS_WINDOW:
            store.own_restart = None
            return False
        if taker is not None:
            taker.stop()
        move_receiver(context, receiver, pending)
        return True
    store.normal_attacker = receiver.id
    if taker is not None:
        taker.action = 'support'
        taker.support()
    receiver.action = 'restart:second_touch'
    if moved >= SHOT_DISTANCE:
        receiver.attack()
        if math.dist(position(receiver), b) <= CONTACT_DISTANCE and pending['contact'] is None:
            pending['contact'] = b
        if pending['contact'] is not None and math.dist(b, pending['contact']) >= SECOND_MOVEMENT:
            store.own_restart = None
    else:
        receiver.kick(direction, PASS_POWER)
    return True
