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

## PR #24 contra el sparring

Los 16 partidos de `pr24-vs-yyc` terminaron por tiempo reglamentario (`time_expired`, 600 s), ocho de local y ocho de visitante. El resumen consolidado y el registro del driver coinciden: **una sola tanda, sin reintentos**.

| Partido | Lado | Marcador (local–visitante) | GF/GC | Resultado | Candidato: faltas / caídas | Sparring: faltas / caídas |
|---|---|---:|---:|---|---:|---:|
| match-01 | Local | 2–1 | 2/1 | Victoria | 4 / 0 | 2 / 2 |
| match-02 | Visitante | 2–3 | 3/2 | Victoria | 1 / 0 | 2 / 2 |
| match-03 | Local | 2–3 | 2/3 | Derrota | 0 / 0 | 4 / 3 |
| match-04 | Visitante | 3–1 | 1/3 | Derrota | 2 / 0 | 1 / 1 |
| match-05 | Local | 0–1 | 0/1 | Derrota | 1 / 1 | 4 / 4 |
| match-06 | Visitante | 0–0 | 0/0 | Empate | 1 / 0 | 1 / 1 |
| match-07 | Local | 4–1 | 4/1 | Victoria | 2 / 0 | 4 / 2 |
| match-08 | Visitante | 2–2 | 2/2 | Empate | 1 / 0 | 0 / 0 |
| match-09 | Local | 2–1 | 2/1 | Victoria | 2 / 0 | 3 / 3 |
| match-10 | Visitante | 1–1 | 1/1 | Empate | 1 / 0 | 1 / 1 |
| match-11 | Local | 3–1 | 3/1 | Victoria | 1 / 0 | 2 / 0 |
| match-12 | Visitante | 2–0 | 0/2 | Derrota | 2 / 0 | 3 / 2 |
| match-13 | Local | 1–1 | 1/1 | Empate | 0 / 0 | 2 / 2 |
| match-14 | Visitante | 0–3 | 3/0 | Victoria | 0 / 0 | 0 / 0 |
| match-15 | Local | 2–3 | 2/3 | Derrota | 1 / 1 | 1 / 1 |
| match-16 | Visitante | 1–0 | 0/1 | Derrota | 0 / 0 | 3 / 3 |

**Totales (16 partidos):** 6 V / 4 E / 6 D; 26 GF / 23 GC (+3); 22 puntos, **1,375 por partido**.

## Comparación: main contra PR #24

| Candidato | V/E/D | GF/GC | Diferencia | Puntos | Puntos por partido | Candidato: faltas / caídas | Sparring: faltas / caídas |
|---|---:|---:|---:|---:|---:|---:|---:|
| Main | 5/1/10 | 22/30 | −8 | 16 | 1,000 | 11 / 7 | 25 / 16 |
| PR #24 | 6/4/6 | 26/23 | +3 | 22 | 1,375 | 19 / 2 | 33 / 27 |

**PR #24 supera a main en esta muestra contra el sparring:** suma seis puntos más (**+0,375 por partido**), marca cuatro goles más y recibe siete menos. La diferencia de puntos por partido es pequeña frente a la dispersión entre partidos: la desviación estándar muestral fue de **1,41** para main y **1,36** para PR #24. Incluso suponiendo partidos independientes, el error estándar aproximado de la diferencia es **0,49 puntos por partido**. Con 16 partidos por candidato, el resultado no basta para establecer una ventaja repetible ni generalizar a otros rivales.

## Qué tan parecido juega el sparring

[El comparador](../scripts/compare_yyc_telemetry.py) reúne los 16 partidos de cada tanda. Contra main hubo **162.206 cuadros de juego abierto** con las tres poses y el balón. El árbitro confirmó la liberación por toque en **96 de 98** reposiciones propias sin contar saques de centro; **31** fueron laterales. Contra PR #24 hubo **157.857 cuadros**, **195 de 219** liberaciones confirmadas por toque y **126** laterales liberados. En los datos locales medimos hasta la liberación confirmada, no hasta un toque que luego se anula. Los replays miden el primer toque. Para la proximidad al balón, el cálculo local y c898d46c usan ≤2 m; f3dd1330 usa <2 m. Las sesiones de pateo locales son órdenes consecutivas, no contactos físicos.

