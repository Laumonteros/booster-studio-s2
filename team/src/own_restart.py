"""Quick clearances for our kick-ins and goal kicks."""
import math
from dataclasses import dataclass

from .field_params import (
    RESTART_APPROACH_M, RESTART_FALLBACK_M, RESTART_FIELD_MARGIN_M,
    RESTART_KICK_POWER, RESTART_KICK_RETRY_S, RESTART_PREPARE_S,
    RESTART_RESEAT_M, RESTART_RESEAT_S, RESTART_STAGE_TOL_M, RESTART_SUPPORT_INSET_M,
    RESTART_UP_LINE_M, RESTART_WIDE_INSET_M,
)
from .field_utils import clamp_inside_field
from .framework.types import SetPlay


@dataclass
class Restart:
    kind: SetPlay
    started: float
    clock: int
    taker: int | None = None
    kick_since: float | None = None
    reseat_since: float | None = None


def clearance_target(context, origin):
    x, y = origin
    side = 1 if y >= 0 else -1
    wide_y = side * (context.field.width / 2 - RESTART_WIDE_INSET_M)
    far_end = context.field.length / 2 - RESTART_FIELD_MARGIN_M
    # Leave space for an up-the-line kick even from the attacking corner.
    step = RESTART_UP_LINE_M if far_end - x >= RESTART_UP_LINE_M / 2 else -RESTART_UP_LINE_M
    return clamp_inside_field(context, x + step, wide_y, margin=RESTART_FIELD_MARGIN_M)


def clear(context, players, store):
    game = context.game
    pending = getattr(store, 'own_restart', None)
    if pending is None or pending.kind != game.set_play:
        pending = store.own_restart = Restart(game.set_play, context.now, game.secs_remaining)
    if context.ball is None:
        for player in players:
            player.action = 'restart:no_ball'
            player.stop()
        return pending.taker
    if not players:
        return None

    ball = context.ball.x, context.ball.y

    def position(player):
        return player.pose.x, player.pose.y

    taker = next((p for p in players if p.id == pending.taker), None)
    if taker is None:
        taker = min(players, key=lambda p: (math.dist(position(p), ball), p.id))
        pending.taker, pending.kick_since, pending.reseat_since = taker.id, None, None

    target = clearance_target(context, ball)
    direction = math.atan2(target[1] - ball[1], target[0] - ball[0])
    dx, dy = math.cos(direction), math.sin(direction)
    reset_kick = pending.kick_since is not None and context.now - pending.kick_since >= RESTART_KICK_RETRY_S
    if reset_kick:
        pending.kick_since, pending.reseat_since = None, context.now
    behind = RESTART_APPROACH_M if pending.reseat_since is None else RESTART_RESEAT_M
    stage = clamp_inside_field(
        context, ball[0] - behind * dx, ball[1] - behind * dy,
        margin=RESTART_FIELD_MARGIN_M,
    )
    distance = math.dist(position(taker), ball)
    staged = math.dist(position(taker), stage) <= RESTART_STAGE_TOL_M
    elapsed = max(context.now - pending.started, pending.clock - game.secs_remaining)
    reseat_waited = pending.reseat_since is None or context.now - pending.reseat_since >= RESTART_RESEAT_S
    fallback = elapsed >= RESTART_PREPARE_S and distance <= RESTART_FALLBACK_M and reseat_waited

    if not reset_kick and (pending.kick_since is not None or staged or fallback):
        if pending.kick_since is None:
            pending.kick_since = context.now
        taker.action = 'restart:clear_fallback' if fallback and not staged else 'restart:clear'
        taker.kick(direction, RESTART_KICK_POWER)
    else:
        taker.action = 'restart:approach'
        rx, ry = taker.pose.x - ball[0], taker.pose.y - ball[1]
        avoid_ball = pending.reseat_since is None or rx * dx + ry * dy >= 0
        taker.walk_to(stage, face=direction, avoid_ball=avoid_ball, avoid_robots=True)

    for player in players:
        if player is not taker:
            player.action = 'restart:outlet'
            player.move_to_position((
                target[0], math.copysign(abs(target[1]) - RESTART_SUPPORT_INSET_M, target[1]),
            ))
    return taker.id
