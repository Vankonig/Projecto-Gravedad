# Borikén: El Corazón Roto — Notas de la 0.6.0 (build 8)

Versión 0.6.0, build 8 (`project.yml`: MARKETING_VERSION 0.6.0,
CURRENT_PROJECT_VERSION 8). SOLO lógica pura, balance, modelo y pruebas:
no se tocó arte ni escenas salvo lo mínimo para compilar la lógica, no
hubo checkout git ni subida a GitHub. La primera compilación real es la
de GitHub Actions (otro agente hace push/CI/IPA). Sin toolchain Swift en
esta máquina: la lógica Swift se verifica con sus espejos Python en
`tools/` (`combat_logic_mirror.py`, `board_logic_mirror.py`).

> **El código de Desarrollador NO aparece en este documento ni en el
> README.** Vive solo en `CombatLogic.swift` (`DeveloperLock`), su espejo
> y las pruebas. Aquí se le llama siempre "código de 4 dígitos".

## Qué cambió, en una frase por punto

1. **Líneas más rápido:** Normal 4.5/4.0/3.5/3.5/3.5 s, Hard
   3.5/3.0/2.5/3.0/2.5 s, Mina Libre 6.0 s al salir (suelo 3.0 s).
   Lateral ×1.5. La línea NO se tocó para balancear: si algo salía
   imposible, se bajó el HP (regla de William).
2. **10 corazones** en vez de 100 de vida. Expulsada = 1 corazón, ataque
   telegrafiado = 1 corazón (también en Hard; Hard ataca más seguido, no
   más fuerte). Al ganar se restauran los 10. Verde ya NO cura.
3. **Verde = escudo + carga de Corazón:** 1 escudo por cada 3 gemas
   verdes cobradas en el escalón (cadena incluida antes de dividir) y 1
   carga de Corazón por cada 3 verdes. 1–2 verdes no dan nada. **Azul ya
   no da escudo** (solo daño 3/gema): el escudo es escaso a propósito.
   **Tope: 5 escudos.** Con 5, la verde extra no suma escudo (sigue
   pegando su daño y cargando el Corazón). 1 escudo absorbe 1 corazón.
4. **Gema cemí (tipo 5): 40 de daño perforante** (William la bajó de 60:
   era demasiado). Máx 1 en tablero, máx 1 por pelea en spawns y 2 en
   bosses, nunca en la primera línea, solo con espacio. Match con ella =
   40 que pasa escudo/cristal, rompe rocas y suelta raíces en su lane, +2
   cargas de Corazón. Si no se rompe, se va con la siguiente línea (no
   farmeable). Como hay máx 1, adopta el tipo de la racha que toca
   ([X,X,cemí] y [cemí,X,X] son match).
5. **2 jefes nuevos:** Múcaro (4º, "El Árbol Hueco", oscuridad cada 25 s
   durante 4 s — solo visual, tablero jugable) y Sapo Concho (5º, "La
   Charca Escondida", lodo cada 20 s embarra 3 gemas: no intercambiables
   hasta match adyacente o cambio de gravedad). Orden: Juey, Guabá,
   Culebrón, Múcaro, Sapo Concho.
6. **Loop Aventura de 55 nodos:** 10 spawns → boss → 10 → boss… (jefes en
   11/22/33/44/55). Spawns = Sombras del Quebrantador, sin truco, HP
   Normal 60/80/100/100/100 por tramo, Hard ×2, línea 4.5→3.5 s
   (Hard −0.5 s). Normal: parejas el 35%. Hard: parejas hasta 65%,
   tríos el 30% (HP repartido, mismo temporizador). Desbloqueo secuencial;
   estrellas y Hard por nodo y dificultad.
7. **Desafío Diario = spawn aleatorio:** nodo `(díaDelAño−1) % 50` de la
   lista de spawns, regla por día del mes % 3 (líneas ×0.65 / Golpes ×2 /
   ataques ×1.5). Ya no es jefe 1–3.