| Métrica | Sparring vs main | Sparring vs PR #24 | yyc c898d46c | yyc f3dd1330 |
|---|---:|---:|---:|---:|
| Arquero #3: media de x / desv. estándar poblacional (m) | −4,87 / 0,56 | −4,91 / 0,82 | — | −5,07 / 0,55 |
| Roamer #1: medianas de x / y (m) | 1,98 / −0,44 | 2,18 / 0,09 | −1,07 / −0,49 | — |
| Roamer #2: medianas de x / y (m) | 1,18 / 0,25 | 1,47 / 0,74 | +1,18 / +1,23 | — |
| #1 a ≤2 m del balón (%) | 34,00 | 25,44 | 40,4 | 31,5 |
| #2 a ≤2 m del balón (%) | 30,51 | 22,59 | 28,6 | 12,5 |
| #3 a ≤2 m del balón (%) | 14,45 | 23,04 | 26,3 | — |
| #1 más cercano del equipo (%) | 43,12 | 38,85 | — | 54,5 |
| #2 más cercano del equipo (%) | 35,76 | 32,75 | — | 24,9 |
| #3 más cercano del equipo (%) | 21,12 | 28,41 | — | 16,9 |
| Ambos roamers a ≤2 m del balón (%) | 8,33 | 5,91 | 15,1 | 1,1 |
| #1 en el tercio ofensivo (%) | 46,86 | 48,07 | 30,6 | — |
| #2 en el tercio ofensivo (%) | 41,52 | 42,39 | 38,0 | — |
| Potencia de pateo (sesiones de órdenes) | 5,5: 795 | 5,5: 849 | Variada (sin cuantificar) | #1: 5,5; sin pases cortos |
| Mediana de velocidad de marcha ordenada en movimiento (m/s) | 0,80 | 0,80 | — | ~0,8 ordenada |
| Laterales propios: mín. / mediana / máx. (s) | 1,70 / 6,04 / 13,30 | 1,56 / 6,39 / 40,10 | — / 10,81 / — | 3,7 / — / 13,2 |
| Todas las reposiciones propias: mín. / mediana / máx. (s) | 0,08 / 5,09 / 19,55 | 0,06 / 6,14 / 40,99 | — | — |
| Reposiciones rivales: distancia mediana del presionante al balón (m) | 2,28 | 3,89 | — | ~2 |
| Reposiciones rivales: distancia mediana de la segunda barrera al balón (m) | 2,43 | 3,26 | — | 2–2,5 |

Contra main:

- **Lo más parecido:** el arquero se sostiene adelantado, a solo 0,20 m de la media de referencia y con casi la misma dispersión. La segunda barrera cae dentro del rango observado y el presionante queda cerca, aunque algo más lejos. La marcha ordenada coincide con f3dd1330 y las 795 sesiones de pateo fueron fuertes, como las del #1 en ese replay.
- **Lo que todavía difiere:** el #2 iguala la mediana longitudinal de c898d46c, pero queda casi un metro más cerca del centro en y. El #1 juega 3,05 m más arriba en la mediana y pisa más el tercio ofensivo (46,86 % frente a 30,6 %). El #1 sigue siendo el más cercano más veces que el #2, pero la diferencia entre ellos es menor que en f3dd1330.
- **Separación y reposiciones:** los dos roamers quedan juntos cerca del balón en el 8,33 % de los cuadros, entre los dos replays y por encima del objetivo de unos pocos puntos porcentuales. Los laterales locales confirmados muestran un máximo cercano a f3dd1330, pero un mínimo más corto y una mediana menor que la de c898d46c. Las diferencias de métrica, rival y muestra impiden atribuir esas brechas solo a la táctica.

