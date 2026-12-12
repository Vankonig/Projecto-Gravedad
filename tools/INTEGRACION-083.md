# Borikén 0.8.3 (build 15) — contrato de integración

Feedback de William tras la 0.8.2 (foto del mapa Adventure) +
añadido del splash. Bundle `com.vankonig.proyectogravedad`,
versión **0.8.3 build 15**. Progreso e idioma se conservan, sin
reseteo. HP/balance 0.7.2, icono, splash sol, checks verdes,
hit box completo e hundimiento intactos.

## 1. Mapa Adventure (`MapLayout083`, panel 510, interior ±231 x ±124)

Todo en coordenadas del jugador, origen en el centro del panel.

- Título AVENTURA/ADVENTURE: x=0, y=208, 28 pt, DENTRO del marco
  (borde superior ~222 < 231), sin botón encima.
- Contador amarillo global: x=0, y=178, 15.5 pt, oro.
  `Sombras liberadas: X/50` / `Shadows freed: X/50`. Es el ÚNICO
  contador de sombras del mapa.
- SIN contadores blancos por animal: fuera
  `segmentShadowsText` de la escena y la clave
  `shadowsFreedSegment` de la tabla. El conteo por tramo sigue
  en la lógica (`shadowsInSegment`), solo no se pinta.
- Filas: arriba y=164; expandida 176, cerradas 40, hueco 3,
  ancho 248. Total 348, fondo de filas y=-184.
- Back del mapa: 160x40 a 17 pt en x=0, y=-208 (fondo -228,
  dentro del marco), textura `boton-piedra`, texto Back/Atrás.
  Bloque del mapa [222, -228], centrado.
- Tramo expandido (relativo al centro de la fila, ±88):
  - Medallón con marco elemental D=44 (marco ~75x66) en
    x=-84, y=50. Si el tramo está bloqueado: alfa 0.55 y
    candado piedra+oro de 16 sobre el medallón (nunca sobre
    el nombre). Sin badge de check sobre el marco.
  - Nombre del boss centrado en x=42, y=68, 16.5 pt.
  - Checks del boss (Normal/Hard/Caos) en x=42, y=42,
    medallones de piedra de 18 pt, hueco 6.
  - 10 tabletas de piedra 46x40, columnas x=-98/-49/0/49/98,
    filas y=8 e y=-34. Tableta = losa dibujada piedra
    monumental (sombra, fondo marrón, filo de oro interior),
    esquinas redondeadas; NADA de círculos negros de borde
    fino. Filo: oro si abierta, verde si liberada, oro tenue
    y alfa menor si bloqueada. La disponible pulsa.
  - Dentro de la tableta: número (13 pt) o candado (15)
    centrado en y=8; checks de dificultad en y=-11,
    medallones de 13 pt, hueco 1 (verde / verde / verde con
    filo violeta; vacío = surco). Hit registrado 46x44.
  - Abajo: «El jefe se reta con 10/10 sombras» / «The boss
    opens at 10/10 shadows» centrado en y=-72 a 13.5 pt, o
    «Jefe liberado/Boss freed» en y=-72, o botón RETAR AL
    JEFE 228x36 a 16 pt en y=-70.
- Tramo cerrado (alto 40, relativo al centro):
  - Medallón D=24 (marco ~41x36) en x=-100, y=0; candado de
    16 sobre el medallón si bloqueado; sin badge de check.
  - Nombre alineado a la izquierda desde x=-74, y=0,
    15.5 pt, ancho máximo 137 (encoger solo si se pasa).
  - Checks del boss en x=94, y=0, medallones de 16 pt,
    hueco 3 (conjunto 67..121, sin tocar el nombre).
  - Sin contador blanco. La fila de Sapo Concho queda dentro
    del marco con aire (fondo de filas -184, Back en -208).

## 2. Back/Atrás en todos los menús secundarios

Nueva clave única `.back` = («Atrás», «Back»). Salen de la
tabla `backToMenu`, `backToMap`, `backToTitle`, `titleButton`
y `shadowsFreedSegment` (180 -> 176 claves). `mapButton`
(«Mapa/Map») se queda SOLO para la pareja de victoria
Mapa/Rejugar, que es acción, no volver.

Dicen Back/Atrás, estilo piedra como el resto, hit completo:
- Mapa Adventure: botón inferior 160x40 en y=-208 (arriba).
- Ajustes: último botón de la lista (248x48, hueco de siempre).
- Bestiario: centro de la fila de navegación (128x50).
- Dificultad: botón inferior 160x48 de siempre.
- Intro de nivel: botón inferior 150x48 de siempre.
- Derrota: botón inferior 160x48 de siempre.
- Fin de la Mina: botón inferior 248x48 de siempre.
- Teclado Desarrollador: la tecla «‹» pasa a decir
  Back/Atrás (misma tecla, mismo sitio, fuente que quepa).
No se renombran acciones: Rejugar/Replay, Siguiente nodo,
Ver en el Bestiario, OTRA VEZ, Otra vez, Seguir jugando,
Salir al mapa/título de pausa, pareja Mapa/Rejugar de
victoria. Los nombres internos de botón (btnMenu, btnMap,
btnHome, btnDiffBack, btnDevClose) y sus handlers no cambian.

## 3. Splash: brillo SOLO sobre el sol