8. **Bestiario de 5:** se desbloquea al liberar el nodo jefe. Cada animal
   tiene DOS imágenes (corrupta siempre visible; sana con candado hasta
   liberarlo, luego al lado o al tocar) y UNA línea de info real
   (verificada en la web 2026-12-11; fuentes abajo), que solo aparece
   DESPUÉS de liberarlo. Pista de misterio sin nombrar al siguiente
   animal. Contador "Sombras liberadas: X/50" en el mapa.
9. **Menú de verdad:** `MenuStyle.swift` — una sola familia (Avenir
   Next), piedra tallada + oro, título 27 / sección 20 / botón 19 /
   cuerpo 16 / nota 13, botón mínimo 260×52 (alto mínimo 44), panel máx
   336 pt. Menú principal, mapa, pausa, Ajustes, Bestiario, victoria y
   derrota con el mismo lenguaje.
10. **Sección Desarrollador en Ajustes:** se desbloquea tecleando el
    código de 4 dígitos en Ajustes. Dentro, **borrar todo el progreso y
    empezar de cero** con confirmación doble ("¿Seguro? Se borra todo:
    niveles, estrellas, fragmentos, Bestiario y récord de Mina Libre"),
    que borra TODAS las claves de UserDefaults del juego (13, en
    `GameKeys.allKeys`) y vuelve al intro. El borrado normal de Ajustes
    se queda como está (7 claves, sin récord de Mina ni ajustes).

## Balance final (modelo `tools/balance_060.py`, 80 partidas/celda, semilla 20261211)

Perfiles: lento (piensa 6.5 s, ve el 70%), medio (4.6 s, 88%), bueno
(3.2 s, 96%), dormido (8 s, 30%, casi no juega). El bot enumera todos
los swaps y se queda el mejor de 4: una mano real virando es más lenta,
así que estas duraciones son un suelo, no un techo. Salida completa en
`tools/balance_060_resultados.txt`.

### Jefes Normal — victorias del medio (objetivo) y del bueno

| Jefe | HP | Línea | Medio gana | Medio, victoria media | Bueno gana | Bueno, victoria mediana |
|---|---|---|---|---|---|---|
| 1 Juey | 200 | 4.5 s | 63/80 (79%) | 34.9 s | 76/80 (95%) | 30.7 s |
| 2 Guabá | 270 | 4.0 s | 43/80 (54%) | 41.9 s | 72/80 (90%) | 37.8 s |
| 3 Culebrón | 340 | 3.5 s | 43/80 (54%) | 43.0 s | 71/80 (89%) | 42.5 s |
| 4 Múcaro | 330 | 3.5 s | 38/80 (48%) | 40.4 s | 71/80 (89%) | 46.8 s |
| 5 Sapo Concho | 260 | 3.5 s | 38/80 (48%) | 35.7 s | 74/80 (93%) | 36.7 s |

Objetivos de estrellas (tiempo): 60/90/120/150/180 s. El modelo gana
muy por debajo de ellos — el tiempo NO es el filtro de las 3 estrellas;
lo es salir con 7+ corazones. El lento gana 21/11/7/7/12 de 80; el
dormido casi nada (4/2/0/0/0), como debe ser.

### Jefes Hard — victorias del bueno (objetivo)

| Jefe | HP | Línea | Bueno gana | Bueno, victoria media |
|---|---|---|---|---|
| 1 Juey | 500 | 3.5 s | 48/80 (60%) | 53.9 s |
| 2 Guabá | 420 | 3.0 s | 35/80 (44%) | 43.6 s |
| 3 Culebrón | 520 | 2.5 s | 44/80 (55%) | 44.8 s |
| 4 Múcaro | 400 | 3.0 s | 39/80 (49%) | 42.5 s |
| 5 Sapo Concho | 350 | 2.5 s | 35/80 (44%) | 32.8 s |

Hard es para el bueno: el medio gana 13/21/8/12/11 de 80. Objetivos de
estrellas Hard: 120/150/180/210/240 s (mismo criterio: el tiempo sobra,
mandan los corazones).

### Spawns (Sombras) — el loop se sostiene

Normal, medio, 1 sombra: tramo 0: 79/80, 18.2 s; tramo 1: 75/80,
18.7 s; tramo 2: 72/80, 20.2 s; tramo 3: 73/80, 21.4 s; tramo 4: 74/80,
20.7 s. En pareja (x2) el medio pierde ~1 partida más por tramo y tarda
~2 s más: el HP repartido no alarga la pelea. Hard, bueno, trío (x3):
79/77/75/68/67 de 80, 24.5/27.8/30.3/31.2/30.1 s. Hard, medio, trío:
71/62/39/47/37 de 80 (el tramo 2 Hard es el más duro para el medio).
Las peleas de spawn duran ~20 s en el modelo, por debajo de los 30–45 s
aspirados: el HP de spawn lo fijó William (60/80/100) y no se tocó; en
mano real serán más largas, y si en el playtest se sienten cortas la
perilla es el HP de spawn, nunca la línea.

### Por qué se bajó el HP tres veces (y nunca la línea)

Con 100 de vida, una expulsada costaba 4 (25 para caer). Con 10
corazones, una expulsada cuesta 1 (10 para caer): la pila mata 2.5 veces
antes. Primera medición (HP 200/325/480/600/700): el medio ganaba
63/38/29/7/1 de 80 — Múcaro y Sapo imposibles. Ronda 1
(200/300/380/380/300): 63/40/38/34/30. Ronda 2
(200/270/340/380/300 + Hard 500/420/520/400/350): 63/43/43/34/30.
Ronda 3 (solo jefes 4–5 Normal, 330/260): 63/43/43/38/38. Ahí se paró:
el medio queda en 48–79% por jefe (reintentable, sin bloqueo) y el bueno
en 89–95% Normal y 44–60% Hard. Bajar más dejaría al bueno por encima
del 90% en todo y las peleas por debajo de 35 s.

### Mina Libre

Línea 6.0 s al salir, −1 s por minuto, suelo 3.0 s (vertical; lateral
×1.5). Intacta en reglas y récord.

## Estrellas (corazones, no vida)

3 estrellas: 7+ corazones al salir y tiempo ≤ objetivo ×1.15. 2
estrellas: 4+ corazones y ≤ objetivo ×1.6. El resto, 1 estrella. Al
ganar, 10 corazones restaurados (`CombatState.restoreFullHearts`).

## Cemí — reglas exactas

- Tipo 5 en `BoardLogic` y en el espejo; `cemiDamage = 40` perforante
  (fijo, sin cadena ni multiplicador de amatista).
- Máx 1 en tablero (`spawnCemi` solo si no hay otra y hay espacio),
  máx 1 por pelea en spawns y 2 en bosses (`cemiSpawnedThisFight`,
  `cemiIsBossFight`, `beginFight(isBoss:)`).
- Nunca en la primera línea; solo con espacio. Si no se rompe, sale con
  la siguiente línea ANTES de que entre (`insertLine`): no cuesta
  corazón, no se expulsa por desborde, no bloquea la lane.
- Match: adopta el tipo de la racha (`findMatches`/`findRuns`). Rompe
  rocas de su lane en dirección de la gravedad y suelta raíces y lodo de
  su lane (las gemas se quedan). +2 cargas de Corazón.

## Lodo (truco del Sapo Concho)

- `muddyIDs` en el tablero, `SwapBlock.mud`. Gema embarrada: no se
  intercambia hasta match adyacente ortogonal o cambio de gravedad
  (`releaseMudAdjacent`, `onGravityChanged` suelta raíces Y lodo).
- Topes como raíces: máx 8, mín 8 libres. El Corazón también suelta
  lodo al dispararse. `copy` copia lodo y cemí.

## Sombras: grupos y reparto

- `ShadowFight.for_node(nodo, hard, groupSize)`, `groupSizeFor(hard,
  roll)`: Normal pareja el 35% (`roll < 0.35`), nunca trío; Hard trío el
  30% (`roll < 0.30`), pareja hasta 0.65. `splitHP(total, n)`: lo más
  parejo posible, resto a la primera (100 en 3 = 34/33/33).
- El daño pega a la primera sombra viva; el exceso de UN paquete no se
  derrama. `ShadowGroup` + `CombatState.from_shadow` +
  `restoreFullHearts`. Línea spawn Normal [4.5, 4.25, 4.0, 3.75, 3.5] s
  por tramo; Hard −0.5 s. Ataque sombra 1 corazón cada 12 s (10.5 Hard).

## Bestiario — las 5 líneas de info (exactas, verificadas)

Verificado en la web 2026-12-11. Fuentes: juey — Histopedia de Puerto
Rico, "Fauna de Puerto Rico: Crustáceos" (`Cardisoma guanhumi`,
semiterrestre, cuevas, sale de noche); guabá — "Fauna urbana de Puerto
Rico" (Phrynus longipes, la más común; pariente lejano de las arañas,
inofensivo, sin veneno, vive en cuevas, palpa con el primer par de
patas); culebrón — Wikipedia ES, `Chilabothrus inornatus` (boa endémica,
hasta 1.9 m, constricción); múcaro — CienciaPR / Wikipedia ES,
`Megascops nudipes` (único búho endémico de Puerto Rico, nocturno,
`nudipes` = pies desnudos); sapo concho — DRNA,
`Peltophryne lemur` (único sapo nativo de Puerto Rico, en peligro de
extinción, crestas supraorbitales prominentes).