Contra PR #24, el arquero vuelve a quedar cerca de la media longitudinal de referencia (−4,91 m frente a −5,07 m), aunque varía más. El #2 se acerca al y del replay y ambos roamers coinciden a ≤2 m del balón menos veces (5,91 % frente a 8,33 % contra main). En cambio, las medianas de distancia del presionante (3,89 m) y de la barrera (3,26 m) superan las referencias, y el máximo de liberación de un lateral (40,10 s) se aleja del máximo de f3dd1330 (13,2 s). Son mediciones del mismo sparring contra otro rival; no muestran por sí solas qué causó las diferencias.

## Cómo llegan los goles y qué limita el ataque de main

En los 16 partidos, **main marcó 22 y recibió 30**; 24 de los goles en contra llegaron en sus 10 derrotas. El mayor problema localizado no son los saques en general ni la velocidad de ejecución: **15 de los 30 goles recibidos llegaron después de laterales propios en nuestra mitad**.

### Datos disponibles en ambas tandas

Los 16 partidos de cada tanda tienen `summary.json`, `result.json`, `events.jsonl` y `opponent-telemetry.jsonl.gz`. También quedaron los archivos de trabajo con `gameControl.jsonl` (reloj, fase, marcador; sin poses), registros del simulador y del arranque de ambos agentes, y la copia sin comprimir de la telemetría rival. **No quedó telemetría propia de los candidatos ni captura de video:** el árbitro identifica al jugador en el cambio de último toque, pero no tenemos trayectorias de los robots de los candidatos, altura del balón en cada cuadro ni sus órdenes de pateo. La telemetría del sparring sí registra el balón en planta y las poses de sus robots. Se localizaron **52/52 cruces** de main y **48/49** de PR #24 (23/23 en contra y 25/26 a favor); se usa el reloj del árbitro para el gol sin cruce localizado. No se puede medir la distancia balón–arquero de los candidatos en esos cruces.

### Reglas de clasificación

La categoría es exclusiva y se asigna en este orden. El reloj de la tabla es el reglamentario transcurrido según el árbitro; las ventanas usan segundos de simulación. Las coordenadas están en la perspectiva del candidato (+x hacia el arco rival, +y hacia su izquierda). La hora de pared del árbitro y el reloj monotónico de la telemetría se alinearon con el desfase de la máquina que grabó el partido.

1. **Reposición:** cruce a ≤10 s de una liberación por toque confirmada por el árbitro, sin otro balón muerto entre ambos. Se anota quién sacó. La cercanía temporal no prueba que la ejecución del saque causó el gol.
2. **Contraataque:** los dos últimos cambios documentados de lado del balón muestran que el defensor tocó en su mitad ofensiva, el rival lo ganó allí y no hubo otro cambio antes del gol; ≤10 s desde el toque del defensor hasta el cruce.
3. **Arquero: indicio:** el último toque registrado fue del arquero defensor en los 2 s previos al cruce, a x longitudinal ≥5 m en dirección del ataque. Para goles del candidato también se cuenta un paso a ≤0,65 m del arquero rival en planta, en los últimos 2 s y en esa misma zona. La cercanía o el toque **no prueban un error** y la cobertura no es simétrica.
4. **Juego abierto:** resto. Se marca *presión sostenida* cuando el balón estuvo en el tercio de ataque del goleador en al menos la mitad de los cuadros de juego abierto disponibles de los últimos 8 s, sin atravesar un balón muerto. No se cuentan cuadros de espera de una reposición ni de pausa.

| Origen principal | A favor | En contra | En contra en derrotas |
|---|---:|---:|---:|
| Reposición | 2 | 18 | 13 |
| Contraataque | 0 | 3 | 3 |
| Arquero: indicio | 12 | 1 | 1 |
| Juego abierto, de los cuales con presión sostenida | 8 (5) | 8 (1) | 7 (1) |
| **Total** | **22** | **30** | **24** |