Añadido de William: fuera la banda de brillo sobre el texto
VANKONIG STUDIOS de abajo; se queda solo la que cruza el
disco del sol. El nombre queda quieto. Todo lo demás igual:
fondo `splash-sol`, silencio, 2.70 s, saltable tocando.
En lógica pura: `SplashSol.shineOnName = false` (y espejo
`SHINE_ON_NAME = False`); la escena ya no crea la banda ni
la elipse del nombre. Prueba 083 vigila ambas cosas.

## 4. Versión

`project.yml`: MARKETING_VERSION 0.8.3, CURRENT_PROJECT_VERSION
15. Fallback de versión en escena `?? "0.8.3"`. Cabeceras de
archivo actualizadas a 0.8.3 donde se toque el archivo.

## 5. Sugerencias aprobadas por William (17:33 CST)

1. **Iconitos de piedra en el menú principal**: medallita
   tallada (círculo de piedra marrón, filo de oro, glifo dorado
   dibujado en escena, sin emoji ni palabras) a la izquierda de
   cada botón, dentro del botón y de su hit box, hundiéndose
   con él (hija de `btnInner`): brújula = Aventura, pico =
   Modo Libre, sol = Desafío Diario, huella = Bestiario,
   engranaje = Ajustes. Icono en x=-88 (radio 16), etiqueta
   desplazada a x=+14 en los 5 botones para alinear limpio sin
   descentrar el menú; botones y bloque como en la 0.8.2.
   En lógica pura: `MainMenuIcon083` con los 5 pares
   botón->icono y las medidas; espejo y prueba 083.
2. **Sonido de nodo bloqueado**: golpe sordo de piedra nuevo,
   `locked-stone.wav` (procedural, ~0.28 s, grave y apagado,
   distinto del sonidito de botón y del «denied»), al tocar
   nodo de sombra bloqueado, boss bloqueado o tramo bloqueado
   en el mapa. El nodo disponible suena normal (piedra).
   Respeta sonido apagado (`SoundEngine.enabled`, como todo).
   En lógica pura: `LockedStoneSound` (recurso + volumen);
   espejo y prueba 083 (archivo existe, duración, distinto
   de button-stone/denied por hash). El wav viaja como los
   demás: `ProyectoGravedad/Sounds/`, `AssetsBase64/` y
   `assets-b64/` (push de assets con [skip ci]).
3. **Boss despierta a 10/10**: con el tramo en 10/10 y boss
   sin liberar (`bossReady`), en el mapa el medallón del boss
   lleva un resplandor violeta detrás (ojos que brillan más)
   y pulsa suave; el botón RETAR AL JEFE sigue centrado y
   limpio como en §1. Sin texto nuevo. En lógica pura el
   estado ya existe (`segmentState.bossReady`); prueba 083
   vigila bossReady solo a 10/10 y la escena vigila el
   resplandor+pulso en ese estado.

## 6. Botones del juego en piedra + diseño del portrait de Caona

Pedido de William (17:36 CST): botones dentro del juego con la
estética de piedra de los menús y un diseño para el portrait
de Caona.

1. **Botones tocables en juego/combate/Mina, todos piedra:**
   - `btnCCW`/`btnCW` (↺ ↻) y `btnPause` (❚❚): medallón de
     piedra tallada (sombra, disco de piedra marrón, filo de
     oro grueso, anillo interior tallado, rombitos de oro
     arriba/abajo como las flechas del Bestiario, glifo dorado
     grande y legible). Mismo tamaño e hit 48x48 de siempre,
     `btnInner` para hundirse, sonidito de piedra al tocar
     (ya lo hacen). Nada de circulito plano de borde fino.
   - `btnLine` (+LÍNEA, solo Mina): losa de piedra dibujada
     como hasta ahora (ya es piedra monumental), texto dorado.
   - Chips Corazón/gravedad: NO son botones (automáticos),
     no se tocan; ya viven en tarjeta de piedra.
   - Pausa en batalla: botones de piedra de los menús (sin
     cambio). Posiciones del HUD sin cambio: no tapan tablero
     ni pelean con la Dynamic Island en las 4 gravedades.
   - En lógica pura: `GameButtonStyle083` (medallón: radio,
     filo, glifo, hit) + espejo + prueba 083 (sin estilo viejo
     en makeCircleButton, btnInner presente).
2. **Marco/diseño del portrait de Caona en combate y Mina:**
   tableta arqueada de piedra tallada detrás del portrait
   (el arte circular de Caona no se toca: misma cara, mismo
   vestuario, 3 reacciones normal/dolor/celebración): arco de
   piedra marrón con filo de oro, filo interior, disco dorado
   pequeño en lo alto del arco y dos rombitos de oro a los
   lados, plinto de piedra abajo. Diseño geométrico original,
   sin símbolos sagrados copiados ni soles con cara, sin
   texto. Escala con el portrait (44 combate vertical, 56
   lateral, 52/56 Mina) vía un solo helper
   `setCaonaPortraitSize(_:)` que sustituye los ajustes
   directos de `caonaSprite.size`; el marco vive en
   `caonaWrap` detrás de `caonaReactNode` (las reacciones
   mueven el portrait, el marco se queda). No tapa el tablero:
   crece ~5-6 pt por lado sobre los huecos actuales.
   En lógica pura: `CaonaFrame083` (proporciones del marco
   respecto al portrait) + espejo + prueba 083 (marco en las
   4 gravedades/tamaños sin salirse de su hueco).
3. Maqueta nueva: `preview-083-combate.png` (combate vertical
   con botones medallón de piedra y Caona con su marco en la
   tarjeta del jugador) y si cabe lámina lateral/gravedades.
