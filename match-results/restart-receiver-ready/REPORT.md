# Earlier wide receivers vs the official sample

**Did not beat main on points per match:** 1.625 vs 2.094 (-0.469). No own throw-in or goal-kick expired in this batch.

| Strategy | Full matches | W/D/L | Goals for–against | Penalties for–against | PPM |
|---|---:|---:|---:|---:|---:|
| [Main (pooled)](../ball-prediction/REPORT.md) | 32 | 21/4/7 | 75–50 | 17–17 | 2.094 |
| Earlier wide receivers | 16 | 8/2/6 | 33–33 | 11–10 | 1.625 |

This is a comparison against a historical pool, not a paired trial. The 16 new games used the vendored official sample at `36f0d615af6fd5f7d5475570e27daa3b3ec97632`, alternating Capushi home/away, with two workers. Only referee-finalized `time_expired` games with 600 s regulation count. Strategy: `5218875e`; team package SHA-256: `ca067edd3786b2002b9d853a99d4043fc2ea53d4806f2c7cbf9671d597909a68`.

## Own restart timings

Timing is in simulation seconds from the referee's unpaused `throw_in_start` or `goal_kick_start` (after placement) to the first referee-logged touch by the kicking side. This measures physical contact, not when the strategy requests the kick; the referee does not distinguish a deliberate kick from incidental contact. Expirations, retakes, interruptions and games ending during an attempt are reported separately, not included in median/range. The tournament replay's roughly 20 s throw-in median is from a different opponent and is not the local main control.

| Strategy | Restart | Attempts | First touches | Expired | Other endings | Median | Range | Touches <10 s |
|---|---|---:|---:|---:|---|---:|---:|---:|
| Main | throw-in | 48 | 33 | 12 | 3 match ended | 13.74 s | 4.04–40.08 s | 5/33 |
| Main | goal kick | 145 | 137 | 2 | 2 interrupted, 4 match ended | 5.50 s | 2.72–35.14 s | 125/137 |
| Earlier wide receivers | throw-in | 18 | 18 | 0 | — | 5.94 s | 1.05–10.15 s | 17/18 |
| Earlier wide receivers | goal kick | 74 | 71 | 0 | 1 interrupted, 2 match ended | 6.78 s | 1.68–17.29 s | 58/71 |

## Per-match record

Penalties are referee `penalty` events, not warnings. Each timing cell lists every attempt of that type in order; — means no attempt. Replacement runs, if any, preserve the original match number and side and are listed by their retry batch.

| Match | Side | Result (Capushi–sample) | Penalties (CAP–sample) | Throw-ins (s) | Goal kicks (s) |
|---|---|---|---|---|---|
| batch-01/match-01 | home | 3–3 (draw) | 0–1 | — | 6.0, 5.8, 7.6 |
| batch-01/match-02 | away | 0–2 (loss) | 2–2 | — | 9.5, 10.2, 7.3, 6.0, 5.7, 4.8 |
| batch-01/match-03 | home | 3–1 (win) | 0–0 | — | 8.6, 1.7, 7.4 |
| batch-01/match-04 | away | 3–2 (win) | 0–0 | 8.1 | 7.2, 3.6, 7.7, 6.1, 7.7 |
| batch-01/match-05 | home | 3–2 (win) | 0–0 | 8.7, 7.5 | 5.6, 5.8, 6.8 |
| batch-01/match-06 | away | 1–4 (loss) | 0–0 | 5.8 | 6.1, 7.4 |
| batch-01/match-07 | home | 2–1 (win) | 2–0 | 4.8, 6.1, 10.2 | 7.7, 17.3, 8.7, 3.7, 10.3, 5.4, 6.6, 7.7 |
| batch-01/match-08 | away | 2–2 (draw) | 0–1 | — | 7.4, 6.1, 10.9 |
| batch-01/match-09 | home | 2–1 (win) | 1–1 | — | 7.7, 6.0, 8.2, 5.5, match ended |
| batch-01/match-10 | away | 3–1 (win) | 1–2 | — | 6.8, 6.0, 15.0, 12.6, 6.0, 6.8 |
| batch-01/match-11 | home | 1–3 (loss) | 0–0 | 5.3 | 5.8, 9.4, 4.7, match ended |
| batch-01/match-12 | away | 2–3 (loss) | 1–0 | 7.8, 5.2 | 7.9, 1.8, 10.5, 10.6, 5.7, 6.5 |
| batch-01/match-13 | home | 1–3 (loss) | 1–0 | 4.1, 1.1, 8.2, 3.6 | 7.0, 5.5 |
| batch-01/match-14 | away | 3–1 (win) | 0–1 | — | 7.9, 4.9, 5.8, 5.5 |
| batch-01/match-15 | home | 1–2 (loss) | 2–1 | 7.2, 6.4 | 6.7, 10.3, 10.2, 10.2, 10.6, 10.1 |
| batch-01/match-16 | away | 3–2 (win) | 1–1 | 5.0, 4.2 | 5.8, 5.9, 5.8, 9.6, 7.5, 4.8, interrupted, 6.5 |