De los 18 goles recibidos en la ventana de reposición, **17 siguieron a saques de main** (15 laterales, 2 de arco) y uno a un lateral rival. Los tres contraataques claros se registraron en derrotas: el sparring recuperó entre x=+1,7 y +4,6 m y marcó entre 4,7 y 7,7 s después del toque de main. El único indicio de arquero de main fue un toque de #1 a 0,1 s del cruce; no permite saber si podía evitar el gol. Los dos goles de main tras reposición siguieron a laterales propios; 12 de los otros 20 pasaron cerca del arquero rival en planta.

### Qué pasó tras los 17 saques de main

| Reposición | Liberadas | Goles | Corte temprano | Toque rival posterior | Otro toque rival | Sin toque rival |
|---|---:|---:|---:|---:|---:|---:|
| Centro tras conceder | 27 | 0 | 0 | 0 | 0 | 0 |
| Otro saque de centro | 9 | 0 | 0 | 0 | 0 | 0 |
| Lateral | 113 | 15 | 3 | 11 | 0 | 1 |
| Saque de arco | 82 | 2 | 1 | 1 | 0 | 0 |
| Córner | 6 | 0 | 0 | 0 | 0 | 0 |
| Tiro libre directo | 0 | 0 | 0 | 0 | 0 | 0 |
| Tiro libre indirecto | 0 | 0 | 0 | 0 | 0 | 0 |
| Penal | 0 | 0 | 0 | 0 | 0 | 0 |

**No fueron saques de centro:** cero goles después de 27 centros liberados tras conceder, y cero después de los otros nueve centros. «Liberadas» cuenta solo confirmaciones del árbitro por toque, no intentos ni saques que expiraron.

**Cuatro cortes tempranos, compatibles con una intercepción:** el primer toque rival ocurrió a ≤1,5 s de la liberación, tras ≥1 m de desplazamiento del balón (tres laterales y un saque de arco). **Doce toques rivales posteriores:** el primer cambio de lado observado llegó entre 4,30 y 7,90 s. Ese grupo es compatible tanto con una pelota sin controlar como con un receptor que perdió la disputa: no tenemos sus poses ni los toques consecutivos de main para separarlos. En los 16 casos con cambio de lado, el primero en tocar fue un roamer: seis eran el presionante y diez la segunda barrera antes de la liberación. En el lateral restante (`match-05`, 04:51), no hubo cambio de lado registrado antes del gol, aunque el #2 del sparring tenía una orden de pateo activa a 0,46 m del balón; eso no permite declararlo autogol.

En los **14 laterales con un toque rival localizado**, este ocurrió dentro de la mitad de main; **10** llegaron a la franja central (|y|≤1,3 m) antes o en ese toque.

### Los 30 goles recibidos

