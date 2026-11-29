# Throw-in stagger vs official sample — 16 matches

**Recommendation: keep main for the match; do not merge this variant.** Staggered cover earned fewer wins, scored fewer goals and conceded more than main’s pooled rate. Capushi did receive fewer penalties, but the variant did not beat main.

| Metric | Throw-in stagger (16) | Main pooled (32) | Main per 16, scaled |
|---|---:|---:|---:|
| Wins / draws / losses | 8 / 0 / 8 | 21 / 4 / 7 | 10.5 / 2 / 3.5 |
| Goals for / against | 33 / 28 | 75 / 50 | 37.5 / 25 |
| Goal difference | +5 | +25 | +12.5 |
| Capushi penalties | 3 | 17 | 8.5 |
| Sample penalties | 13 | 17 | 8.5 |

| Penalty reason (referee event) | Stagger: Capushi / sample | Main (32): Capushi / sample |
|---|---:|---:|
| `illegalPosition` | 2 / 1 | 5 / 3 |
| `inactiveRobot` | 1 / 0 | 6 / 0 |
| `fallenRobot` | 0 / 6 | 4 / 8 |
| `motionInSet` | 0 / 3 | 2 / 6 |
| `stopped_motion` | 0 / 1 | 0 / 0 |
| `defender_set_play_interference` | 0 / 2 | 0 / 0 |

## What happened on opponent throw-ins

- **6 of 24** started opponent throw-in attempts triggered stagger. Telemetry had ticks for all 24 attempts; an activation required an `opp_throw_in:inside` or `opp_throw_in:central` action during the active restart. Retake attempts are counted separately.
- **3 goals conceded within 10 simulation seconds of the first opponent touch that released the ball**, before another restart. There were 20 released throws in the variant; main conceded 3 in 57 using the same definition. One of the variant’s three followed an activation: [batch-01/match-04](batch-01/match-04/events.jsonl), events 88–94, 2.516 seconds after the touch. The sample is too small to attribute the difference to stagger.
- **One penalty while stagger was active; none established as caused by stagger.** In [batch-03/match-04](batch-03/match-04/events.jsonl), events 165–171, robot 3 was called for `illegalPosition` at the first touch (free-kick avoidance radius). It was already inside 1.45 m at the restart (about 1.18 m in telemetry), and its stagger command moved it away from the ball. It did not clear the radius before the touch 0.808 simulation seconds later. The other `illegalPosition` penalty on an opponent throw-in occurred with no stagger activation.

## Benchmark scope

Strategy commit `28dfa0645502fe72a45ca06a1b736605328c573b`, official sample revision `36f0d615af6fd5f7d5475570e27daa3b3ec97632`. The four batches used the same strategy source and independently built packages and prepared images. All 16 matches ended naturally after 600 regulation seconds, eight home and eight away. Only matches 01–04 of each batch count. Main’s comparison is historical, not a seed-matched rerun.

See [per-match referee results](SUMMARY.md), [pooled audit and event IDs](pooled-results.json), and [main’s pooled baseline](../ball-prediction/REPORT.md).
