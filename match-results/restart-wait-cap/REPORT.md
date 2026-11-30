# 8 s restart wait cap vs the official sample

**Did not beat main on points per match:** 1.688 vs 2.094 (-0.406). No own throw-in or goal-kick expired in this batch.

| Strategy | Full matches | W/D/L | Goals for–against | Penalties for–against | PPM |
|---|---:|---:|---:|---:|---:|
| [Main (pooled)](../ball-prediction/REPORT.md) | 32 | 21/4/7 | 75–50 | 17–17 | 2.094 |
| 8 s restart wait cap | 16 | 8/3/5 | 32–22 | 11–9 | 1.688 |

This is a comparison against a historical pool, not a paired trial. The 16 new games used the vendored official sample at `36f0d615af6fd5f7d5475570e27daa3b3ec97632`, alternating Capushi home/away, with two workers. Only referee-finalized `time_expired` games with 600 s regulation count. Strategy: `9a0905f6`; team package SHA-256: `216066cc20137c78f87ea90b8e3f53cd100f6dc3b5d23bb52a859c4abb666c01`.

## Own restart timings

Timing is in simulation seconds from the referee's unpaused `throw_in_start` or `goal_kick_start` (after placement) to the first referee-logged touch by the kicking side. This measures physical contact, not when the strategy requests the kick; the referee does not distinguish a deliberate kick from incidental contact. Expirations, retakes, interruptions and games ending during an attempt are reported separately, not included in median/range. The tournament replay's roughly 20 s throw-in median is from a different opponent and is not the local main control.

| Strategy | Restart | Attempts | First touches | Expired | Other endings | Median | Range | Touches <10 s |
|---|---|---:|---:|---:|---|---:|---:|---:|
| Main | throw-in | 48 | 33 | 12 | 3 match ended | 13.74 s | 4.04–40.08 s | 5/33 |
| Main | goal kick | 145 | 137 | 2 | 2 interrupted, 4 match ended | 5.50 s | 2.72–35.14 s | 125/137 |
| 8 s restart wait cap | throw-in | 26 | 25 | 0 | 1 retake | 10.67 s | 2.96–17.33 s | 8/25 |
| 8 s restart wait cap | goal kick | 77 | 75 | 0 | 1 interrupted, 1 match ended | 10.66 s | 0.04–18.80 s | 9/75 |

## Per-match record

Penalties are referee `penalty` events, not warnings. Each timing cell lists every attempt of that type in order; — means no attempt. Replacement runs, if any, preserve the original match number and side and are listed by their retry batch.

| Match | Side | Result (Capushi–sample) | Penalties (CAP–sample) | Throw-ins (s) | Goal kicks (s) |
|---|---|---|---|---|---|
| batch-01/match-01 | home | 3–1 (win) | 0–0 | 8.9, 12.7 | 6.9, 10.7, 10.7, 10.4, 9.7, 11.0, 10.7 |
| batch-01/match-02 | away | 2–4 (loss) | 3–2 | — | 10.6, 10.4, 10.7, 10.8, match ended |
| batch-01/match-03 | home | 4–0 (win) | 1–1 | 10.7, 10.7 | 11.3, 15.8, 10.8, 10.5, 11.2, 10.6 |
| batch-01/match-04 | away | 3–0 (win) | 1–0 | — | 12.3, 12.4, 11.1, 10.8, 18.8, 10.6, 10.7, 10.3 |
| batch-01/match-05 | home | 4–2 (win) | 2–0 | 7.9 | 10.6, 10.7, 10.6 |
| batch-01/match-06 | away | 2–0 (win) | 1–0 | 3.1, 6.9 | 10.7, 9.9, 10.8 |
| batch-01/match-07 | home | 1–1 (draw) | 0–1 | 11.4, 11.9, 10.7, retake, 10.6 | 10.0, 10.6 |
| batch-01/match-08 | away | 3–2 (win) | 0–3 | — | 10.7, 10.9, 10.9, 10.8, 10.6, 10.7, 10.0 |
| batch-01/match-09 | home | 1–2 (loss) | 0–0 | 15.7, 13.8 | 9.9, 10.0, 11.2, 10.4, 10.4 |
| batch-01/match-10 | away | 1–2 (loss) | 1–0 | 8.0, 12.3, 10.8 | 11.1, 10.4, 10.5, 11.3, 10.6 |
| batch-01/match-11 | home | 2–1 (win) | 0–0 | — | 10.6, 10.8 |
| batch-01/match-12 | away | 1–1 (draw) | 0–0 | — | 10.8, 10.8, 10.7 |
| batch-01/match-13 | home | 2–1 (win) | 0–0 | 10.5 | 9.5, 10.8, 10.6, 10.9 |
| batch-01/match-14 | away | 2–2 (draw) | 1–1 | 9.6, 16.9 | 10.7, 11.2, 10.6, 10.4, 11.6, interrupted, 0.0, 10.7, 10.1 |
| batch-01/match-15 | home | 0–1 (loss) | 0–0 | 3.0, 10.5 | 11.7, 4.4, 10.4, 10.4, 11.4 |
| batch-01/match-16 | away | 1–2 (loss) | 1–1 | 17.3, 6.2, 10.4, 11.4 | 10.6, 10.4, 10.3 |

## Review observations

Action telemetry was available for 16/16 matches. It recorded 6 receiving-pass attempts and 90 clearance-first attempts; 90 of the latter first commanded a clearance after an 8 s referee countdown change. The cap is for deciding to kick, not for making contact.

- **Throw-in first touch:** None of the 5 observed short throw-in attempts had a commanded backward ray that projected between Capushi's posts. A projected ray is not a measured ball path. Across both restart types, no penalty was assessed against the taker within 0.5 s of first touch, and no indirect-goal warning was logged before another distinct touch.
- **Intercepted goal kicks:** Four goal kicks had an opponent register the first distinct touch within 5 simulation seconds of the taker's touch. None had the taker in support and the receiver in second-touch mode in the next 0.5 wall seconds; none led to a goal within 5 simulation seconds of the logged interception. This only counts referee-logged touches.
- **Other goal-kick concession:** In match 14, the referee awarded the sample a goal 2.88 simulation seconds after Capushi #3's first touch, with no intervening touch logged. Telemetry shows the ball initially move upfield and then reverse; it does not establish who redirected it. After normal play resumed, the taker switched between attack and support, and the receiver never entered restart second-touch mode. This does not reproduce the flagged handoff behavior.