| Partido | Reloj | Categoría | Evidencia |
|---|---:|---|---|
| match-01 | 02:15 | Arquero: indicio | último toque del arquero #1 a 0.1 s del cruce; cruce y=+0.96 m |
| match-01 | 08:39 | Reposición | throwIn de main, liberado 5.8 s antes; toque rival posterior: #1 a 5.42 s del saque en (-4.54, +0.54) m, segunda barrera antes del saque; cruce y=+0.98 m |
| match-01 | 09:53 | Juego abierto | sin presión sostenida: balón en tercio de ataque en 28/424 cuadros (hasta 8 s de simulación); cruce y=-1.12 m |
| match-02 | 03:25 | Reposición | throwIn de main, liberado 7.9 s antes; corte temprano: #1 a 1.08 s del saque en (-6.07, -2.75) m, presionante antes del saque; cruce y=-0.37 m |
| match-02 | 07:31 | Reposición | throwIn de main, liberado 6.6 s antes; toque rival posterior: #1 a 6.49 s del saque en (-6.51, -0.38) m, presionante antes del saque; cruce y=-0.41 m |
| match-02 | 08:44 | Reposición | throwIn de main, liberado 9.0 s antes; toque rival posterior: #1 a 7.90 s del saque en (-1.24, +0.58) m, segunda barrera antes del saque; cruce y=-0.04 m |
| match-03 | 04:10 | Juego abierto | sin presión sostenida: balón en tercio de ataque en 104/434 cuadros (hasta 8 s de simulación); cruce y=+0.91 m |
| match-03 | 07:52 | Reposición | throwIn de main, liberado 5.6 s antes; toque rival posterior: #1 a 4.30 s del saque en (-4.42, +3.24) m, presionante antes del saque; cruce y=+0.09 m |
| match-04 | 07:01 | Reposición | goalKick de main, liberado 4.0 s antes; corte temprano: #2 a 0.52 s del saque en (-4.39, -1.46) m, segunda barrera antes del saque; cruce y=+1.08 m |
| match-05 | 04:51 | Reposición | throwIn de main, liberado 6.2 s antes; sin toque rival; cruce y=-0.71 m |
| match-05 | 06:57 | Juego abierto | sin presión sostenida: balón en tercio de ataque en 135/396 cuadros (hasta 8 s de simulación); cruce y=-1.08 m |
| match-05 | 09:00 | Juego abierto | sin presión sostenida: balón en tercio de ataque en 46/442 cuadros (hasta 8 s de simulación); cruce y=-0.72 m |
| match-06 | 09:51 | Reposición | throwIn de main, liberado 6.2 s antes; toque rival posterior: #2 a 5.52 s del saque en (-2.37, +0.06) m, segunda barrera antes del saque; cruce y=+0.32 m |
| match-07 | 07:57 | Juego abierto | sin presión sostenida: balón en tercio de ataque en 42/428 cuadros (hasta 8 s de simulación); cruce y=-0.85 m |
| match-08 | 07:54 | Juego abierto | sin presión sostenida: balón en tercio de ataque en 63/368 cuadros (hasta 8 s de simulación); cruce y=-1.11 m |
| match-09 | 02:42 | Reposición | throwIn de main, liberado 6.8 s antes; toque rival posterior: #1 a 6.03 s del saque en (-1.92, +0.43) m, segunda barrera antes del saque; cruce y=+0.53 m |
| match-09 | 04:20 | Juego abierto | sin presión sostenida: balón en tercio de ataque en 34/272 cuadros (hasta 8 s de simulación); cruce y=-0.58 m |
| match-09 | 05:59 | Reposición | throwIn de main, liberado 3.4 s antes; corte temprano: #2 a 0.68 s del saque en (-3.94, +2.82) m, presionante antes del saque; cruce y=+1.04 m |
| match-10 | 07:30 | Reposición | throwIn de main, liberado 6.7 s antes; toque rival posterior: #2 a 5.73 s del saque en (-1.45, +0.61) m, segunda barrera antes del saque; cruce y=-0.16 m |
| match-12 | 01:27 | Reposición | throwIn de main, liberado 7.7 s antes; toque rival posterior: #1 a 7.56 s del saque en (-5.90, -0.27) m, presionante antes del saque; cruce y=-0.44 m |
| match-12 | 03:42 | Reposición | throwIn de main, liberado 5.5 s antes; corte temprano: #1 a 1.08 s del saque en (-4.64, +2.13) m, segunda barrera antes del saque; cruce y=-0.18 m |
| match-12 | 07:26 | Contraataque | cambio de lado en x=+1.7; último toque defensor en x=+1.6, 5.7 s antes; cruce y=-0.93 m |
| match-12 | 09:54 | Contraataque | cambio de lado en x=+3.8; último toque defensor en x=+3.4, 7.7 s antes; cruce y=-1.07 m |
| match-13 | 03:24 | Juego abierto | presión sostenida: balón en tercio de ataque en 319/319 cuadros (hasta 8 s de simulación); cruce y=+0.65 m |
| match-13 | 05:11 | Reposición | throwIn de sparring, liberado 0.6 s antes; cruce y=-1.00 m |
| match-14 | 06:43 | Reposición | throwIn de main, liberado 7.0 s antes; toque rival posterior: #1 a 6.76 s del saque en (-5.56, -0.04) m, segunda barrera antes del saque; cruce y=-1.17 m |
| match-14 | 07:37 | Contraataque | cambio de lado en x=+4.6; último toque defensor en x=+4.0, 4.7 s antes; cruce y=+0.87 m |
| match-15 | 02:14 | Reposición | goalKick de main, liberado 8.6 s antes; toque rival posterior: #1 a 7.36 s del saque en (-0.20, +1.95) m, presionante antes del saque; cruce y=+1.03 m |
| match-16 | 04:24 | Reposición | throwIn de main, liberado 6.8 s antes; toque rival posterior: #1 a 6.31 s del saque en (-4.97, +0.28) m, segunda barrera antes del saque; cruce y=+1.02 m |
| match-16 | 06:19 | Reposición | throwIn de main, liberado 5.9 s antes; toque rival posterior: #2 a 5.39 s del saque en (-3.17, +1.28) m, segunda barrera antes del saque; cruce y=-0.62 m |

