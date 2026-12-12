# Borikén 0.7.0 — Mapa de integración para el agente de escenas

Lógica pura ya implementada y probada. Este documento dice DÓNDE
enganchar cada cosa en la escena. No cambies números de balance aquí:
si algo se siente mal en la mano, la perilla es el HP enemigo
(`CombatLogic.swift`, `LEVELS` / `hardSpec` / `chaosSpec`), nunca la
línea. Detalle completo en `NOTAS-0.7.0.md` y el contrato de
desbloqueo en `tools/DESBLOQUEO-070.md` (léelo antes de tocar el mapa).

> **El código de Desarrollador NO aparece en este documento.** Se le
> llama siempre "código de 4 dígitos". Vive solo en `CombatLogic.swift`
> (`DeveloperLock`), su espejo y las pruebas.

> **Versión: 0.7.0 (build 9).** `project.yml` debe quedar en
> `MARKETING_VERSION: "0.7.0"` / `CURRENT_PROJECT_VERSION: "9"` (ya
> está así en el proyecto) y el IPA debe llamarse
> **`Boriken-0.7.0.ipa`**. El texto de versión visible del título debe
> decir **`0.7.0 · 5 niveles · Vankonig Studios`** (hoy dice 0.6.0 en
> `GameSceneMenus.swift`, `showTitle`). El asset de fondo sigue
> llamándose `intro-0.6` (no se renombra el asset, solo el texto).

---

## 0. PUERTA DE CALIDAD — LOS MENÚS DE VERDAD (prioridad de William)

**Esto es lo primero de este build y es bloqueante. Si algún menú sigue
viéndose como el viejo, NO SE SUBE: se corrige primero.**

### 0.1 Qué hay que hacer

Rediseño completo de los menús a **pantalla completa**:

- **Isla oscura** de fondo a pantalla completa (el fondo oscuro de la
  isla, no un velo sobre el tablero ni un panel pequeño flotando).
- **Piedra tallada grande + oro**: los paneles y botones son piedra
  tallada grande con filo de oro (`MenuStyle` + `HUDPalette`: piedra,
  piedra hondo, oro, oro luz). Nada de paneles pequeños de 326–336 pt
  flotando sobre el juego: el menú OCUPA la pantalla.
- **Una sola fuente**: Avenir Next en todo (`MenuStyle.fontFamily`,
  `fontHeavy`, `fontMedium`). Nada de Georgia-Bold ni segundas fuentes.
- **4 botones grandes** en el menú principal: AVENTURA, DESAFÍO
  DIARIO, MODO LIBRE, BESTIARIO (botón mínimo 260×52, alto mínimo 44,
  `MenuStyle.buttonMinWidth/buttonMinHeight`). AJUSTES es entrada
  secundaria (engranaje o texto pequeño), NO un quinto botón grande
  que rompa la rejilla.
- **Nada solapado en las 4 gravedades** (abajo, arriba, izquierda,
  derecha): cada pantalla se revisa en las 4 orientaciones, con el HUD
  rotando como corresponde. Botones completos, nada cortado, nada
  pisando a nada.

### 0.2 Qué es "el viejo" (lo que hay que quitar)

Hoy los menús son overlays con panel pequeño (`makeOverlay` + panel de
326–336 pt) sobre el fondo del juego: menú principal con tarjeta de
jugador 330×150 + 5 botones en columna, Ajustes/Bestiario/pausa en
panel 336×380, mapa en overlay con pestañas TRAMO. **Ese aspecto es el
viejo.** Si después del rediseño una pantalla se sigue viendo así
(panel pequeño flotando, 5 botones iguales en columna, velo fino sobre
el tablero), esa pantalla **no pasa la puerta** y no se sube.

### 0.3 Cómo se verifica (obligatorio, antes del push)

1. **Maquetas primero**: genera maquetas PNG de CADA pantalla con
   `tools/preview_070.py` (nuevo; sigue el patrón de
   `tools/preview_060.py`: 7 PNG en la raíz del proyecto, no se suben)
   o capturas del simulador/dispositivo, y revísalas **a ojo** antes
   del push. Sin maquetas revisadas, no hay push.
