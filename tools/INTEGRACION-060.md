# Borikén 0.6.0 — Mapa de integración para el agente de escenas

Lógica pura ya implementada y probada (312/312 + 30/30 + 9/9). Este
documento dice DÓNDE enganchar cada cosa en la escena. No cambies
números de balance aquí: si algo se siente mal en la mano, la perilla es
el HP enemigo (`CombatLogic.swift`, `LEVELS` / `hardSpec`), nunca la
línea. Detalle completo en `NOTAS-0.6.0.md`.

> **El código de Desarrollador NO aparece en este documento.** Se le
> llama siempre "código de 4 dígitos". Vive solo en `CombatLogic.swift`
> (`DeveloperLock`), su espejo y las pruebas.

## 0. Qué ya está enganchado (toques mínimos de esta versión)

- `GameScene.swift`: `makeLabel` usa una sola familia (Avenir Next, vía
  `MenuStyle`); `didMove` carga `borikenNodos`, `borikenNodosHard` y
  `borikenSombras`.
- `GameSceneCombat.swift`: `startCombat` resuelve el diario por nodo
  (`daily.node`) y llama `board.beginFight(isBoss: spec.number <= 5)`; si
  el número es >100 construye `CombatState(shadow:)`; la victoria tiene
  rama de nodo (estrellas objetivo 45 s Normal / 60 s Hard,
  `recordNodeStars`, `liberateNode`,
  `addShadowsLiberated(c.shadowGroup?.hp.count ?? 1)`).
- `GameSceneMenus.swift`: el diario usa `reto.node` / `canPlayNode`; el
  borrado normal usa `GameKeys.normalWipeKeys`; `btnRestart` en pelea
  diaria reinicia por `daily.node`.

## 1. Estructuras y funciones nuevas (Swift, `CombatLogic.swift` / `BoardLogic.swift`)

| Símbolo | Qué es | Dónde se usa en escena |
|---|---|---|
| `CombatBalance.playerMaxHP = 10` | Corazones, no 100 de vida | HUD de corazones (§2) |
| `CombatBalance.shieldMax = 5` | Tope de escudos | HUD escudo n/5 (§2) |
| `CombatBalance.greenGemsPerShield = 3`, `greenGemsPerHeartCharge = 3` | Verde: 1 escudo y 1 carga / 3 verdes | Nada visible directo; el escudo sube solo |
| `CombatBalance.cemiDamage = 40`, `cemiHeartCharge = 2` | Cemí perforante | Efecto al cobrar cemí (§4) |
| `BoardLogic` tipo 5 (cemí), `LineResult.cemiRemoved`, `MatchStep.cemiCleared / cemiLaneRoots / cemiLaneMud`, `muddyIDs`, `SwapBlock.mud` | Cemí + lodo en tablero | §4, §6 |
| `Board.spawnCemi`, `beginFight(isBoss:)`, `releaseRoots`, `releaseMud`, `releaseMudAdjacent`, `releaseAllMud`, `onGravityChanged` (suelta raíces Y lodo) | Reglas de tablero | Llamadas ya hechas desde combate; no tocar |
| `LevelSpec` ×5, `hardSpec(n)` | Jefes 1–5 Normal/Hard | Mapa, pelea, Bestiario |
| `BossTrick.darkness(interval:duration:)`, `.mud(interval:count:)` | Trucos Múcaro/Sapo | §5, §6 |
| `CombatState.restoreFullHearts()` | 10 corazones al ganar | Victoria |
| `MatchEffects.compute` con `cemiCount` | Paquete de 40 + escudo verde | Resolución de matches |
| `AdventureLoop` (55 nodos, jefes 11/22/33/44/55), `GameProgress.nodesLiberated / nodesHardLiberated / shadowsLiberated`, `liberateNode`, `recordNodeStars`, `shadowsFreedText` ("Sombras liberadas: X/50") | Loop Aventura | §7 |
| `ShadowFight.for_node(nodo, hard, groupSize)`, `groupSizeFor`, `splitHP`, `ShadowGroup`, `CombatState.from_shadow` | Spawns en grupo | §7 |
| `DailyChallenge`, `modifiedSpec()` (número `100+nodo`) | Diario por spawn | §8 |
| `BestiaryEntry` (+ `images(for:)`, `infoLine(for:)`, `trickLine`, `nextHint`) | Bestiario de 5 | §9 |
| `GameKeys` (13 claves, `allKeys`, `normalWipeKeys`), `DeveloperLock`, `DeveloperWipe` | Claves + Desarrollador | §10 |
| `MenuStyle` (`fontHeavy/fontMedium`, tamaños 27/20/19/16/13, botón mín. 260×52, alto mín. 44, panel máx. 336 pt) | Menú de verdad | §3 |