1. Juey: "Cangrejo de tierra que vive en cuevas que excava en la costa
   y sale de noche a comer."
2. Guabá: "Araña látigo inofensiva, sin veneno, que vive en cuevas y
   palpa la oscuridad con sus patas largas."
3. Culebrón: "Boa endémica de Puerto Rico que crece hasta casi 2 metros
   y caza por constricción, sin veneno."
4. Múcaro: "El único búho endémico de Puerto Rico; caza de noche y su
   nombre significa «pies desnudos»."
5. Sapo Concho: "El único sapo nativo de Puerto Rico, en peligro de
   extinción, con crestas marcadas sobre los ojos."

La línea vive en `BestiaryEntry.infoLine` / `info_line` y solo existe
en la entrada, que solo existe tras liberar (`bestiaryEntry` devuelve
`nil` antes). Antes de liberar, la escena muestra solo nombre +
corrupta (`BestiaryEntry.images(for:)` + `LevelSpec`). Imágenes:
corrupta `bestiario-juey/guaba/culebron/mucaro/sapo`; sana
`juey-sano/guaba-sana/culebron-sano/mucaro-sano/sapo-sano` (las 5 sanas
las hizo el agente de arte, `tools/boriken_060_sanos.py`). Pistas de
misterio sin nombrar al siguiente animal: tras Juey "Algo se enreda
entre las raíces, esperando."; tras Guabá "Algo respira hondo dentro de
la cueva."; tras Culebrón "De noche, unos ojos se abren en el árbol
hueco."; tras Múcaro "Bajo el lodo, algo espera con la boca llena de
barro."; tras Sapo "El corazón late entero. Borikén respira." Trucos en
una línea: "Tira rocas." / "Enreda gemas en raíces." / "Vira la gravedad
y se esconde tras un cristal." / "Apaga la luz." / "Embarra gemas de
lodo."

