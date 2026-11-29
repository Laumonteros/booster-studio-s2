# Quick own restarts vs the official sample

**Did not beat main on points per match:** 1.188 vs 2.094 (-0.906). No own throw-in or goal-kick expired in this batch.

| Strategy | Full matches | W/D/L | Goals for–against | Penalties for–against | PPM |
|---|---:|---:|---:|---:|---:|
| [Main (pooled)](../ball-prediction/REPORT.md) | 32 | 21/4/7 | 75–50 | 17–17 | 2.094 |
| Quick restarts | 16 | 4/7/5 | 33–31 | 10–11 | 1.188 |

This is a comparison against a historical pool, not a paired trial. The 16 new games used the vendored official sample at `36f0d615af6fd5f7d5475570e27daa3b3ec97632`, alternating Capushi home/away, with two workers. Only referee-finalized `time_expired` games with 600 s regulation count. Strategy: `bf48b7d1`; team package SHA-256: `3ec84073b8e2f20e52a9796e31cfbd7d40fdf1419f5e624af4d4ea84978b7132`.

## Own restart timings

Timing is in simulation seconds from the referee's unpaused `throw_in_start` or `goal_kick_start` (after placement) to the first referee-logged touch by the kicking side. This measures physical contact, not when the strategy requests the kick; the referee does not distinguish a deliberate kick from incidental contact. Expirations, retakes, interruptions and games ending during an attempt are reported separately, not included in median/range. The tournament replay's roughly 20 s throw-in median is from a different opponent and is not the local main control.

In match 08, the referee freed the ball with reason `kicking_side_touch` at 0.84 s but did not log a separate `ball_touch` event, so that goal kick is marked interrupted for timing purposes. The 0.04 s goal-kick contact in match 03 is recorded as 0.0 s in the one-decimal table.

| Strategy | Restart | Attempts | First touches | Expired | Other endings | Median | Range | Touches <10 s |
|---|---|---:|---:|---:|---|---:|---:|---:|
| Main | throw-in | 48 | 33 | 12 | 3 match ended | 13.74 s | 4.04–40.08 s | 5/33 |
| Main | goal kick | 145 | 137 | 2 | 2 interrupted, 4 match ended | 5.50 s | 2.72–35.14 s | 125/137 |
| Quick restarts | throw-in | 16 | 15 | 0 | 1 match ended | 5.57 s | 3.98–10.47 s | 14/15 |
| Quick restarts | goal kick | 78 | 77 | 0 | 1 interrupted | 4.73 s | 0.04–12.10 s | 76/77 |

## Per-match record

Penalties are referee `penalty` events, not warnings. Each timing cell lists every attempt of that type in order; — means no attempt. Match 09's first run failed before kickoff because the sample did not activate. The completed retry reused the same home slot and package.

| Match | Side | Result (Capushi–sample) | Penalties (CAP–sample) | Throw-ins (s) | Goal kicks (s) |
|---|---|---|---|---|---|
| batch-01/match-01 | home | 1–1 (draw) | 1–1 | — | 5.1, 4.6 |
| batch-01/match-02 | away | 5–1 (win) | 1–4 | 4.4, 4.0 | 7.1, 5.1, 5.4, 4.7, 3.5, 5.8, 5.1 |
| batch-01/match-03 | home | 2–2 (draw) | 1–1 | 5.8 | 4.4, 5.8, 0.0, 2.8, 4.3, 4.5, 4.2 |
| batch-01/match-04 | away | 3–1 (win) | 1–0 | — | 2.6, 4.3, 2.9, 5.3, 5.3, 8.8, 3.3, 4.0 |
| batch-01/match-05 | home | 2–2 (draw) | 0–0 | — | 5.3, 6.4, 3.6, 4.2, 4.3 |
| batch-01/match-06 | away | 2–2 (draw) | 0–0 | — | 7.3, 5.0, 8.4, 7.1 |
| batch-01/match-07 | home | 3–3 (draw) | 0–1 | 5.3 | 5.7, 4.1, 4.7, 4.4, 5.4, 6.4 |
| batch-01/match-08 | away | 3–1 (win) | 1–1 | 4.2, 4.9 | 2.4, 6.4, 2.4, 3.7, 4.0, 6.8, interrupted, 2.6, 3.9, 5.3 |
| retry-01/match-09 | home | 2–3 (loss) | 0–1 | 6.3 | 5.0 |
| batch-01/match-10 | away | 0–1 (loss) | 1–1 | 6.4 | 4.9, 5.6, 2.5 |
| batch-01/match-11 | home | 2–2 (draw) | 1–0 | — | 4.6, 7.1, 4.0 |
| batch-01/match-12 | away | 1–3 (loss) | 2–0 | — | 3.3, 5.2, 4.8, 5.8, 6.1, 3.8, 4.5, 8.8, 5.8 |
| batch-01/match-13 | home | 1–3 (loss) | 1–1 | 6.3, 4.9, match ended | 3.8 |
| batch-01/match-14 | away | 3–2 (win) | 0–0 | 6.1, 4.9 | 3.6, 3.0, 4.8, 3.6, 5.6 |
| batch-01/match-15 | home | 2–2 (draw) | 0–0 | 6.5, 10.5, 5.6 | 12.1, 4.6 |
| batch-01/match-16 | away | 1–2 (loss) | 0–0 | — | 7.3, 6.3, 1.3, 4.0, 5.0 |

## Review observations

Action telemetry was available for 16/16 games and matched 93/94 own restart attempts (16 throw-ins).

- **Corner throw-ins:** None occurred within 1.5 m of an end line and 1 m of the touchline. This batch therefore did not exercise the reported near-identical retry position.
- **Outlet inactivity:** One attacking throw-in had an outlet target within 3 m of the ball, and the outlet was actually within 3 m at some point in four attacking throw-ins. Both Capushi `inactiveRobot` penalties were in the normal `support` action, not `restart:outlet`.

| Inactivity penalty | Robot | Last action | Distance to ball |
|---|---|---|---:|
| batch-01/match-01 at 462.84 s | #3 | support | 1.65 m |
| batch-01/match-04 at 400.10 s | #2 | support | 1.92 m |