2. **Checklist por pantalla** (todas en las 4 gravedades): título/
   intro, menú principal, mapa agrupado (§3), pausa, Ajustes (+
   teclado Desarrollador), Bestiario, intro de nivel, victoria
   ("¡Completado!", §5), derrota (§5).
3. En cada pantalla: una sola familia de fuente; jerarquía clara
   (título > sección > botón > cuerpo > nota); botones ≥260×52
   (≥44 de alto los secundarios); nada solapado ni cortado; el botón
   principal es el más grande y legible.
4. **Regla de bloqueo:** si UNA pantalla falla el checklist, **no se
   sube nada**: se corrige primero y se vuelve a revisar a ojo. El
   resto del build (lógica 0.7.0, mapa agrupado, Caos, sol) no se
   entrega con menús viejos.

---

## 1. Estructuras y funciones nuevas (Swift, `CombatLogic.swift` / `BoardLogic.swift`)

| Símbolo | Qué es | Dónde se usa en escena |
|---|---|---|
| `Difficulty.chaos` | Tercera dificultad (NO es "Modo Caos") | Selector de dificultad (§2), mapa, pelea |
| `LevelSpec.chaosSpec(n)` | Jefe en Caos (HP 1500–2400, líneas 2.5/2.0) | Pelea, intro de nivel |
| `VictoryText.title = "¡Completado!"` | Título de victoria, sin estrellas | Victoria (§5) |
| `GameProgress.checksFor / checkMark` | Checks por nodo/dificultad; color dorado/violeta | Mapa (§3), selector (§2) |
| `GameProgress.canPlayNode(n, difficulty:)` | ÚNICA puerta de entrada (ver DESBLOQUEO-070) | Mapa, `startCombat` |
| `GameProgress.liberateNode(n, difficulty:)` | Libera nodo + espejo del jefe | `checkCombatEnd` |
| `AdventureLoop.spawnNodes(inSegment:)`, `bossNode(inSegment:)`, `firstNode(inSegment:)` | Tramos agrupados | Mapa (§3) |
| `GameProgress.isSegmentOpen / segmentState / segmentShadowsText / canChallengeBoss / availableNode` | Estado del nodo grande | Mapa (§3) |
| `VictoryDestination`, `victoryDestination(node:)` | Jefe → Bestiario; spawn → siguiente nodo | Victoria (§5) |
| `RetryContext`, `retryContext(node:difficulty:isDaily:)` | Reintento rápido sin mapa | Derrota (§5), pausa |
| `GameProgress.autoLiberation(level:)` | Liberación automática → Bestiario | Victoria (§5) |
| `BestiaryEntry.bigNodeArt(level:liberated:)` / `GameProgress.bigNodeArt(level:)` | Arte del nodo grande (el boss te mira) | Mapa (§4) |
| `BestiaryEntry.sunLine` | "El sol viejo de la isla limpia la oscuridad." | Tutorial / Bestiario (§6) |
| `Board.sunType = 6`, `spawnSun`, `sunCount`, `LineResult.sunRemoved`, `MatchStep.sunCleared`, `MatchEffects.sunCleared / clearsDarkness` | Piedra del Sol | Tablero (§6) |
| `CombatBalance.sunDamage = 25`, `sunShield = 1` | Sol: 25 perforante + 1 escudo | Efecto al cobrar el sol (§6) |
| `CombatBalance.chaosLineGraceSeconds = 2.0` | Gracia tras giro en Caos | Pelea |
| `ShadowFight.forNode(node, difficulty:, groupSize:)`, `groupSizeFor(node, difficulty:, roll:)` | Sombras en Caos (3–4, HP ×3) | Pelea de spawns |
| `GameKeys.nodesChaos = "borikenNodosCaos"`, `chaosLiberated = "borikenCaosLiberados"` | Claves NUEVAS (cargar + guardar) | `didMove`, `checkCombatEnd` (§8) |
| `GameKeys.legacyStars = "borikenEstrellas"` | LEGADO: solo se borra, nunca se lee/escribe | Borrados (§8) |
| `DeveloperWipe.confirmationText` (nuevo texto, sin "estrellas") | "¿Seguro? Se borra todo: niveles, fragmentos, Bestiario y récord de Mina Libre" | Ajustes (la escena ya lo lee: se actualiza solo) |

