# Capushi 2–1 BoosterAI: primera repetición

Capushi (local, rojo, defiende el arco en X negativa) **ya le ganó** a la IA oficial. [Repetición](https://champion.booster.tech/watch-match?matchId=68cf5a9d-5285-4e57-a10b-257c39fbe459). La API identifica al rival como `AI_BASELINE` y registra una falta local. El manifiesto no identifica el archivo `.agent` de Capushi: su campo genérico `match.build.gitCommit` no coincide con `9dfeac5` y no se puede atribuir a un equipo.

## Los goles

| Marcador | Reloj jugado / tiempo del replay | Qué pasó (X, Y en metros) |
|---|---|---|
| 1–0 | 1:50 / 141,0 s | Último toque registrado: #3 local a los 133,3 s. El #3 y la pelota avanzaron por la banda positiva; la pelota cruzó en diagonal. Justo antes del gol, el rival más retrasado estaba en (5,5; 1,4) y el #3 local en (3,3; 2,4). |
| 1–1 | 5:58 / 397,7 s | Tras el ataque de #1 rival y un toque de nuestro arquero (363,9 s), la pelota quedó casi quieta cerca del poste en (−7; −1,1). El #2 local quedó a ~1,1 m sin trasladarse y recibió 30 s de penalización por inactividad a los 382,0 s. El #3 local se movía poco detrás de la línea, con la misma orden de patada y giros; llevaba ~43 s en esa sesión sin toque registrado. El #1 rival tocó a los 397,2 s; en ese momento el arquero estaba en (−6,9; −0,5), por delante de la pelota, que terminó cruzando hacia el centro. |
| 2–1 | 8:06 / 537,4 s | Último toque registrado: #3 local (529,1 s). La pelota quedó varios segundos en (6,9; −0,8); el #3 se acercó con la misma sesión de patada y la pelota volvió a salir hacia el arco. Al entrar, el rival más retrasado estaba en (7,7; −1,5) y el #2 local en (5,0; −0,8). |

![Posiciones de los tres robots locales y la pelota antes del empate](first_match_68cf5a9d_defensa.png)

Roles de campo inferidos; se omite al #2 después de su traslado fuera de la cancha.

## Qué muestran los datos

- **Pelota y posesión aproximada.** El partido real fue de un solo período de 600 s; los bloques de cinco minutos son solo para comparar. Con el árbitro en `playing` en dos muestras sucesivas, integré por tiempo la posición de la pelota y la cercanía del robot erguido más próximo (radio de 0,7 m; no prueba control). En los primeros cinco minutos: 147,6 s en campo propio, 137,5 s en campo rival; Capushi 47,0 s, IA 46,3 s, sin control cercano 191,8 s. En los últimos cinco: 73,6 / 175,5 s por campo; Capushi 61,7 s, IA 42,5 s, sin control cercano 144,9 s. Se excluyeron transiciones fuera de `playing`.
- **Arquero y disciplina.** El #1 se mantuvo en X < −6 durante los 534,2 s muestreados en juego. Antes del empate osciló lateralmente cerca del poste mientras la pelota estaba trabada. Ningún local registró una caída (`upDot < 0,45`); la única sanción fue la inactividad de #2, que seguía erguido. El replay no muestra la etiqueta interna de rol; la posición del #2 concuerda con el apoyo que calcula el código base cuando el #3, más cercano, ataca.
- **Patadas.** 46 sesiones activas locales identificadas en el replay; 29 coincidieron con al menos un evento de contacto del mismo robot durante la sesión (±0,18 s). Por jugador: #1 1/2, #2 15/26, #3 13/18. No son 46 golpes físicos: el SDK puede sostener la orden durante la aproximación y el giro, y el árbitro no registra cada impacto. La sesión del #3 previa al empate sí ilustra el atasco; no demuestra por qué el SDK no ejecutó un golpe.
- **Predicción.** No aparece como causa del atasco: la rama de patada usa la pelota observada, y una pelota casi inmóvil no activa la proyección. Al reproducir el predictor base con las posiciones de la repetición (10 Hz nominales, 2.033 comparaciones de jugadores de campo sin patada activa, horizonte aproximado de 0,65 s), el error medio fue 0,234 m frente a 0,679 m sin proyectar. Hubo 125 casos peores que no proyectar; p. ej., tras un cambio de dirección alrededor de 640 s proyectó (3,69; −0,35) y la pelota acabó en (2,23; −1,22). Probé descartar la historia ante una inversión brusca; en esos mismos datos subió el error medio a 0,236 m y no incorporé ese cambio. No son mediciones de los objetivos internos del agente durante el partido.

## Cambios para la próxima prueba

- Con pelota cerca del arco propio, el apoyo ofrece una salida 3,5 m campo arriba en vez de esperar al lado del arquero dentro del radio de inactividad.
- En juego abierto y con pelota pegada a nuestra línea de gol, el atacante apunta el despeje hacia la banda más cercana, con componente hacia adelante, si el trayecto deja espacio para pasar junto al poste. Si no, despeja hacia adelante y hacia el centro del campo para alejar la pelota del poste. No cambié el arquero, el predictor ni la ejecución de patadas en reinicios.
- Para probarlo en la web: abrir `team/` de esta rama en Booster Studio, usar **Build Agent Only**, y subir el `.agent` que genera tu Studio (ver [guía](../docs/GUIA-LOCAL.md)). La geometría se verifica con pruebas unitarias; no equivale a un partido nuevo ni garantiza otra victoria.
