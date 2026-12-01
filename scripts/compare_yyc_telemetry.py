"""Compare a completed sparring batch with the two yyc_3961 replay analyses."""

import argparse
from collections import Counter, defaultdict
import gzip
import json
from math import dist, hypot
from pathlib import Path
from statistics import mean, median, pstdev


REPLAY = (
    ("Keeper #3 mean x / population SD (m)", "keeper_x", "—", "−5.07 / 0.55"),
    ("Roamer #1 median (x, y) (m)", "median_1", "−1.07 / −0.49", "—"),
    ("Roamer #2 median (x, y) (m)", "median_2", "+1.18 / +1.23", "—"),
    ("#1 within 2 m (%)", "near_1", "40.4", "31.5"),
    ("#2 within 2 m (%)", "near_2", "28.6", "12.5"),
    ("#3 within 2 m (%)", "near_3", "26.3", "—"),
    ("#1 closest on team (%)", "closest_1", "—", "54.5"),
    ("#2 closest on team (%)", "closest_2", "—", "24.9"),
    ("#3 closest on team (%)", "closest_3", "—", "16.9"),
    ("Both roamers within 2 m (%)", "both", "15.1", "1.1"),
    ("#1 attacking third (%)", "third_1", "30.6", "—"),
    ("#2 attacking third (%)", "third_2", "38.0", "—"),
    ("Kick power (command sessions)", "powers", "varied (not quantified)", "#1: 5.5; no short passes"),
    ("Moving walk speed median (m/s)", "speed", "—", "~0.8 commanded"),
    ("Own throw-in first-touch min / median / max (s)", "throw_times", "— / 10.81 / —", "3.7 / — / 13.2"),
    ("All own restarts first-touch min / median / max (s)", "restart_times", "—", "—"),
    ("Opponent restart press median distance (m)", "press", "—", "~2"),
    ("Opponent restart barrier median distance (m)", "barrier", "—", "2–2.5"),
)


def restart_touches(events, side):
    """Return (set play, first-touch seconds or None) for each own attempt."""
    pending = None
    for event in events:
        kind = event["type"]
        game = event.get("game") or {}
        outcome = event.get("outcome") or {}
        play = game.get("setPlay")
        time = event.get("simTime")
        active = play not in {None, "noSetPlay", "kickOff"} and game.get("kickingSide") == side
        if time is None:
            continue
        if pending is not None:
            pending_play, start = pending
            touch = kind == "ball_touch" and (event.get("actor") or {}).get("side") == side
            released = kind == "ball_free" and outcome.get("reason") == "kicking_side_touch"
            if (active and play == pending_play and not game.get("stopped") and touch) or released:
                yield pending_play, time - start
                pending = None
            elif not active or play != pending_play or kind in {"set_play_expired", "set_play_retake"}:
                yield pending_play, None
                pending = None
        if active and not game.get("stopped") and kind.endswith("_start") and outcome.get("setPlay") == play:
            if pending is not None:
                yield pending[0], None
            pending = play, time
    if pending is not None:
        yield pending[0], None


