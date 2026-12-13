# Integración 0.8.4 (build 16) — sin sombra negra, menú limpio, mapa centrado

Feedback de William tras jugar la 0.8.3 (fotos del menú
principal con iconitos y del mapa Adventure, 2026-12-12
18:15 CST). La 0.9.0 grande está aprobada pero guardada
hasta que William diga «lanza la 0.9.0»: nada de ella aquí.

## 1. Fuera la sombra/placa negra

En sus fotos: rectángulo negro translúcido detrás del panel,
franjas negras detrás de cada botón del menú principal y
rectángulo negro detrás de Back. Causa: nodos `piedraSombra`
(negro al 55%) detrás del panel (`makeContainedMenu`), de la
textura de botón (rectángulo entero tras la losa ornamental),
de la losa dibujada, de las flechas, de los medallones del
juego, del marco de Caona y de tarjetas/píldoras del HUD.
Se eliminan todos (`MenuShadow084.hasBlackBacking = false`).
El velo `dim` de pantalla completa (pausa/victoria/derrota)
no es una placa y se queda; la sombra de texto de
`makeLabel` tampoco es placa y se queda.

## 2. Menú principal sin iconos ni candado

Fuera los iconitos de piedra de la 0.8.3 (brújula, pico,
huella, sol, engranaje) y el candado del Daily Challenge:
botones de piedra limpios, texto centrado, bloque de
`MainMenuLayout082`. Daily aún bloqueado: botón más oscuro
(alfa `MainMenuLayout084.dailyLockedAlpha` = 0,55); tocarlo
suena `locked-stone` (golpe sordo) sin entrar, con su
mensaje de siempre. Desbloqueado: normal. Sin título
Borikén, sin descripción, sin fragmentos/piedritas, sin
coquí/retrato/info de Caona.

## 3. Adventure centrado y sin textos de sombras

`MapLayout084` (panel 510, marco interior ±231 x ±124):
título x=0 y=210; filas desde y=184 (expandida 184,
cerradas 40, hueco 3, fondo -172); Back 160x40 y=-202,
dentro con aire. Cabecera expandida centrada como grupo
(-111,5..111,5): marco 61x54 en (-81,62) ya sin montarse
sobre la tableta 1 (techo de tabletas y=26, fondo del
marco y=35), nombre/checks centrados en x=36,5. Rejilla
5x2 centrada (-121..121), filas y=6/-38. Cerradas
centradas como grupo (-121,5..121,5): medallón x=-101,
nombre centrado x=-5,5 (máx 130), checks x=94,5.
Fuera «The boss opens at 10/10 shadows» (clave
`bossNeedsShadows` eliminada) y fuera el contador amarillo
«Shadows freed: X/50» del mapa (la clave
`shadowsFreedGlobal` se queda solo para la victoria).
La regla boss 10/10, el resplandor y RETAR siguen igual.

## 4. Botones piedra en Free Mode, Adventure y Daily

Los tres modos comparten HUD y pausa: medallones de piedra
`btnCCW`/`btnCW`/`btnPause`, `btnLine` losa de piedra
(solo Mina), botones de pausa y Back/Atrás en piedra,
todo sin sombra negra detrás, hit completo, hundimiento
con sonidito, legibles en 4 gravedades.

## 5. Pruebas y maquetas

`tools/test_084.py` + `tools/auditoria_084.py` (geometría
centrada sin solapes, sin `piedraSombra`, menú sin
iconos/candado y Daily oscuro, mapa sin textos de sombras,
botones piedra en tres modos, versión 0.8.4 (16)) y
`tools/preview_084.py` (maquetas, no capturas: menú limpio,
mapa EN/ES, mapa boss despierto, combate).