## Desarrollador y borrado — reglas exactas

- `DeveloperLock`: buffer de dígitos; al completar 4 se comprueba y se
  vacía. 4 malos no dan pistas. Un dígito no numérico se ignora.
- `DeveloperWipe`: borrado total = 13 claves (`GameKeys.allKeys`:
  liberados, Hard, estrellas, diario, nodos, nodos Hard, sombras, récord
  Mina, récord cadena, sonido, vibración, sensibilidad, desbloqueo de
  desarrollador). Al borrarlo todo, la sección vuelve a bloquearse.
- Borrado normal de Ajustes = 7 claves (`GameKeys.normalWipeKeys`), sin
  récord de Mina ni ajustes. Sin cambios.
- El código de 4 dígitos NO está en ningún texto visible del juego, ni
  en el README, ni en estas notas. Solo en `CombatLogic.swift`, su
  espejo y las pruebas.

## Menú de verdad (`MenuStyle.swift`)

Una sola familia, Avenir Next (`fontHeavy`/`fontMedium`). Título 27,
sección 20, botón 19, cuerpo 16, nota 13. Botón mínimo 260×52, alto
mínimo 44. Panel máx 336 pt. Piedra tallada + oro, jerarquía clara,
botones grandes y legibles, nada solapado en las 4 gravedades. El mapa
de integración (`tools/INTEGRACION-060.md`) trae los puntos de enganche
para revisarlo a ojo con maquetas/capturas antes del push.