---

## 2. Selector de dificultad (3 dificultades, no 2)

`showDifficulty(level:)` hoy tiene 2 botones (NORMAL / HARD). En 0.7.0
tiene **3**: NORMAL, HARD, **CAOS**.

- NORMAL: siempre que el nodo esté abierto (`canPlayNode(n, .normal)`).
- HARD: solo si ese nodo se completó en Normal
  (`canPlayNode(n, .hard)`); si no, botón con candado + texto
  "Hard se desbloquea al completar este nodo en Normal."
- CAOS: solo si ese nodo se completó en Hard
  (`canPlayNode(n, .chaos)`); si no, botón con candado + texto
  "Caos se desbloquea al completar este nodo en Hard."
- Cada botón enseña sus checks (`checkMark(node:difficulty:)`): el de
  Caos, en violeta cuando está completado.
- Texto visible: solo **"Caos"** como dificultad, **nunca "Modo Caos"**.
  (El "Modo Caos" libre de mover gemas en cualquier dirección, rechazado
  en la 0.5.0, no existe.)
- `btnDiffHard` / `btnDiffNormal` siguen igual; añade `btnDiffChaos`
  con la misma guarda (`canPlayChaosNode` / `canPlayNode(n, .chaos)`).
- Nota al pie: "Caos: más vida, líneas rapidísimas, en grupos de 3 o 4
  sombras." (spawns) / "Caos: más vida, líneas rapidísimas, trucos
  cada 10–12 s." (jefes).

---

## 3. Mapa agrupado: 5 nodos grandes (no 55 sueltos)

El mapa viejo (5 pestañas TRAMO × 11 nodos en serpiente de 2 columnas,
`btnSeg0...4`, `makeAdventureNode`, `mapSegment`) **se sustituye** por
**5 NODOS GRANDES, uno por animal** (ver `DESBLOQUEO-070.md`, §1):

- Cada nodo grande es un medallón grande del animal (arte §4), con su
  nombre debajo. Nada de números 1...55 sueltos en el mapa principal.
- **Tocar un nodo grande una vez EXPANDE su tramo** y revela sus 10
  sombras dentro (10 nodos pequeños de sombra en fila/serpiente dentro
  del tramo expandido). La expansión es estado de la escena (un toque
  = expandir; otro toque o tocar otro nodo = colapsar/cambiar).
  **Revelar NO es desbloquear:** las sombras reveladas enseñan su
  candado si no son jugables; solo la siguiente jugable brilla.
- **El nodo que brilla y pulsa** dentro del tramo expandido es
  `availableNode(inSegment:difficulty:)` (Normal para el mapa). Es el
  único con animación de pulso (`SKAction` de escala como el anillo
  viejo). Los demás: check si completados, candado si bloqueados,
  normales si pendientes.
- **Contador dentro de cada tramo:** `segmentShadowsText(seg)` →
  `"Sombras liberadas: X/10"`, debajo de las 10 sombras del tramo
  expandido (y en el nodo grande colapsado, pequeño, junto al nombre).
- **El nodo grande muestra su check cuando el boss está completado**
  (`segmentState(seg).bossDone`): check dorado grande sobre el medallón.
  Si el boss está retable (10/10, `bossReady`), el medallón del boss
  brilla (es el `availableNode`).
- **Tramo cerrado:** nodo grande con candado + atenuado
  (`segmentState(seg).locked`). No se puede expandir un tramo cerrado:
  al tocarlo, sonido `denied` + texto "Libera al animal anterior
  primero".
- **El botón AVENTURA** abre el mapa en el tramo del primer nodo sin
  liberar: `firstIncompleteNode()` → su tramo (`segmentOf`).
- El contador global `"Sombras liberadas: X/50"`
  (`shadowsFreedText`) sigue en la parte superior del mapa.