## 2. HUD de combate — qué dibujar y de dónde sale

- **Corazones: 10 rojos.** `CombatState.playerHP` (0–10). Un corazón
  lleno por punto. Expulsada y ataque telegrafiado quitan 1 corazón
  (Hard igual: ataca más seguido, no más fuerte). Al ganar, 10 de nuevo.
  `heal` queda siempre a 0: la verde YA NO cura — no dibujes "+vida"
  verde en ningún sitio.
- **Escudo: contador `n/5`, siempre visible en pelea.** `CombatState.shield`
  (0–5). Ejemplo: escudo 3/5. El escudo absorbe 1 corazón por golpe,
  antes que la vida. Con 5, la verde extra NO suma escudo (sigue pegando
  daño y cargando el Corazón): no muestres "+1 escudo" cuando está lleno.
- **Corazón (carga):** como en 0.5.0, 6 cargas = disparo de 38. La verde
  aporta 1 carga por cada 3 verdes; la cemí +2.
- **Cemí en tablero:** piedra de tres puntas, distinta de las 4 gemas.
  Al cobrarse: destello + "40" perforante (pasa escudo/cristal), rompe
  rocas y suelta raíces en su lane. Si sale con la línea sin romperse,
  que se vea salir (no es un bug: no es farmeable).
- **Grupo de sombras (spawns):** `CombatState.shadowGroup.hp` es el
  array de HP por sombra (1–3). Dibuja UNA barra por sombra viva, con el
  mismo temporizador de línea para el grupo. El daño pega a la primera
  viva. Contador de grupo "×2" / "×3" junto al nombre "Sombra del
  Quebrantador".
- **Cristal del Culebrón:** etapas por `crystal_stage(hp, maxHP)` con
  maxHP ahora 340 (Normal) / 520 (Hard): intacto >75%, agrietado >50%,
  fracturado >25%, a punto ≤25%.

## 3. Menú de verdad — puntos de enganche y revisión a ojo

`MenuStyle.swift` es la única fuente de estilo: Avenir Next
(`fontHeavy`/`fontMedium`), título 27, sección 20, botón 19, cuerpo 16,
nota 13; botón mínimo 260×52 (alto mínimo 44); panel máx. 336 pt;
piedra tallada + oro. Aplica a: menú principal, mapa, pausa, Ajustes,
Bestiario, victoria y derrota.

**Checklist de revisión a ojo con maquetas/capturas ANTES del push**
(William lo pidió así):

1. Cada pantalla en las **4 gravedades** (abajo, arriba, izquierda,
   derecha): nada solapado, nada cortado, botones completos.
2. Una sola familia de fuente en todas las pantallas: nada de
   Georgia-Bold ni segundas fuentes (quedó eliminada de `makeLabel`;
   si aparece, es un resto).
3. Jerarquía clara: título > sección > botón > cuerpo > nota. El botón
   principal de cada pantalla es el más grande y legible.
4. Botones ≥260×52 en menú/mapa/pausa/Ajustes/Bestiario/victoria/
   derrota; en pelea, el botón de pausa visible siempre, también
   durante la oscuridad del Múcaro (§5).
5. Mapa de 55 nodos legible: nodo actual, bloqueados con candado,
   jefes 11/22/33/44/55 marcados, estrellas por nodo y dificultad,
   contador "Sombras liberadas: X/50" (`shadowsFreedText`).

## 4. Cemí — enganche visual