## Integración de escenas (0.6.0, hecha 2026-12-11)

Lo que se enganchó en `GameScene*.swift` siguiendo
`tools/INTEGRACION-060.md`. Sin compilación local Swift: la CI es el
compilador; lo que se pudo verificar aquí son espejos, pruebas,
auditoría y maquetas.

- **HUD de 10 corazones**: `layoutHeartsRow` (vertical 1 fila de 10 a
  20 pt; lateral 2 filas de 5 a 17 pt) con `corazon-rojo` lleno y
  `corazon-rojo-vacio` vacío. La píldora de vida vieja queda oculta
  pero se sigue actualizando; su umbral rojo se corrigió a `vida <= 3`
  (antes `<= 30`, siempre rojo con 10 corazones). Escudo `"🛡 n/5"`,
  tope 5. En grupo, barra `"a+b / total"` y nombre `"×N"`.
- **Cemí en el tablero**: `ensureNode` usa `gema-cemi` para el tipo 5;
  `insertLine` la siembra (nunca en la primera línea, cupo 1 en spawn
  / 2 en jefes) y limpia sus nodos cuando sale con la línea. Al
  cobrarla: `"¡CEMÍ! 40 perforante"`.
- **Mapa de 55 nodos**: 5 tramos de 11, serpiente de 2 columnas, 76 pt
  por fila. Spawns con `sombra-spawn`; jefes 11/22/33/44/55 con
  medallón (`enemy1/2/3`, `mucaro-mapa`, `sapo-mapa`) y etiqueta JEFE.
  Candado, número y estrellas Normal/Hard por nodo; contador
  `"Sombras liberadas: X/50"`. `btnPlay` salta al tramo del primer
  nodo sin liberar.
- **Múcaro y Sapo Concho**: `enemy4`/`enemy5` y `bg_n4`/`bg_n5`
  reutilizan arte existente (retratos del Múcaro y del Sapo; `bg_n2`
  ceiba para El Árbol Hueco, `bg_n1` vereda para La Charca Escondida).
  Oscuridad del Múcaro 4 s cada 25 s, solo visual: velo 1600×1600 en
  z 15, HUD en z 20 y menús en z 50. Lodo del sapo cada 20 s Normal /
  14 s Hard, 3 gemas, con overlays marrones ("LODO") que se refrescan
  tras cada escalón; el Corazón automático también suelta el lodo.
  Girar el aparato suelta raíces Y lodo.
- **Bestiario paginado**: 1 animal por página, panel 336×380;
  corrupta siempre a la izquierda, sana a la derecha con candado
  hasta liberar; la línea de info real solo aparece tras liberar.