- La fila de fragmentos (`fragmentRow`, "Fragmento X de 5") sigue igual.
- Quita las pestañas `btnSeg0...4` y `mapSegment`: ya no hay paginación
  por tramo. (Si `mapSegment` se usa en otro sitio, sustitúyelo por el
  tramo expandido actual.)

---

## 4. El boss te mira (solo la sugerencia 3)

William eligió **SOLO la sugerencia 3** de las 3 propuestas. La 1 y la
2 **NO van** en este build (no se implementan, no se documentan como
pendientes). La pelea final contra El Quebrantador y el resumen de la
isla **NO van** en este build.

En cada nodo grande del mapa, el animal corrupto se ve **en sombra con
sus ojos violetas brillando** antes de liberarlo; cuando lo liberas,
ese mismo nodo cambia a **su versión sana**. Sin texto extra: solo la
imagen cuenta la historia. Aplica a los 5 animales.

**Qué asset/estado usa cada nodo grande** (la escena pregunta
`progress.bigNodeArt(level)` → `(image, treatment)`; no lo deduce):

| Animal (nivel) | Sin liberar: imagen + tratamiento | Liberado: imagen + tratamiento |
|---|---|---|
| 1 Juey Enredado | `bestiario-juey` + **sombra-ojos-violetas** | `juey-sano` + **sano** |
| 2 Guabá de las Raíces | `bestiario-guaba` + **sombra-ojos-violetas** | `guaba-sana` + **sano** |
| 3 El Culebrón | `bestiario-culebron` + **sombra-ojos-violetas** | `culebron-sano` + **sano** |
| 4 Múcaro | `bestiario-mucaro` + **sombra-ojos-violetas** | `mucaro-sano` + **sano** |
| 5 Sapo Concho | `bestiario-sapo` + **sombra-ojos-violetas** | `sapo-sano` + **sano** |

- **Tratamiento `sombra-ojos-violetas` (escena):** la imagen corrupta
  oscurecida (sombra: baja el brillo / velo oscuro sobre el medallón,
  el animal apenas se distingue) + **brillo violeta en los ojos**
  (dos puntos de luz violeta, `HUDPalette.cristal`, con pulso suave;
  es un efecto de escena sobre la imagen, NO un asset nuevo: no existe
  ningún asset de ojos por separado en el proyecto). La imagen corrupta
  ya trae los cristales violetas; la sombra + los ojos son el
  tratamiento.
- **Tratamiento `sano` (escena):** la imagen sana tal cual, a pleno
  brillo, sin sombra ni velo.
- El cambio es **en el mismo nodo**: al liberar, el medallón cambia de
  imagen corrupta-en-sombra a sana (con un destello breve si quieres;
  sin texto nuevo).
- Las imágenes sanas ya existen (`<animal>-sano.png`, 760 px, y
  `bestiario-<animal>-sano.png`, 512 px); las corruptas ya existen
  (`bestiario-<animal>.png`). **No hay arte nuevo que pedir para esto.**
- Esto NO toca el Bestiario: allí la doble imagen corrupta/sana con
  candado sigue como en la 0.6.0.

---

## 5. Victoria, derrota y reintento rápido

### Victoria — "¡Completado!"

- Título: **`"¡Completado!"`** (`VictoryText.title`), no "¡LIBRE!" como
  título principal... (nota: la escena 0.6.0 titula `"¡LIBRE!"`: en
  0.7.0 el título de victoria es `"¡Completado!"` con un **check grande**
  debajo — dorado, o **violeta** si la victoria fue en Caos:
  `checkMark(node:difficulty:).color`).
- **Cero estrellas:** quita el label de estrellas (`lastStars`,
  `"★"/"☆"`) de `showCombatVictory`. No se calcula nada de estrellas
  en `checkCombatEnd` (la lógica ya no tiene `starsFor`): la victoria
  registra el check con `liberateNode(nodo, difficulty:)`.
- **Liberación automática:** tras derrotar a un boss, NO hay pantalla
  de selección. El cristal violeta se rompe, aparece la versión sana,
  el fragmento se cose en el corazón del mapa (animación existente) y
  de ahí se va **directo a su entrada del Bestiario**
  (`autoLiberation(level:)` → entrada; la escena abre el Bestiario en
  esa página: `bestiaryPage = level`).