### Por qué cuesta llegar con peligro en juego abierto

- **No es solo falta de territorio.** En tiempo observado de juego abierto, el balón estuvo en el tercio ofensivo de main el **27,7 %** y en el propio el **31,9 %**. Hubo **41 de 145** cambios de último toque a favor de main en el tercio de ataque. Durante los tramos que arrancan con un toque registrado de main en juego abierto y terminan con el siguiente cambio o balón muerto, el balón pasó el **36,6 %** del tiempo observado en el tercio ofensivo. Último toque no equivale a posesión controlada.
- **La progresión franca fue poco frecuente.** De **142** ventanas observables iniciadas por un toque de main en juego abierto, **29** avanzaron al menos 1 m hacia el arco en el primer segundo de simulación, con el avance longitudinal igual o mayor que la mitad del desplazamiento total. Solo **11 de esas 29** pisaron la zona frontal (x≥5,5 m, |y|≤1,3 m) antes de que acabara la ventana. Este es un indicador de trayectoria, **no** un recuento de tiros: el árbitro registra cambios de lado del último toque, no todos los contactos ni las intenciones.
- **El avance solía terminar sin otro toque de main verificable.** De los 29 avances, **14** acabaron con el siguiente toque registrado del rival (7 de su arquero, 7 de sus roamers), **8** con balón fuera y **7** con un gol de main. En los 41 toques de main en el tercio de ataque, el arquero rival estaba a una mediana de **2,13 m** por delante de su línea y **1,23 m** del balón. Eso muestra que aparece pronto en la jugada, no dónde estaba el segundo roamer de main ni por qué falló un pase.

## Cómo llegan los goles y cómo progresa PR #24

| Origen principal | A favor | En contra | En contra en derrotas |
|---|---:|---:|---:|
| Reposición | 6 | 11 | 8 |
| Contraataque | 1 | 0 | 0 |
| Arquero: indicio | 16 | 1 | 0 |
| Juego abierto, de los cuales con presión sostenida | 3 (3) | 11 (6) | 5 (4) |
| **Total** | **26** | **23** | **13** |

De los 11 goles recibidos en la ventana de reposición, **siete siguieron a saques propios** y **cuatro a saques del sparring** (tres laterales y un saque de arco). El indicio de arquero de PR #24 fue el último toque de #1 a 0,1 s del cruce en `match-02`, 00:56. Cinco de sus seis goles a favor tras reposición siguieron a laterales propios y el otro a un córner propio.

### Qué pasó tras los siete saques de PR #24