def compare(matches):
    """Pool complete open-play poses; keep restart attempts and kick sessions distinct."""
    coordinates = defaultdict(list)
    near, closest, powers = Counter(), Counter(), Counter()
    press = defaultdict(list)
    speeds, attempts = [], []
    frames = both = 0
    for telemetry, events, side in matches:
        previous = {}
        for frame in telemetry:
            ball = frame["ball"]
            robots = frame["robots"]
            current = {}
            for robot in robots:
                ident = robot["id"]
                kick = robot.get("kick")
                if kick is not None:
                    current[ident] = kick["power"]
                    if previous.get(ident) != kick["power"]:
                        powers[kick["power"]] += 1
                velocity = robot.get("velocity")
                if velocity and (speed := hypot(*velocity[:2])) > 0:
                    speeds.append(speed)
                if ball is not None and robot["pose"] is not None and frame["phase"] == "opponent_restart":
                    if robot["role"] in {"press", "barrier"}:
                        press[robot["role"]].append(dist(robot["pose"][:2], ball))
            previous = current
            if ball is None or frame["phase"] != "open":
                continue
            positions = {r["id"]: r["pose"][:2] for r in robots if r["pose"] is not None}
            if positions.keys() != {1, 2, 3}:
                continue
            distances = {ident: dist(p, ball) for ident, p in positions.items()}
            closest[min(distances, key=lambda ident: (distances[ident], ident))] += 1
            for ident, p in positions.items():
                coordinates[ident].append(p)
                near[ident] += distances[ident] <= 2
            both += distances[1] <= 2 and distances[2] <= 2
            frames += 1
        attempts.extend(restart_touches(events, side))

    def percent(value):
        return 100 * value / frames if frames else None

    def times(values):
        return (min(values), median(values), max(values)) if values else None

    keeper_x = [p[0] for p in coordinates[3]]
    touched = [time for _, time in attempts if time is not None]
    throws = [time for play, time in attempts if play == "throwIn" and time is not None]
    result = dict(
        frames=frames, both=percent(both), powers=dict(powers),
        keeper_x=(mean(keeper_x), pstdev(keeper_x)) if keeper_x else None,
        speed=median(speeds) if speeds else None,
        press=median(press["press"]) if press["press"] else None,
        barrier=median(press["barrier"]) if press["barrier"] else None,
        throw_times=times(throws), restart_times=times(touched),
        attempts=len(attempts), touched=len(touched), throws=len(throws),
    )
    for ident in (1, 2, 3):
        result[f"near_{ident}"] = percent(near[ident])
        result[f"closest_{ident}"] = percent(closest[ident])
        result[f"median_{ident}"] = tuple(map(median, zip(*coordinates[ident]))) if frames else None
        result[f"third_{ident}"] = percent(sum(p[0] > 7 / 3 for p in coordinates[ident]))
    return result


def rows(file):
    return (json.loads(line) for line in file if line.strip())


def load_batch(batch):
    consolidated = batch / "consolidated-summary.json"
    summaries = json.loads((consolidated if consolidated.exists() else batch / "summary.json").read_text())
    finished = [row for row in summaries if row["status"] == "finished"]
    if not finished:
        raise ValueError(f"{batch}: no completed matches")
    for row in finished:
        path = batch.parent / row.get("batch", batch.name) / row["match"]
        side = {"home": "away", "away": "home"}[row["side"]]
        with gzip.open(path / "opponent-telemetry.jsonl.gz", "rt") as telemetry, (path / "events.jsonl").open() as events:
            yield rows(telemetry), rows(events), side


def display(value):
    if value is None or value == {}:
        return "—"
    if isinstance(value, tuple):
        return " / ".join(display(v) for v in value)
    if isinstance(value, dict):
        return ", ".join(f"{key:g}: {count}" for key, count in sorted(value.items()))
    return f"{value:.2f}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch", type=Path, help="Batch directory containing summary.json")
    args = parser.parse_args()
    try:
        observed = compare(load_batch(args.batch))
    except (ValueError, OSError, EOFError, KeyError) as exc:
        parser.error(str(exc))
    print(f"Open-play frames with all 3 poses and ball: {observed['frames']}")
    print(f"Own non-kickoff restarts released by touch: {observed['touched']}/{observed['attempts']} "
          f"({observed['throws']} throw-ins released)")
    print("| Metric | Sparring | yyc c898d46c | yyc f3dd1330 |\n|---|---:|---:|---:|")
    for label, key, c898, f3dd in REPLAY:
        print(f"| {label} | {display(observed[key])} | {c898} | {f3dd} |")
    print("\nPosition/proximity metrics use open play. f3dd1330 uses <2 m; local and c898d46c use ≤2 m.")
    print("Kick sessions are contiguous command frames, not physical touches. Restart times use referee sim time.")


if __name__ == "__main__":
    main()
