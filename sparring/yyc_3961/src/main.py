"""Local benchmark sparring agent entry point."""

import json
import os
from math import atan2, dist
from queue import Full, Queue
from threading import Thread

from booster_agent_framework import AgentBase

from .framework.agent import SoccerAgentMixin
from .player import Player
from .tactics import (KEEPER, KICK_POWER, KICK_RANGE, keeper_target, open_support, phase,
                      pick_chaser, restart_direction, restart_slots, stagger, walk_velocity)


def point(pose):
    return pose.x, pose.y


class Telemetry:
    def __init__(self):
        self.queue = Queue(maxsize=256)
        path = os.environ.get("YYC_TELEMETRY_FILE")
        self.enabled = bool(path)
        if path:
            Thread(target=self.write, args=(path,), daemon=True).start()

    def write(self, path):
        with open(path, "w", buffering=1) as file:
            while True:
                file.write(json.dumps(self.queue.get(), separators=(",", ":")) + "\n")

    def emit(self, context, current, ball, records):
        if not self.enabled:
            return
        game = context.game
        try:
            self.queue.put_nowait(dict(time=context.now, phase=current, ball=ball, robots=records,
                                      state=None if game is None else game.state.name,
                                      set_play=None if game is None else game.set_play.name,
                                      secondary=None if game is None else game.secondary_time,
                                      kicking_team=None if game is None else game.kicking_team))
        except Full:
            pass


class SoccerSimAgent(SoccerAgentMixin, AgentBase):
    player_class = Player

    def init_store(self, store):
        store.previous_phase = None
        store.chaser = None
        store.taker = None
        store.press_id = 2
        store.telemetry = Telemetry()

    @staticmethod
    def play(context, players, store):
        current = phase(context.game, context.team_id)
        previous = store.previous_phase
        changed = current != previous
        store.previous_phase = current
        if changed:
            store.chaser = store.taker = None
            if current in {"opponent_restart", "opponent_kickoff"}:
                store.press_id = 3 - store.press_id

        ball = None if context.ball is None else point(context.ball)
        length, width = context.field.length / 2, context.field.width / 2
        active = {}
        records = {}
        for player in players:
            p = player.pose
            records[player.id] = dict(id=player.id, pose=None if p is None else (*point(p), p.theta),
                                      role="unavailable", velocity=None, kick=None)
            if player.ensure_ready() and not player.is_penalized and p is not None:
                active[player.id] = player
            elif player.is_penalized or p is None:
                player.stop()

        def move(robot, target, role, avoid=None, face=None):
            player = active[robot]
            p = player.pose
            velocity = walk_velocity(point(p), p.theta, target, face or ball or (0, 0), avoid)
            player.release_kick()
            player.set_velocity(*velocity)
            player.action = role
            records[robot].update(role=role, velocity=velocity)

        def attack(robot, role, direction):
            player = active[robot]
            limit = KICK_RANGE + (0.45 if player.is_kicking else 0)
            if dist(point(player.pose), ball) <= limit:
                player.kick(direction, KICK_POWER)
                player.action = role
                records[robot].update(role=role, kick=dict(direction=direction, power=KICK_POWER))
            else:
                move(robot, ball, role)

        poses = {robot: point(p.pose) for robot, p in active.items()}
        if current == "stopped" or (ball is None and current != "ready"):
            for robot, player in active.items():
                player.stop()
                records[robot].update(role="stopped", velocity=(0, 0, 0))
        elif current == "ready":
            ours = context.game.kicking_team == context.team_id
            targets = {1: (-0.65, 0) if ours else (-2.1, -0.7), 2: (-2.7, 1.35),
                       KEEPER: keeper_target(None, length)}
            for robot in active:
                move(robot, targets[robot], "ready", face=(0, 0))
        elif current in {"opponent_restart", "opponent_kickoff"}:
            opponents = [point(r.pose) for r in context.opponents.values() if r.pose is not None]
            opponents.sort(key=lambda p: dist(p, ball))
            receiver = next((p for p in opponents[1:] if dist(p, ball) < 5), None)
            front, back = restart_slots(ball, receiver, length, width)
            roamers = active.keys() - {KEEPER}
            press = store.press_id if store.press_id in roamers else next(iter(roamers), None)
            for robot in roamers:
                role, target = ("press", front) if robot == press else ("barrier", back)
                move(robot, target or stagger(robot, ball, length, width), role, ball)
            if KEEPER in active:
                move(KEEPER, keeper_target(ball, length), "keeper", ball)
        elif current in {"our_restart", "our_kickoff"}:
            eligible = poses if current == "our_restart" and ball[0] < -length + 2.8 else {
                robot: p for robot, p in poses.items() if robot != KEEPER
            }
            if store.taker not in eligible:
                store.taker = min(eligible, key=lambda robot: dist(eligible[robot], ball), default=None)
            direction = restart_direction(ball, length, width, current == "our_kickoff")
            for robot in active:
                if robot == store.taker:
                    attack(robot, "restart_taker", direction)
                elif robot == KEEPER:
                    move(robot, keeper_target(ball, length), "keeper")
                else:
                    move(robot, stagger(robot, ball, length, width), "support", ball)
        else:
            release = previous in {"opponent_restart", "opponent_kickoff"}
            store.chaser = pick_chaser(poses, ball, length, store.chaser, release)
            for robot in active:
                if robot == store.chaser:
                    attack(robot, "keeper_clear" if robot == KEEPER else "attack", atan2(-ball[1], length - ball[0]))
                elif robot == KEEPER:
                    move(robot, keeper_target(ball, length), "keeper")
                else:
                    move(robot, open_support(robot, ball, length, width), "support", ball)

        store.telemetry.emit(context, current, ball, list(records.values()))