| Reposición | Liberadas | Goles | Corte temprano | Toque rival posterior | Otro toque rival | Sin toque rival |
|---|---:|---:|---:|---:|---:|---:|
| Centro tras conceder | 23 | 0 | 0 | 0 | 0 | 0 |
| Otro saque de centro | 9 | 0 | 0 | 0 | 0 | 0 |
| Lateral | 157 | 3 | 1 | 2 | 0 | 0 |
| Saque de arco | 127 | 4 | 2 | 2 | 0 | 0 |
| Córner | 8 | 0 | 0 | 0 | 0 | 0 |
| Tiro libre directo | 0 | 0 | 0 | 0 | 0 | 0 |
| Tiro libre indirecto | 0 | 0 | 0 | 0 | 0 | 0 |
| Penal | 0 | 0 | 0 | 0 | 0 | 0 |

El sparring dio el primer toque rival registrado en los siete casos: tres cortes tempranos y cuatro toques posteriores. Los tres laterales de PR #24 partieron de su mitad. Si se toman como denominador **todos** los laterales propios liberados, no solo los de la mitad defensiva, fueron **3/157** goles recibidos en la ventana de 10 s, frente a **15/113** de main. También bajó el total de goles tras saques propios (17 a 7), pero aumentaron los goles en juego abierto (8 a 11). La asociación temporal no demuestra que el cambio de reposiciones causó esas diferencias.

### Los 23 goles recibidos por PR #24

| Partido | Reloj | Categoría | Evidencia |
|---|---:|---|---|
| match-01 | 03:08 | Reposición | goalKick de PR #24, liberado 5.5 s antes; corte temprano: #1 a 1.00 s del saque en (-4.26, +1.96) m, segunda barrera antes del saque; cruce y=-0.40 m |
| match-02 | 00:56 | Arquero: indicio | último toque del arquero #1 a 0.1 s del cruce; cruce y=+0.68 m |
| match-02 | 05:54 | Juego abierto | sin presión sostenida: balón en tercio de ataque en 31/342 cuadros (hasta 8 s de simulación); cruce y=-0.62 m |
| match-03 | 01:15 | Juego abierto | presión sostenida: balón en tercio de ataque en 374/374 cuadros (hasta 8 s de simulación); cruce y=-0.86 m |
| match-03 | 05:51 | Reposición | throwIn de sparring, liberado 1.2 s antes; cruce y=-1.12 m |
| match-03 | 07:26 | Reposición | throwIn de PR #24, liberado 7.3 s antes; toque rival posterior: #1 a 5.96 s del saque en (+2.99, -1.51) m, presionante antes del saque; cruce y=+0.83 m |
| match-04 | 01:57 | Reposición | throwIn de PR #24, liberado 3.1 s antes; corte temprano: #2 a 1.12 s del saque en (+0.18, -3.78) m, segunda barrera antes del saque; cruce y=+1.01 m |
| match-04 | 02:35 | Reposición | goalKick de sparring, liberado 1.8 s antes; cruce y=-0.94 m |
| match-04 | 06:54 | Juego abierto | presión sostenida: balón en tercio de ataque en 304/423 cuadros (hasta 8 s de simulación); cruce y=+0.34 m |
| match-05 | 02:59 | Juego abierto | sin presión sostenida: balón en tercio de ataque en 52/414 cuadros (hasta 8 s de simulación); cruce y=+0.32 m |
| match-07 | 01:20 | Juego abierto | presión sostenida: balón en tercio de ataque en 327/434 cuadros (hasta 8 s de simulación); cruce y=-0.81 m |
| match-08 | 02:26 | Juego abierto | sin presión sostenida: balón en tercio de ataque en 33/348 cuadros (hasta 8 s de simulación); cruce y=+0.60 m |
| match-08 | 05:16 | Juego abierto | sin presión sostenida: balón en tercio de ataque en 124/319 cuadros (hasta 8 s de simulación); cruce y=-0.40 m |
| match-09 | 00:54 | Reposición | throwIn de sparring, liberado 0.6 s antes; cruce y=+0.45 m |
| match-10 | 01:16 | Juego abierto | presión sostenida: balón en tercio de ataque en 342/342 cuadros (hasta 8 s de simulación); cruce y=+0.90 m |
| match-11 | 06:42 | Juego abierto | sin presión sostenida: balón en tercio de ataque en 52/413 cuadros (hasta 8 s de simulación); cruce y=-1.15 m |
| match-12 | 05:08 | Juego abierto | presión sostenida: balón en tercio de ataque en 497/497 cuadros (hasta 8 s de simulación); cruce y=+0.64 m |
| match-12 | 07:12 | Reposición | goalKick de PR #24, liberado 6.3 s antes; toque rival posterior: #2 a 5.84 s del saque en (-4.42, -1.34) m, presionante antes del saque; cruce y=+1.10 m |
| match-13 | 01:49 | Reposición | throwIn de sparring, liberado 2.9 s antes; cruce y=+0.72 m |
| match-15 | 01:39 | Reposición | throwIn de PR #24, liberado 4.0 s antes; toque rival posterior: #1 a 3.56 s del saque en (-5.73, +3.90) m, segunda barrera antes del saque; cruce y=+0.08 m |
| match-15 | 02:49 | Juego abierto | presión sostenida: balón en tercio de ataque en 495/495 cuadros (hasta 8 s de simulación); cruce y=+0.86 m |
| match-15 | 08:01 | Reposición | goalKick de PR #24, liberado 6.7 s antes; toque rival posterior: #2 a 6.11 s del saque en (-3.80, -1.72) m, segunda barrera antes del saque; cruce y=+1.15 m |
| match-16 | 03:46 | Reposición | goalKick de PR #24, liberado 7.3 s antes; corte temprano: #2 a 1.22 s del saque en (-4.60, +1.43) m, segunda barrera antes del saque; cruce y=-0.41 m |