- Botones tras victoria: usa `victoryDestination(node:)`:
  - Jefe → botón **"Ver en el Bestiario ›"** (abre la entrada; NO
    "Siguiente vereda").
  - Spawn con siguiente → **"Siguiente nodo ›"** (`btnNext` al nodo
    siguiente, no al siguiente jefe).
  - Nodo 55 → Bestiario del Sapo (es jefe).
- El fragmento `"Fragmento X de 5"` y el contador de sombras siguen igual.

### Derrota — reintento rápido

- La escena guarda `RetryContext` al empezar CADA pelea (en
  `startCombat`: `retryContext = GameProgress.retryContext(
  node: nodo, difficulty: dificultadActual, isDaily: daily != nil)`).
- **"Reintentar" en derrota** (`btnRetry`) y **"Reiniciar" en pausa**
  (`btnRestart`) reusan ese contexto: misma pelea, mismo nodo, misma
  dificultad, mismo reto diario — **sin pasar por el mapa** y sin
  volver a la intro de nivel (directo a `beginCombat`, como ya hace
  `btnRetry` hoy).
- No hace falta comprobar desbloqueo al reintentar: el nodo ya estaba
  desbloqueado cuando empezó la pelea.

---

## 6. Piedra del Sol taíno (nueva gema especial, tipo 6)

- **Arte (pendiente, agente de arte):** forma de **sol geométrico
  original**: disco con rayos triangulares, dorado/naranja, **SIN cara**.
  Nombre de asset sugerido: `gema-sol` (+ `gema-sol-grande` si hace
  falta para el efecto). NO reutilizar la cemí ni ningún sol con cara.
  Hasta que llegue el arte, `ensureNode` puede usar un disco dorado
  provisional, pero **el build no se sube con el provisional sin que
  William lo vea**: el sol es parte visible de la 0.7.0.
- **Reglas (lógica, ya implementada):** tipo 6; **25 de daño perforante**
  (William lo bajó de 45: su valor es la limpieza, no el daño); limpia
  **TODO el lodo y TODA la oscuridad** al instante; **+1 escudo**
  (tope 5). Máx 1 en tablero, máx 1 por pelea en spawns y 2 en bosses,
  nunca en la primera línea, se va con la siguiente línea si no se
  rompe (no farmeable). **Nunca coincide con la cemí** en el tablero.
  Comodín como la cemí (adopta el tipo de la racha).
- **Siembra (escena, en `insertLine`, junto a la cemí):** la cemí se
  intenta en cada línea; el sol, **solo ~1 de cada 6 líneas** (15% por
  línea a partir de la 2ª: `if fightLines >= 2 && Double.random(in: 0...1)
  < 0.15 { board.spawnSun(...) }`). Si se intentara en cada línea, el
  sol dejaría de ser raro (cupo 1, sale con la línea siguiente). La
  lógica (`spawnSun`) solo aplica los topes; la rareza la pone la escena.
  Al salir con la línea sin romperse: quita su nodo como con
  `result.cemiRemoved` → ahora también `result.sunRemoved`.