- Asset: piedra de tres puntas (tipo 5). Máx 1 en tablero: si la escena
  siembra líneas, que `spawnCemi` decida (ya lo hace la lógica).
- Al entrar una línea nueva con una cemí sin romper en el tablero: la
  cemí sale ANTES de que entre la línea (la lógica la saca en
  `insertLine`). No cuesta corazón ni se expulsa por desborde.
- Sonido/efecto propio al cobrarla (40 perforante): distinto del match
  normal, porque atraviesa cristal y escudo.

## 5. Múcaro — oscuridad

- `BossTrick.darkness(interval: 25.0, duration: 4.0)` Normal; Hard cada
  18 s. **Solo visual:** el tablero se pone tenue 4 s pero sigue siendo
  jugable; HUD y botón de pausa SIEMPRE visibles (nunca tapados por el
  overlay). La lógica no bloquea input durante la oscuridad: no lo
  hagas tú tampoco.
- Arte pendiente: `enemy4`, `bg_n4` (ver §11).

## 6. Sapo Concho — lodo

- `BossTrick.mud(interval: 20.0, count: 3)` Normal; Hard cada 14 s.
  Cada truco embarra 3 gemas al azar (`muddyIDs`).
- Gema embarrada: aspecto de lodo + **no intercambiable** (la lógica ya
  bloquea el swap con `.mud`). Se suelta con match adyacente ortogonal
  o al cambiar la gravedad (`releaseMudAdjacent` / `onGravityChanged`).
  Topes: máx 8 embarradas, mín 8 libres — si el tablero está casi lleno
  de lodo, el truco embarra menos.
- Arte pendiente: `enemy5`, `bg_n5`, overlay de lodo (ver §11).

## 7. Mapa de 55 nodos

- `AdventureLoop.NODE_COUNT = 55`; jefes en 11/22/33/44/55
  (`bossNode(forLevel:)`); `canPlayNode(nodo)`: el 1 siempre, cada uno
  abre el siguiente; `isNodeLiberated`, `canPlayHardNode`.
- Estrellas por nodo y dificultad: clave `n<N>-normal` / `n<N>-hard`
  (`recordNodeStars`, `nodeStars`). Hard por nodo solo tras liberar
  ese nodo en Normal.
- Al liberar un nodo jefe: fragmento + Bestiario + desbloqueo del tramo
  (`liberateNode` sincroniza `liberated` del jefe). Sombras: cada
  sombra liberada suma 1 (`addShadowsLiberated`, tope 50).
- Spawns: `ShadowFight.for_node(nodo, hard, groupSize)`; línea Normal
  [4.5, 4.25, 4.0, 3.75, 3.5] s por tramo, Hard −0.5 s; ataque 1 corazón
  cada 12 s (10.5 Hard). Grupos: Normal pareja 35%, Hard pareja hasta
  65% / trío 30% (`groupSizeFor`).

## 8. Desafío Diario

- `DailyChallenge` de hoy: `reto.node` (1–50, spawn) y `reto.rule`.
  `modifiedSpec()` devuelve `LevelSpec` con número `100+nodo`: la escena
  lo trata como pelea normal (ya enganchado en `startCombat`).
- Si el nodo del día está bloqueado (`canPlayNode` false), no se juega.
  Sin servidor: todo por fecha del dispositivo.

## 9. Bestiario — doble imagen + línea de info

**Regla de oro: la versión sana y la línea de info NUNCA se ven antes de
liberar al animal. Antes: solo nombre + corrupta.**

- Entrada: `GameProgress.bestiaryEntry(nivel)` — `nil` si sigue
  poseído (la escena muestra "???" + corrupta). Al liberar el nodo jefe
  (11/22/33/44/55), la entrada existe.
- **Dos imágenes por animal** (`BestiaryEntry.images(for:)`):
  - Corrupta (siempre visible): `bestiario-juey`, `bestiario-guaba`,
    `bestiario-culebron`, `bestiario-mucaro`, `bestiario-sapo`.
  - Sana (candado/sombra hasta liberar; después, al lado o al tocar
    para cambiar): `juey-sano`, `guaba-sana`, `culebron-sano`,
    `mucaro-sano`, `sapo-sano` (arte ya entregado por el agente de arte,
    `tools/boriken_060_sanos.py`: `bestiario-<animal>-sano.png` 512 y
    `<animal>-sano.png` 760; misma pose que la corrupta, sin cristales
    violetas).