- **Desafío Diario por nodo** y **Desarrollador en Ajustes**: teclado
  de 4 dígitos (4 puntos, nunca se ven los dígitos) y borrado con
  doble confirmación mostrando el texto exacto; borra las 13 claves,
  resetea sonido/vibración/sensibilidad y vuelve al intro, y la
  sección vuelve a bloquearse. El borrado normal se queda como está.
- **Intro nueva**: `intro-0.6.png` de fondo y sprite
  `titulo-boriken.png` (330×~130); sin corazón ni label BORIKÉN de
  código (nunca los dos). `"Fragmentos X de 5"` y
  `"0.6.0 · 5 niveles · Vankonig Studios"`.
- **Victoria/derrota con rama de nodo**: `"Nodo N liberado · Sombras
  liberadas: X/50"`, `"Siguiente nodo ›"` / `"Rejugar el nodo"`,
  `"Fragmento X de 5"`, estrellas de `lastStars`.
- **Fallos de compilación que traía el código 0.6.0** (la lógica sola
  no compilaba): el `switch` de `attemptSwap` no tenía caso `.mud`;
  `ensureNode` pedía `"gem5"` (inexistente); `spawnCemi` nunca se
  llamaba desde la escena; `LevelSpec` 4/5 referenciaban `enemy4/5` y
  `bg_n4/5`, que no existían en el catálogo. Todo corregido antes del
  push; los 4 assets nuevos se crearon copiando arte existente (ver
  § Archivos cambiados).
- **Maquetas** (`tools/preview_060.py`, 7 PNG en la raíz del proyecto,
  no se suben): intro, mapa, pelea de spawn, Múcaro, Sapo Concho, HUD
  de 10 corazones y cemí. Revisadas a ojo: nada solapado, una sola
  familia, botones ≥260×52. Ojo: en las maquetas el escudo, las
  estrellas y el candado van dibujados porque Noto no trae esos
  glifos; en iOS se ven con el sistema.

## Diario 0.6.0

Ya no es jefe 1–3: es un spawn aleatorio (nodo `(díaDelAño−1) % 50` de
los 50 spawns), regla por día del mes % 3. `DailyChallenge.modifiedSpec()`
devuelve un `LevelSpec` sintetizado con número `100+nodo` para reutilizar
el camino de combate de la escena. Día 345 (11 dic 2026) → nodo 49,
regla `slow_attacks`.

## Archivos cambiados

- `ProyectoGravedad/BoardLogic.swift` — tipo cemí 5, lodo, cemí comodín,
  salida de la cemí con la línea, `copy` con lodo/cemí.
- `ProyectoGravedad/CombatLogic.swift` (~1255 líneas) — corazones,
  escudo tope 5, cemí 40, jefes 4–5, loop 55, spawns/grupos, diario por
  nodo, Bestiario (imágenes + info), `GameKeys` (13), `DeveloperLock` +
  `DeveloperWipe`, estrellas en corazones, Mina 6.0 s.
- `ProyectoGravedad/MenuStyle.swift` (nuevo) — constantes del menú.
- `ProyectoGravedad/GameScene.swift`, `GameSceneCombat.swift`,
  `GameSceneMenus.swift` — integración completa 0.6.0 (HUD de 10
  corazones, cemí, mapa 55, Bestiario paginado, Desarrollador, diario
  por nodo, victoria/derrota de nodo; ver § Integración de escenas).
- `ProyectoGravedad/Assets.xcassets/enemy4.imageset` (`enemy4.png`,
  copia de `mucaro-retrato`), `enemy5.imageset` (copia de
  `sapo-retrato`), `bg_n4.imageset` (copia de `bg_n2.jpg`, ceiba),
  `bg_n5.imageset` (copia de `bg_n1.jpg`, vereda), cada uno con
  `Contents.json` y sus chunks en `assets-b64/` (11/11/3/4 chunks de
  datos). Reutilizan arte existente: no hay retratos ni fondos nuevos
  para los jefes 4–5.