### Progresión en juego abierto

- El balón estuvo **32,5 %** del tiempo de juego abierto observado en el tercio ofensivo y **40,6 %** en el propio. PR #24 registró **26/109** cambios de último toque localizados en el tercio ofensivo (110 en total); con último toque suyo, el balón estuvo **35,6 %** del tiempo observado en ese tercio.
- Hubo **31/106** avances hacia el arco en ventanas observables y **10/31** llegaron a la zona frontal. Los avances acabaron con un toque registrado del arquero rival (6) o de un roamer (6), con el balón fuera (16) o con gol (3). En los 26 toques localizados en el tercio ofensivo, el arquero rival estaba a una mediana de **1,91 m** de su línea y **0,89 m** del balón. Main y PR #24 llegaron a la zona frontal un número parecido de veces (11 frente a 10); estos indicadores no son un recuento de tiros.

## Siguiente prueba

**Proteger el carril interior tras los laterales propios en nuestra mitad.** Probar que el roamer que no ejecuta quede por dentro y del lado del arco hasta asegurar el segundo balón, sin acelerar el saque ni cambiar el arquero. En main, **15/30 goles recibidos** siguieron a esos laterales y **10/14** primeros toques rivales localizados ocurrieron en la franja central. La cobertura es una hipótesis: medir los primeros toques rivales en esa franja y los goles recibidos a ≤10 s por lateral propio en mitad defensiva; registrar poses propias ayudaría a saber si el roamer llegó al sitio y disputó el balón.

## Reproducir el análisis

Desde la raíz del repositorio, con los datos de las tandas. El desfase registrado para ambas es `1796090570.549869` s. Para una tanda nueva, guardar `python3 -c 'import time; print(time.time() - time.monotonic())'` en el host durante la grabación: tras un reinicio del host, el desfase actual ya no sirve para los datos anteriores.

```sh
for cohort in main-vs-yyc pr24-vs-yyc; do
  batch="match-results/sparring-yyc/$cohort"
  nice -n 19 python3 scripts/report_yyc_results.py "$batch/consolidated-summary.json"
  nice -n 19 python3 scripts/compare_yyc_telemetry.py "$batch"
  nice -n 19 python3 scripts/analyze_yyc_goals.py "$batch" --wall-offset 1796090570.549869
done
```