## Receiving passes vs fallback clears

Each referee restart is counted by the first strategy kick command in that attempt, not by every retry. A receiving pass means the strategy chose the low-power pass to a ready receiver; it does not establish that the teammate touched the ball. No command includes incidental contact and other endings before the strategy issued a kick.

| Set | Throw-in pass | Throw-in clear | Throw-in no command | Goal-kick pass | Goal-kick clear | Goal-kick no command |
|---|---:|---:|---:|---:|---:|---:|
| PR #23 (recounted) | 5 | 18 | 3 | 1 | 72 | 4 |
| **Earlier wide receivers** | 15 | 1 | 2 | 56 | 12 | 6 |
| batch-01/match-01 | 0 | 0 | 0 | 3 | 0 | 0 |
| batch-01/match-02 | 0 | 0 | 0 | 4 | 2 | 0 |
| batch-01/match-03 | 0 | 0 | 0 | 2 | 0 | 1 |
| batch-01/match-04 | 1 | 0 | 0 | 4 | 0 | 1 |
| batch-01/match-05 | 2 | 0 | 0 | 3 | 0 | 0 |
| batch-01/match-06 | 1 | 0 | 0 | 2 | 0 | 0 |
| batch-01/match-07 | 2 | 1 | 0 | 8 | 0 | 0 |
| batch-01/match-08 | 0 | 0 | 0 | 2 | 1 | 0 |
| batch-01/match-09 | 0 | 0 | 0 | 4 | 0 | 1 |
| batch-01/match-10 | 0 | 0 | 0 | 6 | 0 | 0 |
| batch-01/match-11 | 1 | 0 | 0 | 2 | 1 | 1 |
| batch-01/match-12 | 2 | 0 | 0 | 3 | 2 | 1 |
| batch-01/match-13 | 3 | 0 | 1 | 2 | 0 | 0 |
| batch-01/match-14 | 0 | 0 | 0 | 4 | 0 | 0 |
| batch-01/match-15 | 2 | 0 | 0 | 1 | 5 | 0 |
| batch-01/match-16 | 1 | 0 | 1 | 6 | 1 | 1 |

## Review: deflected goal-kick passes

Using the first 4 wall seconds after the referee-logged touch, a path departure is a change of more than 40° from the commanded direction or prior movement, measured over 0.2 m ball displacements. This detects possible mis-hits or deflections, not their cause. A nearby handoff requires the ball to have moved at least 0.7 m, the taker in support within 1.5 m of the ball and at least 0.35 m closer than the player labeled `restart:second_touch`. The first distinct touch in the following 5 simulation seconds is a turnover proxy, not a measurement of sustained possession.

- 23/56 touched goal-kick passes had a path departure. The opponent logged the next distinct touch in 3 of those cases; Capushi conceded within the window in 0.
- 0 departures also met the nearby-handoff criteria. Of these, 0 were followed by an opponent registering the next distinct touch and 0 led to a goal within the window.

| Match | Goal kick at | Nearer taker / receiver distance | Next distinct touch | Goal conceded |
|---|---:|---|---|---:|
| batch-01/match-02 | 576.0 s | — | sample, +4.54 s | — |
| batch-01/match-11 | 95.6 s | — | sample, +1.40 s | — |
| batch-01/match-16 | 321.6 s | — | sample, +2.18 s | — |