- **Línea de info** (`BestiaryEntry.infoLine(for:)` / `info_line`): una
  sola línea corta, dato real verificado, junto a la entrada, SOLO
  después de liberarlo. Exactas:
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
- Truco en una línea (`trickLine`): "Tira rocas." / "Enreda gemas en
  raíces." / "Vira la gravedad y se esconde tras un cristal." /
  "Apaga la luz." / "Embarra gemas de lodo."
- Pista del siguiente (`nextHint`, sin nombrar al animal): tras Juey
  "Algo se enreda entre las raíces, esperando."; tras Guabá "Algo
  respira hondo dentro de la cueva."; tras Culebrón "De noche, unos ojos
  se abren en el árbol hueco."; tras Múcaro "Bajo el lodo, algo espera
  con la boca llena de barro."; tras Sapo "El corazón late entero.
  Borikén respira."
- Medallones 4–5: pendientes (ver §11).

## 10. Ajustes — sección Desarrollador

- La sección "Desarrollador" aparece SOLO tras teclear el código de 4
  dígitos en Ajustes (`DeveloperLock.enterDigit` / `enterDigits`;
  `unlocked`). El código NO se muestra en ningún texto visible del
  juego, ni en el README, ni en `NOTAS-0.6.0.md`. No lo escribas en
  ninguna etiqueta, placeholder, pista ni comentario visible.
- Dentro, una sola opción: **borrar todo el progreso y empezar de
  cero**. Doble confirmación con el texto exacto: "¿Seguro? Se borra
  todo: niveles, estrellas, fragmentos, Bestiario y récord de Mina
  Libre". Al confirmar: `DeveloperWipe.wipeAll()` borra las 13 claves
  de `GameKeys.allKeys` y la escena vuelve al intro.
- El borrado normal de Ajustes NO cambia: usa `GameKeys.normalWipeKeys`
  (7 claves; conserva récord de Mina y ajustes).
- Al borrarlo todo, `borikenDevUnlocked` también se borra: la sección
  vuelve a bloquearse (hay que teclear el código otra vez).

## 11. Qué queda para el agente de escenas (NO es lógica)

- Mapa de 55 nodos con estrellas por nodo/dificultad, candados, jefes
  marcados y contador "Sombras liberadas: X/50".
- HUD de grupo de sombras (1–3 barras, mismo temporizador) y contador
  de escudo `n/5` + 10 corazones rojos.
- Medallones de Bestiario 4–5 (Múcaro, Sapo Concho) + vista doble
  corrupta/sana con candado + línea de info tras liberar.
- Arte: `enemy4` / `enemy5`, `bg_n4` / `bg_n5`, overlay de oscuridad del
  Múcaro (tenue, jugable, HUD/pausa visibles), overlays de lodo.
- Menú de verdad con `MenuStyle` + revisión a ojo en las 4 gravedades
  (§3, checklist antes del push).
- Pantallas de victoria/derrota con el mismo lenguaje (piedra + oro,
  Avenir Next).

## 12. Números que NO se tocan desde la escena

Líneas Normal 4.5/4.0/3.5/3.5/3.5 s, Hard 3.5/3.0/2.5/3.0/2.5 s, Mina
6.0 s; HP Normal 200/270/340/330/260, Hard 500/420/520/400/350; cemí
40; escudo tope 5; verde 1 escudo y 1 carga por cada 3. Si el playtest
pide ajustar, se hace en `CombatLogic.swift` + espejo + pruebas, nunca
con constantes locales en la escena.

## 13. Verificación rápida (espejos Python, sin Xcode)

```
python3 tools/test_logic.py        # 312/312
python3 tools/test_orientacion.py  # 30/30
python3 tools/test_giro_050.py     # 9/9
python3 tools/balance_060.py 80 20261211   # modelo; salida en tools/balance_060_resultados.txt
```
