# PR #15: 16 partidos contra el ejemplo oficial

El PR (#15, agente `9f68b98`) terminó **4 victorias, 5 empates y 7 derrotas**, con **34–38** en goles y **−0,25** de diferencia media. La referencia v14-prediction tuvo **+0,78** por partido. No se repitió la combinación de sanción por inactividad y patada sin toque junto al poste del [primer partido](first_match_68cf5a9d.md), pero sí persistieron las sesiones largas de patada sin toque.

| Métrica | PR #15 (16) | [v14-prediction (32)](../match-results/ball-prediction/REPORT.md) |
|---|---:|---:|
| Victorias / empates / derrotas | 4 / 5 / 7 | 21 / 4 / 7 |
| Goles a favor–en contra | 34–38 | 75–50 |
| Diferencia de gol por partido | −0,25 | +0,78 |
| Sanciones propias (por partido) | 9 (0,56) | 17 (0,53) |
| `fallenRobot` | 5 | 4 |
| `defender_set_play_interference` | 2 | 0 |
| `stopped_motion` | 1 | 0 |
| `motionInSet` | 1 | 2 |
| `illegalPosition` | 0 | 5 |
| `inactiveRobot` | 0 | 6 |
| Inactividad con pelota junto al poste propio | 0 | 2 (en 2 partidos) |
| Sesiones de patada junto al poste propio sin toque ≥10 s | 3 (en 3 partidos) | No disponible |

Las sanciones se agrupan por el motivo exacto registrado por el árbitro. «Junto al poste» significa que el centro de la pelota estaba a ≤0,60 m de cualquiera de los postes propios, en el plano del campo; para las sanciones, se usa la posición en el evento. Las dos de la referencia fueron `batch-01-match-12:100` (0,32 m) y `batch-03-match-09:58` (0,22 m). Los archivos de referencia conservan eventos del árbitro, pero no telemetría de patadas; no permiten contar las sesiones sin toque ni confirmar que coincidieran con las sanciones.

Para las patadas se usa la telemetría del atacante en estado `PLAYING` sin pausa. Se cuenta una sesión continua en modo de patada si contiene un tramo de al menos 10 s de reloj real sin un evento de toque del mismo robot; la dirección de la orden puede variar. Hubo telemetría en los 16 partidos (507.004 muestras, 0 descartes registrados). El tramo más largo duró **51,26 s**.

## Resultados por partido

El marcador se muestra desde la perspectiva de Capushi. La última columna indica el tramo más largo sin toque de cada sesión que alcanzó 10 s.

| Partido | Lado | GF–GC | Sanciones propias | Patada sin toque junto al poste |
|---|---|---:|---|---|
| 01 | Local | 2–2 | — | #2: 51,26 s |
| 02 | Visitante | 2–1 | `stopped_motion` | #3: 10,41 s |
| 03 | Local | 1–1 | `defender_set_play_interference` | — |
| 04 | Visitante | 2–2 | — | #3: 12,90 s |
| 05 | Local | 2–3 | `defender_set_play_interference`, `fallenRobot` | — |
| 06 | Visitante | 2–4 | — | — |
| 07 | Local | 1–3 | — | — |
| 08 | Visitante | 1–1 | `motionInSet` | — |
| 09 | Local | 2–5 | `fallenRobot` | — |
| 10 | Visitante | 2–3 | — | — |
| 11 | Local | 3–4 | — | — |
| 12 | Visitante | 3–2 | `fallenRobot` ×3 | — |
| 13 | Local | 3–4 | — | — |
| 14 | Visitante | 1–1 | — | — |
| 15 | Local | 3–2 | — | — |
| 16 | Visitante | 4–0 | — | — |

Los partidos 9–16 mejoraron respecto a los primeros ocho (3–1–4 y 21–21, frente a 1–4–3 y 13–17), pero el lote completo quedó por debajo de la referencia. La diferencia de −1,03 goles por partido es descriptiva: con lotes de distinto tamaño y la variación observada en la referencia, no aísla el efecto del cambio.

**Protocolo:** lote `pr15-9f68b98`, 2 workers con `scripts/run_team_batch.py`, 8 partidos por lado, contra `booster_champion_3v3` (revisión `36f0d615af6fd5f7d5475570e27daa3b3ec97632`). Los 16 encuentros terminaron por tiempo reglamentario (`time_expired`, 600 s). Se contrastaron `result.json`, `events.jsonl` y `telemetry.jsonl.gz`. SHA-256 del agente: `7d1bba28406fc396ba727d3e31e70e06cd943b72b4d2dd2511532655d61e3cd6`.
