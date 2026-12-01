# Benchmark local contra el sparring de yyc_3961

El rival local imita al arquero adelantado y a los dos roamers que se alternan para presionar las reposiciones, según los replays [c898d46c](yyc_3961-c898d46c.md) y [f3dd1330](yyc_3961-f3dd1330.md). No es el equipo original de yyc_3961. El protocolo es de 16 partidos reglamentarios de 600 s por candidato, alternando local y visitante, con un solo partido a la vez.

## Main contra el sparring

Los 16 partidos terminaron por tiempo reglamentario en la primera tanda: ocho de local y ocho de visitante. El marcador siempre se lee local–visitante; GF/GC (goles a favor/en contra) y el resultado se leen desde la perspectiva de main. «Faltas» cuenta los eventos de penalización del árbitro; «caídas» son las penalizaciones por caída incluidas en ese total, no sanciones adicionales ni penales de tiro.

| Partido | Lado | Marcador (local–visitante) | GF/GC | Resultado | Candidato: faltas / caídas | Sparring: faltas / caídas |
|---|---|---:|---:|---|---:|---:|
| match-01 | Local | 1–3 | 1/3 | Derrota | 0 / 0 | 0 / 0 |
| match-02 | Visitante | 3–0 | 0/3 | Derrota | 0 / 0 | 1 / 1 |
| match-03 | Local | 1–2 | 1/2 | Derrota | 0 / 0 | 3 / 3 |
| match-04 | Visitante | 1–0 | 0/1 | Derrota | 2 / 0 | 4 / 1 |
| match-05 | Local | 2–3 | 2/3 | Derrota | 0 / 0 | 2 / 1 |
| match-06 | Visitante | 1–1 | 1/1 | Empate | 2 / 2 | 2 / 1 |
| match-07 | Local | 0–1 | 0/1 | Derrota | 0 / 0 | 1 / 0 |
| match-08 | Visitante | 1–2 | 2/1 | Victoria | 0 / 0 | 1 / 1 |
| match-09 | Local | 2–3 | 2/3 | Derrota | 0 / 0 | 1 / 1 |
| match-10 | Visitante | 1–3 | 3/1 | Victoria | 0 / 0 | 1 / 1 |
| match-11 | Local | 3–0 | 3/0 | Victoria | 2 / 1 | 0 / 0 |
| match-12 | Visitante | 4–1 | 1/4 | Derrota | 1 / 1 | 2 / 2 |
| match-13 | Local | 0–2 | 0/2 | Derrota | 1 / 1 | 3 / 2 |
| match-14 | Visitante | 2–1 | 1/2 | Derrota | 0 / 0 | 1 / 1 |
| match-15 | Local | 2–1 | 2/1 | Victoria | 1 / 0 | 1 / 1 |
| match-16 | Visitante | 2–3 | 3/2 | Victoria | 2 / 2 | 2 / 0 |

**Totales (16 partidos):** 5 V / 1 E / 10 D; 22 GF / 30 GC (-8); 16 puntos, **1,000 por partido**.

## Qué tan parecido juega el sparring

[El comparador](../scripts/compare_yyc_telemetry.py) reúne los 16 partidos de `main-vs-yyc`: **162.206 cuadros de juego abierto** con las tres poses y el balón. El árbitro confirmó la liberación por toque en **96 de 98** reposiciones propias sin contar saques de centro; **31** fueron laterales. En los datos locales medimos hasta la liberación confirmada, no hasta un toque que luego se anula. Los replays miden el primer toque. Para la proximidad al balón, el cálculo local y c898d46c usan ≤2 m; f3dd1330 usa <2 m. Las sesiones de pateo locales son órdenes consecutivas, no contactos físicos.

| Métrica | Sparring | yyc c898d46c | yyc f3dd1330 |
|---|---:|---:|---:|
| Arquero #3: media de x / desv. estándar poblacional (m) | −4,87 / 0,56 | — | −5,07 / 0,55 |
| Roamer #1: medianas de x / y (m) | 1,98 / −0,44 | −1,07 / −0,49 | — |
| Roamer #2: medianas de x / y (m) | 1,18 / 0,25 | +1,18 / +1,23 | — |
| #1 a ≤2 m del balón (%) | 34,00 | 40,4 | 31,5 |
| #2 a ≤2 m del balón (%) | 30,51 | 28,6 | 12,5 |
| #3 a ≤2 m del balón (%) | 14,45 | 26,3 | — |
| #1 más cercano del equipo (%) | 43,12 | — | 54,5 |
| #2 más cercano del equipo (%) | 35,76 | — | 24,9 |
| #3 más cercano del equipo (%) | 21,12 | — | 16,9 |
| Ambos roamers a ≤2 m del balón (%) | 8,33 | 15,1 | 1,1 |
| #1 en el tercio ofensivo (%) | 46,86 | 30,6 | — |
| #2 en el tercio ofensivo (%) | 41,52 | 38,0 | — |
| Potencia de pateo (sesiones de órdenes) | 5,5: 795 | Variada (sin cuantificar) | #1: 5,5; sin pases cortos |
| Mediana de velocidad de marcha ordenada en movimiento (m/s) | 0,80 | — | ~0,8 ordenada |
| Laterales propios: mín. / mediana / máx. (s) | 1,70 / 6,04 / 13,30 | — / 10,81 / — | 3,7 / — / 13,2 |
| Todas las reposiciones propias: mín. / mediana / máx. (s) | 0,08 / 5,09 / 19,55 | — | — |
| Reposiciones rivales: distancia mediana del presionante al balón (m) | 2,28 | — | ~2 |
| Reposiciones rivales: distancia mediana de la segunda barrera al balón (m) | 2,43 | — | 2–2,5 |

- **Lo más parecido:** el arquero se sostiene adelantado, a solo 0,20 m de la media de referencia y con casi la misma dispersión. La segunda barrera cae dentro del rango observado y el presionante queda cerca, aunque algo más lejos. La marcha ordenada coincide con f3dd1330 y las 795 sesiones de pateo fueron fuertes, como las del #1 en ese replay.
- **Lo que todavía difiere:** el #2 iguala la mediana longitudinal de c898d46c, pero queda casi un metro más cerca del centro en y. El #1 juega 3,05 m más arriba en la mediana y pisa más el tercio ofensivo (46,86 % frente a 30,6 %). El #1 sigue siendo el más cercano más veces que el #2, pero la diferencia entre ellos es menor que en f3dd1330.
- **Separación y reposiciones:** los dos roamers quedan juntos cerca del balón en el 8,33 % de los cuadros, entre los dos replays y por encima del objetivo de unos pocos puntos porcentuales. Los laterales locales confirmados muestran un máximo cercano a f3dd1330, pero un mínimo más corto y una mediana menor que la de c898d46c. Las diferencias de métrica, rival y muestra impiden atribuir esas brechas solo a la táctica.

## PR #24 contra el sparring

**Pendiente:** la tanda `pr24-vs-yyc` está en curso. Al contar con el resumen consolidado, generar la tabla y los totales desde la raíz del repositorio:

```sh
python3 scripts/report_yyc_results.py match-results/sparring-yyc/pr24-vs-yyc/consolidated-summary.json
```

## Comparación: main contra PR #24

**Pendiente:** comparar puntos por partido, victorias, empates, derrotas y goles a favor/en contra una vez que estén completos los 16 partidos de PR #24. Aún no se puede decir si la variante de reposiciones supera a main contra este sparring.