- **Al cobrarlo:** destello dorado + texto flotante
  `"¡LUZ DEL SOL! 25 perforante"` (NO 45: ningún texto menciona 45
  para el sol), +1 escudo (si el escudo está en 5, no se enseña "+1
  escudo"), el lodo se suelta en todo el tablero
  (`applyMatchStep` ya lo hace; refresca `refreshMudOverlays`) y la
  oscuridad del Múcaro se quita al instante (resetea `trickTimer` /
  quita el velo: `MatchEffects.clearsDarkness`).
- **Tutorial / Bestiario, una línea** (`BestiaryEntry.sunLine`):
  **"El sol viejo de la isla limpia la oscuridad."** Una sola línea,
  en el tutorial del primer nivel donde aparezca y/o en el Bestiario.
  Nada más.
- **La cemí queda como está:** 40 perforante, rompe rocas/raíces en su
  lane, +2 Corazón. No toques sus números ni su arte.

---

## 7. Qué quitar del camino viejo de jefe (sitios exactos)

La lógica 0.7.0 ya no tiene `stars`, `starsFor`, `starTargetSeconds`,
`recordStars` ni `recordNodeStars`. La escena todavía los llama: **la
compilación fallará hasta que se quiten estos sitios** (es lo esperado;
esta sección es la lista de trabajo):

| Sitio (archivo) | Qué hacer |
|---|---|
| `GameScene.swift`, `didMove` (carga de `progress`) | Quitar `stars:` del constructor `GameProgress(...)`. **Añadir** carga de `borikenNodosCaos` y `borikenCaosLiberados` (nuevas claves, §8). |
| `GameScene.swift`, `var lastStars` | Borrar. La victoria ya no tiene estrellas. |
| `GameSceneMenus.swift`, `starsText(level:hard:)` | Borrar; el selector usa `checkMark` (§2). |
| `GameSceneMenus.swift`, `nodeStarsText(_:)` | Borrar; el mapa usa 3 checks pequeños por nodo (§3). |
| `GameSceneMenus.swift`, `showDifficulty(level:)` | Rama `level <= 5` como jefe: **borrar**. Todo nivel es nodo: `ShadowFight.forNode(level, difficulty:, groupSize: 1).asLevelSpec()` para spawns y `LevelSpec.spec / hardSpec / chaosSpec` SOLO para los nodos boss 11/22/33/44/55. La guarda Hard/Caos es `canPlayNode(level, difficulty:)`. |
| `GameSceneCombat.swift`, `startCombat(level:hard:daily:)` | Rama `level <= 5` como jefe: **borrar**. Ruta única por nodo: `guard progress.canPlayNode(level, difficulty:)`; si es nodo boss, spec de jefe en esa dificultad; si no, `ShadowFight.forNode(level, difficulty:, groupSize:)` + `CombatState(shadow:)`. |
| `GameSceneCombat.swift`, `checkCombatEnd` | Rama de jefe (`spec.number <= 5`) con `liberate` + `recordStars`: **borrar**. Rama única de nodo (`spec.number > 100` HOY; en 0.7.0 el spec de boss también es nodo: usa `levelSpec` + dificultad): `progress.liberateNode(nodo, difficulty: combatDifficulty)` + `addShadowsLiberated` solo en spawns + guardar **las 3 claves de nodos** + `victoryDestination` para los botones. Sin `lastStars`, sin estrellas. |
| `GameSceneMenus.swift`, `btnNext` (victoria de jefe) | `min(5, number + 1)` (salto de jefe en jefe): **borrar**. Usa `victoryDestination(node:)`: jefe → Bestiario; spawn → nodo siguiente. |
| `GameSceneMenus.swift`, `showCombatVictory` | Label de estrellas (`★/☆`): **borrar**; título `"¡Completado!"` + check grande (dorado/violeta). Rama `spec.number < 5` con "Siguiente vereda": **borrar** (ver §5). |
| `GameSceneMenus.swift`, `showMap` + `makeAdventureNode` | **Reescribir** según §3 (5 nodos grandes expandibles; fuera pestañas `btnSeg`, `mapSegment`, serpiente de 11). |
| `GameSceneMenus.swift`, `showTitle` | Texto `"0.6.0 · 5 niveles · Vankonig Studios"` → **`"0.7.0 · 5 niveles · Vankonig Studios"`**. |
| `GameSceneMenus.swift`, Ajustes (borrado normal) | El texto `"Borrar quita liberados, Hard, estrellas, diario..."` → sin "estrellas": "Borrar quita liberados, Hard, Caos, diario, nodos y sombras. El récord de la Mina se queda." |
| `GameSceneMenus.swift`, `btnPlay` | `first { !isNodeLiberated }` → `firstIncompleteNode()` (mismo resultado; usa la lógica). |
| `MenuStyle.swift` (comentario de cabecera) | `"Borikén 0.6.0 — MENÚ DE VERDAD"` → `"Borikén 0.7.0 — MENÚ DE VERDAD"` y referencia a `INTEGRACION-070.md`. (Los números de estilo NO cambian: 27/20/19/16/13, botón 260×52, panel máx. 336 pt para paneles *dentro* de pantallas a pantalla completa.) |

---

## 8. Persistencia (qué guardar y cargar)

- **Cargar en `didMove`** (además de lo que ya carga):
  `nodesChaosLiberated` ← `borikenNodosCaos`,
  `chaosLiberated` ← `borikenCaosLiberados`.
- **Guardar al liberar en Caos:** `borikenNodosCaos` y
  `borikenCaosLiberados` (igual que se guardan `borikenNodos(Hard)`).
- **Nunca leer ni escribir `borikenEstrellas`** (legado: solo se borra
  con los borrados; `GameKeys.normalWipeKeys` 9 claves,
  `GameKeys.allKeys` **15 claves**).
- El texto de confirmación del borrado total sale de
  `DeveloperWipe.confirmationText` (ya sin "estrellas"): no lo
  reescribas en la escena.

---

## 9. Números que NO se tocan desde la escena

Líneas Normal 4.5/4.0/3.5/3.5/3.5 s, Hard 3.5/3.0/2.5/3.0/2.5 s,
**Caos 2.5/2.0/2.0/2.0/2.0 s**; HP Normal 200/270/340/330/260, Hard
500/420/520/400/350, **Caos 1500/1800/2000/2200/2400**; ataques Normal
12.0/11.0/11.0/10.0/10.0 s, Hard −1.5 s, Caos −2.5 s (1 corazón, siempre);
trucos Normal 25/20 s (oscuridad/lodo) y viraje 20 s, Hard 18/14/15 s,
**Caos 10/10/12 s**; sombras: línea Normal 4.5→3.5 s por tramo, Hard
−0.5 s, **Caos 2.5 s**, ataque 12.0/10.5/**9.0 s**, HP Normal
60/80/100/100/100, Hard ×2, **Caos ×3**; cemí 40; **sol 25**; escudo
tope 5; verde 1 escudo y 1 carga por cada 3. Si el playtest pide
ajustar, se hace en `CombatLogic.swift` + espejo + pruebas, nunca con
constantes locales en la escena.

**Ojo (discrepancia documentada, no es un error de la escena):** la
tarea de la 0.7.0 citó ataques de Juey/Guabá de 20 s Normal / 15 s Hard
y de sombras de 16 s / 12 s. Esos números **no son los del código**:
el código 0.6.0 (ya balanceado y aprobado en playtest) tiene Juey
12.0/10.5, Guabá 11.0/9.5 y sombras 12.0/10.5. Cambiarlos a 20/15 haría
los jefes más fáciles y rompería el balance sin que William lo pidiera,
así que **no se cambiaron**. Lo que manda es el invariante
Hard < Normal < Caos en TODOS los temporizadores, auditado en
`test_logic.py` §21. Si William quiere 20/15, que lo diga y se
rebalancea entonces.

---

## 10. Verificación rápida (espejos Python, sin Xcode)

```
python3 tools/test_logic.py        # 0.7.0: §21 nueva (ver NOTAS-0.7.0.md)
python3 tools/test_orientacion.py  # 30/30
python3 tools/test_giro_050.py     # 9/9
python3 tools/auditoria_070.py     # 0.7.0 (61 casos viejos adaptados + §7 nueva)
python3 tools/balance_070.py 80 20261211   # modelo; salida en tools/balance_070_resultados.txt
```

**Antes del push (puerta §0):** maquetas de las 9 pantallas en las 4
gravedades, revisadas a ojo. Si un menú se ve viejo, no se sube.

---

## 11. Qué NO va en este build (no lo añadas)

- La pelea final contra El Quebrantador y el resumen de la isla.
- Las sugerencias 1 y 2 (solo se eligió la 3: el boss te mira).
- El "Modo Caos" libre (mover gemas en cualquier dirección).
- Resistencias por color (`IDEAS.md`: sin implementar).
- Arte nuevo para jefes 4–5 más allá del sol (`enemy4/5`, `bg_n4/5`
  ya existen reutilizando arte, ver NOTAS-0.6.0.md).
- Nada de estrellas en ningún sitio (ni en textos, ni en claves
  nuevas, ni en `UserDefaults` nuevo).