- `tools/auditoria_060.py` (nuevo) — 61 casos de crash, 6 escenarios.
- `tools/preview_060.py` (nuevo) + 7 `preview-060-*.png` en la raíz
  (maquetas, no se suben).
- `tools/board_logic_mirror.py`, `tools/combat_logic_mirror.py` —
  espejos actualizados igual que el Swift.
- `tools/balance_060.py` (nuevo) + `tools/balance_060_resultados.txt`
  (salida completa, 80 partidas/celda).
- `tools/test_logic.py` — §13–15 y §19 reescritas a números 0.6.0,
  nueva §20 (`test_060`).
- `project.yml` — 0.6.0 / build 8. `README.md` — sección 0.6.0.
- `tools/INTEGRACION-060.md` (nuevo) — mapa de integración para el
  agente de escenas.
- `tools/balance_050.py` intacto (histórico). `IDEAS.md`: resistencias
  por color siguen ahí, sin implementar.

## Pruebas (corridas 2026-12-11, tras el último cambio de HP)

- `python3 tools/test_logic.py`: **312/312** (228 viejos actualizados +
  84 nuevos de la 0.6.0, incluidas 4 de Bestiario: imágenes, líneas de
  info exactas, una sola línea corta, info inexistente antes de liberar).
- `python3 tools/test_orientacion.py`: **30/30**.
- `python3 tools/test_giro_050.py`: **9/9**.
- Auditoría de crash en §20: giro a mitad de cascada con cemí + lodo +
  raíces, línea con cemí, Hard del sapo, mapa 55 completo, borrar
  progreso. Cero "croa" en Swift (Kukú dice "co-quí"); cero "60"
  referido a la cemí; Modo Caos no existe.
- `python3 tools/auditoria_060.py`: **61/61** (2026-12-11). Los 2
  fallos de la primera corrida eran del script, no de la lógica:
  `mudGems` con `min_free=8` en un tablero de prueba de 2 gemas no
  embarra nada (`free=2 <= 8`); se corrigió a `min_free=0` con
  comentario, igual que `test_logic.py`.
- `python3 tools/balance_060.py 80 20261211`: re-corrido 2026-12-11,
  mismos números que el balance final (medio 48–79% Normal, bueno
  89–95%).
- **Build #11 falló** (commit `c413af44`, log en `ci-output`):
  `CombatLogic.swift` — `extra argument 'trick' in call` en 3 sitios
  (Múcaro, Sapo, `hardSpec`). La lógica 0.6.0 declaró
  `let trick: BossTrick = .none` con valor por defecto y el init por
  miembros de Swift no admite pasar `trick:` en ese caso. Arreglo:
  sin default (`let trick: BossTrick`) y `trick:` explícito en los 7
  literales `LevelSpec` (`.none` en 1–3 y spawns, `.darkness` en 4,
  `.mud` en 5, `hardTrick` en Hard). Reintentado como build #12 con
  solo `CombatLogic.swift` + esta nota.

## Decisiones mías donde la tarea callaba (no de William)

- `playerMaxHP` se queda como nombre (10) para no romper la escena;
  ahora vale corazones.
- Verde: 1 escudo por cada 3 verdes; azul ya no da escudo.
- HP de spawns con tope 100 en tramos 4–5 (aprietan por la línea, no por
  más vida); Hard de sombras ×2.
- Truco del Múcaro solo visual (oscuridad 4 s, tablero jugable; HUD y
  pausa visibles).
- Estrellas reescaladas a corazones (3 con 7+ y ≤ ×1.15; 2 con 4+ y ≤
  ×1.6).
- El borrado total borra también `borikenDevUnlocked`: la sección vuelve
  a bloquearse.
