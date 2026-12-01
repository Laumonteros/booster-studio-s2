"""Clasifica goles y mide progresión en una tanda completa contra el sparring yyc."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
from dataclasses import dataclass
import gzip
import json
from math import dist, hypot, isfinite
from pathlib import Path
from statistics import median


THIRD = 7 / 3
GOAL_LINE = 7 + 0.05 / 2 + 0.11
GOAL_MOUTH = 2.6 / 2 - 0.11
RESTART_SECONDS = 10
EARLY_CUT_SECONDS = 1.5
EARLY_CUT_TRAVEL = 1
COUNTER_SECONDS = 10
KEEPER_SECONDS = 2
KEEPER_DISTANCE = 0.65
KEEPERS = (1, 3)
CATEGORIES = ("Reposición", "Contraataque", "Arquero: indicio", "Juego abierto")
RESTARTS = {
    "kickOffAfterConceding": "Centro tras conceder",
    "kickOff": "Otro saque de centro",
    "throwIn": "Lateral",
    "goalKick": "Saque de arco",
    "cornerKick": "Córner",
    "directFreeKick": "Tiro libre directo",
    "indirectFreeKick": "Tiro libre indirecto",
    "penaltyKick": "Penal",
}
LOSS_TYPES = ("Corte temprano", "Toque rival posterior", "Otro toque rival", "Sin toque rival")


@dataclass(frozen=True)
class Touch:
    at: float
    side: int
    player: int
    ball: tuple | None


def classify(side, at, release, touches, keeper_distance, team="main"):
    """Sides: 0 = candidate (+x attacking), 1 = sparring (−x attacking).

    Precedence: confirmed restart, fast turnover, keeper indicator, other
    open play. A touch is a referee side transition, not inferred possession.
    """
    attack = 1 if side == 0 else -1
    if release is not None:
        released_at, owner, play = release
        if 0 <= at - released_at <= RESTART_SECONDS:
            owner_name = (team, "sparring")[owner]
            return CATEGORIES[0], f"{play} de {owner_name}, liberado {at - released_at:.1f} s antes"

    if len(touches) >= 2:
        lost, won = touches[-2:]
        if (lost.side != side and won.side == side and lost.ball is not None and won.ball is not None
                and attack * lost.ball[0] < 0 and attack * won.ball[0] < 0
                and 0 <= at - lost.at <= COUNTER_SECONDS):
            return CATEGORIES[1], (
                f"cambio de lado en x={won.ball[0]:+.1f}; último toque defensor "
                f"en x={lost.ball[0]:+.1f}, {at - lost.at:.1f} s antes"
            )

    if touches:
        last = touches[-1]
        if (last.side != side and last.player == KEEPERS[last.side] and last.ball is not None
                and attack * last.ball[0] >= 5 and 0 <= at - last.at <= KEEPER_SECONDS):
            return CATEGORIES[2], f"último toque del arquero #{last.player} a {at - last.at:.1f} s del cruce"
    if keeper_distance is not None and keeper_distance <= KEEPER_DISTANCE:
        return CATEGORIES[2], f"pasó a {keeper_distance:.2f} m del arquero rival en planta"
    return CATEGORIES[3], "sin reposición reciente, contraataque rápido ni indicio de arquero"


def restart_loss(released_at, ball_at_release, touches):
    rival = next((touch for touch in touches if touch.side == 1 and touch.at >= released_at), None)
    if rival is None:
        return LOSS_TYPES[3], None
    elapsed = rival.at - released_at
    if elapsed > EARLY_CUT_SECONDS:
        return LOSS_TYPES[1], rival
    if ball_at_release is not None and rival.ball is not None and dist(ball_at_release, rival.ball) >= EARLY_CUT_TRAVEL:
        return LOSS_TYPES[0], rival
    return LOSS_TYPES[2], rival


def rows(stream):
    return (json.loads(line) for line in stream if line.strip())


def is_dead_ball(event):
    kind = event["type"]
    return (kind.endswith("_setup") or kind in {
        "goal", "goal_disallowed_indirect", "match_finished", "ball_placement_started",
        "set_play_retake", "set_play_expired",
    } or kind == "state_changed" and event["game"].get("stopped"))


class Match:
    def __init__(self, path, candidate_side, wall_offset, team):
        self.events = [event for event in rows((path / "events.jsonl").read_text().splitlines())
                       if event["simTime"] is not None]
        self.side = {candidate_side: 0, {"home": "away", "away": "home"}[candidate_side]: 1}
        self.team = team
        self.sim_times = [event["simTime"] for event in self.events]
        self.walls = [event["wallTime"] - wall_offset for event in self.events]
        self.frames = []
        self.roles = {}
        with gzip.open(path / "opponent-telemetry.jsonl.gz", "rt") as stream:
            for row in rows(stream):
                ball = row["ball"]
                if ball is not None:
                    keeper = next(robot["pose"] for robot in row["robots"] if robot["id"] == 3)
                    self.frames.append((row["time"], (-ball[0], -ball[1]), row["phase"],
                                        None if keeper is None else (-keeper[0], -keeper[1])))
                    roles = {robot["id"]: robot["role"] for robot in row["robots"]
                             if robot["role"] in {"press", "barrier"}}
                    if roles:
                        self.roles[row["time"]] = roles
        self.times = [frame[0] for frame in self.frames]

    @staticmethod
    def interpolate(x, xs, ys):
        i = bisect_right(xs, x)
        if i == 0:
            return ys[0]
        if i == len(xs):
            return ys[-1]
        return ys[i - 1] + (ys[i] - ys[i - 1]) * (x - xs[i - 1]) / (xs[i] - xs[i - 1])

    def sample(self, wall):
        i = bisect_left(self.times, wall)
        frame = min(self.frames[max(0, i - 1):i + 1], key=lambda f: abs(f[0] - wall), default=None)
        return frame if frame is not None and abs(frame[0] - wall) <= 0.25 else None

    def between(self, start, end):
        return self.frames[bisect_left(self.times, start):bisect_right(self.times, end)]

    def goal(self, index, side, release, release_frame, touches, dead_at):
        attack = 1 if side == 0 else -1
        wall = self.walls[index]
        at = self.sim_times[index]

        def inside(frame):
            return attack * frame[1][0] >= GOAL_LINE and abs(frame[1][1]) < GOAL_MOUTH

        nearby = self.between(max(wall - 4, dead_at), wall + 0.5)
        crossing = None
        for frame in nearby:
            if inside(frame):
                if crossing is None:
                    crossing = frame
            else:
                # Prefer the entry into the final in-goal sequence over any
                # earlier excursion (e.g. from behind the net).
                if crossing is not None and frame[0] > wall:
                    break
                crossing = None
        if crossing is not None:
            wall = crossing[0]
            at = min(at, self.interpolate(wall, self.walls, self.sim_times))
        start = self.interpolate(at - KEEPER_SECONDS, self.sim_times, self.walls)
        # The candidate's keeper has no pose stream; do not substitute a fixed pose.
        keeper = min((dist(ball, pose) for _, ball, _, pose in self.between(max(start, dead_at), wall)
                      if side == 0 and crossing is not None and pose is not None and ball[0] >= 5),
                     default=None)
        pre_goal = [touch for touch in touches if touch.at <= at]
        category, evidence = classify(side, at, release, pre_goal, keeper, self.team)
        mechanism = None
        if category == CATEGORIES[0] and side == 1 and release[1] == 0:
            start_ball = release_frame[1] if release_frame is not None else None
            mechanism, rival = restart_loss(release[0], start_ball, pre_goal)
            evidence += f"; {mechanism.lower()}"
            if rival is not None:
                evidence += f": #{rival.player} a {rival.at - release[0]:.2f} s del saque"
                if rival.ball is not None:
                    evidence += f" en ({rival.ball[0]:+.2f}, {rival.ball[1]:+.2f}) m"
                if release_frame is not None:
                    before = self.sample(release_frame[0] - 0.4)
                    if before is not None:
                        role = self.roles.get(before[0], {}).get(rival.player)
                        if role is not None:
                            evidence += ", " + {"press": "presionante", "barrier": "segunda barrera"}[role] + " antes del saque"
        if category == CATEGORIES[3]:
            start = max(dead_at, self.interpolate(at - 8, self.sim_times, self.walls))
            recent = [ball for _, ball, phase, _ in self.between(start, wall) if phase == "open"]
            if recent:
                deep = sum(attack * ball[0] > THIRD for ball in recent)
                pressure = "presión sostenida" if 2 * deep >= len(recent) else "sin presión sostenida"
                evidence = (f"{pressure}: balón en tercio de ataque en {deep}/{len(recent)} cuadros "
                            "(hasta 8 s de simulación)")
        if crossing is not None:
            evidence += f"; cruce y={crossing[1][1]:+.2f} m"
        else:
            evidence += "; cruce no localizado, reloj del árbitro"
        return category, evidence, crossing is not None, mechanism

    def territory(self, stats, last_main_windows):
        i = 0
        for left, right in zip(self.frames, self.frames[1:]):
            wall, ball, phase, _ = left
            delta = right[0] - wall
            if phase != "open" or not 0 < delta <= 0.25:
                continue
            while i < len(last_main_windows) and last_main_windows[i][1] <= wall:
                i += 1
            stats["open"] += delta
            stats["attack_third"] += delta * (ball[0] > THIRD)
            stats["defense_third"] += delta * (ball[0] < -THIRD)
            if i < len(last_main_windows) and last_main_windows[i][0] <= wall:
                stats["main_last_touch"] += delta
                stats["main_last_touch_attack_third"] += delta * (ball[0] > THIRD)

    def analyze(self, stats, keeper_depths, keeper_distances, released):
        release = release_frame = release_type = restart = pending = kickoff_after = None
        touches, goals, windows = [], [], []
        dead_at = self.walls[0]
        for i, event in enumerate(self.events):
            kind, at, wall = event["type"], self.sim_times[i], self.walls[i]
            game, outcome = event.get("game") or {}, event.get("outcome") or {}
            owner = self.side.get(game.get("kickingSide"))
            if owner is not None and game.get("setPlay") not in (None, "noSetPlay"):
                restart = owner, game["setPlay"]
            if kind == "ball_free" and outcome.get("reason") == "kicking_side_touch" and restart is not None:
                release = at, *restart
                release_frame = self.sample(wall)
                release_type = restart[1]
                if release_type == "kickOff":
                    if kickoff_after == restart[0]:
                        release_type = "kickOffAfterConceding"
                    kickoff_after = None
                if restart[0] == 0:
                    released[release_type] += 1
                restart = None
            actor = event.get("actor") or {}
            side = self.side.get(actor.get("side"))
            touch_event = kind == "ball_touch" and side is not None
            if pending is not None and (touch_event or is_dead_ball(event)):
                start_wall, start_sim, ball = pending
                windows.append((start_wall, wall))
                cutoff = min(wall, self.interpolate(start_sim + 1, self.sim_times, self.walls))
                initial = self.between(start_wall, cutoff)
                if not initial or initial[-1][0] - start_wall < 0.10:
                    stats["unobservable"] += 1
                else:
                    stats["observable"] += 1
                    forward = any(
                        b[0] - ball[0] >= 1 and b[0] - ball[0] >= 0.5 * hypot(b[0] - ball[0], b[1] - ball[1])
                        for _, b, phase, _ in initial if phase == "open"
                    )
                    if forward:
                        stats["forward"] += 1
                        stats["goal_zone"] += any(
                            b[0] >= 5.5 and abs(b[1]) <= 1.3
                            for _, b, phase, _ in self.between(start_wall, wall) if phase == "open"
                        )
                        if touch_event and side == 1:
                            stats["keeper_end" if actor.get("playerNumber") == 3 else "roamer_end"] += 1
                        elif kind == "goal" and side == 0:
                            stats["goal_end"] += 1
                        elif outcome.get("reason") == "ball_out":
                            stats["out_end"] += 1
                        else:
                            stats["other_end"] += 1
                pending = None
            if touch_event:
                frame = self.sample(wall)
                ball = frame[1] if frame else None
                touches.append(Touch(at, side, actor["playerNumber"], ball))
                if side == 0 and game.get("setPlay") == "noSetPlay" and not game.get("stopped"):
                    stats["main_touch"] += 1
                    if ball is None:
                        stats["unobservable"] += 1
                    else:
                        pending = wall, at, ball
                        stats["located_touch"] += 1
                        stats["attack_touch"] += ball[0] > THIRD
                        if ball[0] > THIRD and frame[3] is not None:
                            keeper_depths.append(7 - frame[3][0])
                            keeper_distances.append(dist(ball, frame[3]))
            if kind == "goal":
                category, evidence, crossing, mechanism = self.goal(i, side, release, release_frame, touches, dead_at)
                elapsed = round(600 - event["timing"]["timeRemaining"])
                goals.append((side, f"{elapsed // 60:02}:{elapsed % 60:02}", category,
                              evidence, crossing, release_type, mechanism))
                kickoff_after = 1 - side
            if is_dead_ball(event):
                dead_at = wall
                release, touches = None, []
                if kind in ("goal", "match_finished", "set_play_expired", "set_play_retake"):
                    restart = None
        self.territory(stats, windows)
        return goals


def render(batch, wall_offset, team):
    summary = json.loads((batch / "consolidated-summary.json").read_text())
    if not summary:
        raise ValueError("resumen vacío")
    stats, totals = Counter(), Counter()
    released, restart_losses = Counter(), Counter()
    keepers, keeper_distances = [], []
    tables = [[], []]
    for row in summary:
        name = row["match"]
        path = batch.parent / row.get("batch", batch.name) / name
        goals = Match(path, row["side"], wall_offset, team).analyze(stats, keepers, keeper_distances, released)
        if (sum(side == 0 for side, *_ in goals), sum(side == 1 for side, *_ in goals)) != (
            row["goals_for"], row["goals_against"]
        ):
            raise ValueError(f"{name}: los eventos no cuadran con el marcador")
        for side, clock, category, evidence, crossing, play, mechanism in goals:
            totals[side, category] += 1
            totals[side, "cruces"] += crossing
            totals[side, "goles"] += 1
            if row["outcome"] == "loss":
                totals[side, category, "derrotas"] += 1
            if mechanism is not None:
                restart_losses[play, mechanism] += 1
            tables[side].append(f"| {name} | {clock} | {category} | {evidence} |")
    for column, table in zip((f"A favor de {team}", f"En contra de {team}"), tables):
        print(f"### {column}\n\n| Partido | Reloj | Categoría | Evidencia |\n|---|---:|---|---|")
        print("\n".join(table), end="\n\n")
    print("| Categoría | A favor | En contra | En contra en derrotas |\n|---|---:|---:|---:|")
    for category in CATEGORIES:
        print(f"| {category} | {totals[0, category]} | {totals[1, category]} | {totals[1, category, 'derrotas']} |")
    print(f"\n### Goles recibidos a ≤10 s de una reposición de {team}\n")
    print("| Reposición | Liberadas | Goles | " + " | ".join(LOSS_TYPES) + " |")
    print("|---|" + "---:|" * (2 + len(LOSS_TYPES)))
    for play in dict.fromkeys((*RESTARTS, *released)):
        counts = [restart_losses[play, loss] for loss in LOSS_TYPES]
        print(f"| {RESTARTS.get(play, play)} | {released[play]} | {sum(counts)} | "
              + " | ".join(map(str, counts)) + " |")
    print()
    for side in (0, 1):
        print(f"Cruces localizados ({('a favor', 'en contra')[side]}): "
              f"{totals[side, 'cruces']}/{totals[side, 'goles']}")
    def share(top, bottom):
        return f"{100 * stats[top] / stats[bottom]:.1f} %" if stats[bottom] else "—"

    print(f"Balón en juego abierto: {share('attack_third', 'open')} en tercio ofensivo, "
          f"{share('defense_third', 'open')} en el propio.")
    print(f"Con último toque abierto de {team}: {share('main_last_touch_attack_third', 'main_last_touch')} "
          "en tercio ofensivo.")
    print(f"Toques abiertos de {team}: {stats['attack_touch']}/{stats['located_touch']} localizados en el "
          f"tercio ofensivo ({stats['main_touch']} toques en total).")
    print(f"Avances hacia el arco: {stats['forward']}/{stats['observable']} ventanas observables; "
          f"{stats['goal_zone']} alcanzaron la zona frontal ({stats['unobservable']} sin ventana suficiente).")
    print(f"Fin de los avances: arquero {stats['keeper_end']}; roamers {stats['roamer_end']}; "
          f"balón fuera {stats['out_end']}; gol de {team} {stats['goal_end']}; otro {stats['other_end']}.")
    if keepers:
        print(f"Arquero rival, {len(keepers)} toques de {team} en tercio ofensivo: mediana "
              f"{median(keepers):.2f} m delante de su línea, {median(keeper_distances):.2f} m del balón")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch", type=Path, help="directorio de una tanda con consolidated-summary.json")
    parser.add_argument("--team", help="nombre del candidato (por defecto, inferido del directorio)")
    parser.add_argument("--wall-offset", type=float, required=True,
                        help="epoch − monotonic del host durante la grabación, en segundos")
    args = parser.parse_args()
    if not isfinite(args.wall_offset):
        parser.error("--wall-offset debe ser finito")
    try:
        batch = args.batch.resolve()
        render(batch, args.wall_offset, args.team or batch.name.removesuffix("-vs-yyc"))
    except (OSError, ValueError, KeyError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
