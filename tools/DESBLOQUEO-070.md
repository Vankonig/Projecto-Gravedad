# Borikén 0.7.0 — Contrato de desbloqueo (DESBLOQUEO-070)

> **Para el agente de escenas.** Este es el contrato EXACTO de qué nodo
> está disponible, cuál brilla, qué pasa al completar un nodo y qué
> función/estado consulta el mapa. La lógica pura ya está implementada
> en `CombatLogic.swift` (+ espejo `tools/combat_logic_mirror.py`) y
> probada (`tools/test_logic.py` §21). No cambies números aquí: si algo
> se siente mal en la mano, la perilla es el HP enemigo, nunca la línea.
>
> **Versión: 0.7.0 (build 9).** Antes era 0.6.1; William pidió subirla
> a 0.7.0 porque es mucho para una 0.6.1. `project.yml`:
> `MARKETING_VERSION 0.7.0` / `CURRENT_PROJECT_VERSION 9`;
> IPA: `Boriken-0.7.0.ipa`.

---

## 0. El bug de la 0.6.0 (por qué William solo podía luchar con los 5 animales)

**Causa raíz (verificada leyendo `GameSceneMenus.swift` y
`GameSceneCombat.swift`, no adivinada).** En la 0.6.0 había DOS
progresiones paralelas que nunca se sincronizaron:

1. **Jefes 1...5** por el conjunto `liberated` (`borikenLiberados`).
2. **Nodos 1...55** por el conjunto `nodesLiberated` (`borikenNodos`).

La lógica de nodos en sí era correcta (`canPlayNode(n)`: el 1 siempre,
cada nodo abre el siguiente). El fallo estaba en el **camino de la
escena**:

- `showDifficulty(level:)` trataba `level <= 5` como **jefe**
  (`LevelSpec.spec`, `canPlayHard(level)`). Los nodos 1...5 del mapa
  son **spawns**, no jefes: al tocar el nodo 1 se abría la pelea del
  Juey, no una sombra.
- `startCombat(level <= 5)` construía pelea de **jefe** (`canPlay(level)`
  + `LevelSpec.spec`), nunca un `ShadowFight`. Los nodos 1...5 nunca
  jugaban como spawns.
- `checkCombatEnd`, rama de jefe (`spec.number <= 5`), llamaba a
  `liberate(spec.number)` + `recordStars`: **nunca escribía
  `nodesLiberated`**. El conjunto de nodos se quedaba vacío para siempre.
- Por tanto `canPlayNode(2)` (exige el 1 en `nodesLiberated`) era falso
  **para siempre**: los nodos 2...55, todos bloqueados.
- `btnNext` tras un jefe saltaba al siguiente jefe
  (`min(5, number + 1)`), saltándose los 10 spawns: así William pudo
  luchar con los 5 animales y con **cero** minions. El Desafío Diario
  también quedaba bloqueado (`canPlayNode(reto.node)` falso salvo el
  día en que tocaba el nodo 1).

**El arreglo (0.7.0, lado lógica, ya hecho).** UN SOLO CAMINO: los
nodos 1...55 SON la progresión; los jefes SON los nodos 11/22/33/44/55.
`canPlay(level)`, `liberate(level)`, `canPlayHard(level)` y
`liberateHard(level)` **delegan al nodo jefe**. La victoria de nodo
escribe `nodesLiberated` (y el espejo del jefe). Lo que falta es el
lado escena: quitar el atajo viejo de jefe en `showDifficulty`,
`startCombat`, `checkCombatEnd` y `btnNext` (sitios exactos en
`tools/INTEGRACION-070.md`, §7).

**Migración 0.6.0 → 0.7.0 (automática, en `GameProgress.init`,
idempotente).** Un jefe liberado en la 0.6.0 sin sus 10 spawns es el
bug, no el jugador: se le conceden los 10 spawns de su tramo + el nodo
jefe, en esa dificultad (Normal y/o Hard). Fragmentos, checks y récord
sobreviven; nada se pierde y nada se regala que no hubiera ganado
jugando. Las claves viejas de estrellas (`borikenEstrellas`) NO se
leen: se ignoran y se borran con el borrado.

---

## 1. El modelo: 5 nodos grandes, no 55 sueltos

El mapa ya NO es una lista larga de 55 nodos sueltos. Son **5 NODOS
GRANDES, uno por animal boss**:

| Tramo | Animal | Spawns | Boss (nodo) |
|---|---|---|---|
| 1 | Juey Enredado | 1–10 | 11 |
| 2 | Guabá de las Raíces | 12–21 | 22 |
| 3 | El Culebrón | 23–32 | 33 |
| 4 | Múcaro | 34–43 | 44 |
| 5 | Sapo Concho | 45–54 | 55 |

- **Tocar un nodo grande una vez REVELA sus 10 sombras** dentro de ese
  tramo (la escena expande el tramo). **Revelar NO es desbloquear:**
  dentro del tramo los spawns siguen en orden secuencial.
- **El boss sigue bloqueado hasta completar sus 10 sombras** del tramo.
- **Cada tramo se desbloquea en orden:** el tramo del siguiente animal
  se abre al liberar al animal anterior (su nodo boss).
- **Contador dentro de cada tramo:** `"Sombras liberadas: X/10"`
  (X = nodos de spawn completados en Normal, 0...10). El contador
  global `"Sombras liberadas: X/50"` (sombras individuales: pareja = 2,
  trío = 3, grupo de 4 = 4) sigue existiendo como texto del mapa.
- **El nodo grande muestra su check cuando el boss está completado.**
- **El nodo disponible sigue brillando y pulsando** (el siguiente nodo
  jugable sin completar del tramo abierto).

---

## 2. Reglas de desbloqueo (el contrato, sin excepciones)

### 2.1 Por nodo y dificultad — `canPlayNode(_:difficulty:)`

| Dificultad | Nodo jugable si... |
|---|---|
| **Normal** | nodo 1 siempre; o el nodo anterior liberado en Normal; o el propio nodo ya liberado en Normal (rejuego) |
| **Hard** | ese nodo ya completado en Normal (o ya liberado en Hard: rejuego) |
| **Caos** | ese nodo ya completado en Hard (o ya liberado en Caos: rejuego) |

- El **boss de cada tramo solo se abre al completar sus 10 spawns** en
  esa dificultad: es consecuencia de la cadena (el nodo anterior al
  boss es su spawn nº 10), y además está explícito en
  `canChallengeBoss(level:difficulty:)` = 10/10 spawns + nodo boss
  jugable. La escena pregunta `canChallengeBoss` para enseñar el boss
  como retable; no lo deduce.
- **Dificultades jugables de un nodo:** `playableDifficulties(node:)`
  → lista en orden `[.normal, .hard, .chaos]` filtrada por lo
  desbloqueado. Las bloqueadas se enseñan con candado, no se esconden.
- **Por jefe (compatibilidad):** `canPlay(level)` /
  `canPlayHard(level)` / `canPlayChaos(level)` delegan al nodo jefe
  (11/22/33/44/55). No hay camino directo por jefe: el mapa pregunta
  por nodo + dificultad.

### 2.2 Por tramo — `isSegmentOpen`, `segmentState`

- `isSegmentOpen(segment, difficulty:)`: tramo 0 siempre abierto;
  cada tramo siguiente se abre al liberar al animal anterior (su nodo
  boss) **en esa dificultad**. El mapa usa **Normal** para el candado
  del nodo grande; Hard/Caos se miran por nodo.
- `segmentState(segment)` → `SegmentState` (dificultad Normal):
  `locked`, `shadowsDone` (0...10), `bossReady` (10/10),
  `bossDone` (check en el nodo grande), `availableNode` (el nodo que
  brilla y pulsa; `nil` si el tramo está completo).
- `availableNode(inSegment:difficulty:)` → primer nodo jugable aún
  sin completar del tramo (spawn en orden, o el boss si sus 10 sombras
  ya están). `nil` si el tramo está cerrado o completo en esa dificultad.
- `segmentShadowsText(segment)` → `"Sombras liberadas: X/10"` (Normal).
- `segmentSpawnCount(segment, difficulty:)` → 0...10.
- `AdventureLoop.spawnNodes(inSegment:)` → los 10 spawns en orden;
  `bossNode(inSegment:)` → 11/22/33/44/55;
  `firstNode(inSegment:)` → 1/12/23/34/45.

### 2.3 Al completar un nodo — `liberateNode(_:difficulty:)`

- Devuelve `true` solo si el nodo era nuevo **en esa dificultad**.
- Si es nodo jefe, libera también al jefe en el espejo de esa
  dificultad (fragmento + Bestiario en Normal; Hard/Caos en sus espejos).
- La escena **guarda** después de cada victoria (claves en §5).
- **Destino tras ganar** — `victoryDestination(node:)`:
  - Jefe → `.bestiary(level:)`: **directo a su entrada del Bestiario**
    (liberación automática, §3).
  - Spawn con siguiente jugable → `.nextNode(node: nodo + 1)`.
  - Nodo 55 (boss final) → `.bestiary(level: 5)` (es jefe, no `.map`).
  - Nodo inválido → `.map`.
- **Reintento rápido:** la escena guarda `RetryContext` al empezar CADA
  pelea (`GameProgress.retryContext(node:difficulty:isDaily:)`):
  mismo nodo, misma dificultad, mismo reto diario si lo había.
  "Reintentar" en derrota y "Reiniciar" en pausa reusan ese contexto
  **sin pasar por el mapa**. No hay selección ni re-confirmación de nodo.

### 2.4 Checks, no estrellas

- Cada nodo tiene **un check por dificultad completada**
  (Normal/Hard/Caos). Completar el nodo = check. Sin tiempos, sin
  corazones, sin 1-3.
- `checksFor(node)` → `(normal: Bool, hard: Bool, chaos: Bool)`.
- `checkMark(node:difficulty:)` → `(done: Bool, color: String)`:
  **dorado** en Normal/Hard, **violeta** en Caos.
- En el mapa, **3 checks pequeños por nodo** (uno por dificultad) —
  opción elegida por legibilidad.
- Victoria: título **`"¡Completado!"`** (`VictoryText.title`) con un
  check grande (dorado, o violeta si la victoria fue en Caos). **Cero
  estrellas en lógica y en textos visibles.**
- Claves viejas de estrellas: `borikenEstrellas` **no se lee**. Solo se
  borra (ver §5). Si existe, se ignora: no borra progreso.

---

## 3. Liberación automática (sin pantalla de selección)

Al derrotar a un boss **NO hay pantalla de selección de a quién
liberar**. El flujo es:

1. Victoria → el cristal violeta se rompe (animación), aparece la
   versión sana, el fragmento se cose en el corazón del mapa.
2. De ahí se va **directo a su entrada del Bestiario**.

Lógica: `autoLiberation(level:)` → `BestiaryEntry?` (`nil` si el nivel
no es un jefe liberado). **No existe ningún estado de "seleccionar
animal a liberar"** (ni en lógica ni en escena: no lo crees).

---

## 4. Qué consulta el mapa (tabla de enganche)

| Pregunta del mapa | Función / estado (Swift) | Espejo Python |
|---|---|---|
| ¿Tramo abierto? | `progress.isSegmentOpen(seg, difficulty: .normal)` | `is_segment_open(seg)` |
| Estado del nodo grande | `progress.segmentState(seg)` → `SegmentState` | `segment_state(seg)` |
| Contador X/10 del tramo | `progress.segmentShadowsText(seg)` | `segment_shadows_text(seg)` |
| ¿Boss retable? | `progress.canChallengeBoss(level, difficulty:)` | `can_challenge_boss(level, difficulty)` |
| ¿Qué nodo brilla/pulsa? | `progress.availableNode(inSegment:difficulty:)` | `available_node(in_segment, difficulty)` |
| ¿Nodo jugable? | `progress.canPlayNode(n, difficulty:)` | `can_play_node(n, difficulty)` |
| Dificultades de un nodo | `progress.playableDifficulties(node:)` | `playable_difficulties(node)` |
| Checks de un nodo | `progress.checksFor(n)` / `checkMark(node:difficulty:)` | `checks_for(n)` / `check_mark(n, difficulty)` |
| Arte del nodo grande | `progress.bigNodeArt(level)` → `(image, treatment)` | `big_node_art(level)` |
| ¿Boss liberado? | `progress.isLiberated(level)` | `is_liberated(level)` |
| Primer nodo sin liberar | `progress.firstIncompleteNode()` | `first_incomplete_node()` |
| Destino tras victoria | `progress.victoryDestination(node)` | `victory_destination(node)` |
| Reintento | `GameProgress.retryContext(node:difficulty:isDaily:)` | `retry_context(node, difficulty, is_daily)` |
| Liberación automática | `progress.autoLiberation(level:)` | `auto_liberation(level)` |
| Contador global X/50 | `progress.shadowsFreedText` | `shadows_freed_text` |

**Estados del nodo grande (el boss te mira, sugerencia 3):**

| Estado | Imagen | Tratamiento de escena |
|---|---|---|
| Sin liberar | `bestiario-<animal>` (corrupta) | En sombra + ojos violetas brillando |
| Liberado | `<animal>-sano` (sana) | Tal cual, sin sombra |

Nombres exactos por animal en `tools/INTEGRACION-070.md`, §4.
Sin texto extra: solo la imagen cuenta la historia.

---

## 5. Persistencia (claves de UserDefaults)

| Clave | Contenido |
|---|---|
| `borikenNodos` | Nodos liberados en Normal (1...55) |
| `borikenNodosHard` | Nodos liberados en Hard |
| `borikenNodosCaos` | **NUEVA 0.7.0:** nodos liberados en Caos |
| `borikenLiberados` | Jefes liberados en Normal (espejo del nodo jefe) |
| `borikenHardLiberados` | Jefes liberados en Hard |
| `borikenCaosLiberados` | **NUEVA 0.7.0:** jefes liberados en Caos |
| `borikenSombras` | Sombras individuales liberadas (0...50) |
| `borikenDaily` | Días con el Desafío Diario completado |
| `borikenEstrellas` | **LEGADO: solo se borra, nunca se lee ni se escribe** |

- Borrado normal (Ajustes): 9 claves (progreso + legada, sin récord
  de Mina ni ajustes). Borrado total (Desarrollador): **15 claves**
  (`GameKeys.allKeys`).
- La escena debe **cargar** `borikenNodosCaos` y
  `borikenCaosLiberados` en `didMove` y **guardarlas** al liberar en
  Caos, igual que hace con las de Normal/Hard. Si no las guarda, el
  check de Caos se pierde al cerrar el juego (la lógica no puede
  guardar por ella).

---

## 6. Casos de prueba del contrato (lo que la lógica ya verifica)

`tools/test_logic.py` §21 (`test_070`): de cero solo el nodo 1;
10 spawns en orden abren el boss; con 9/10 el boss sigue bloqueado;
con 10/10 se puede retar; liberar al Juey abre el tramo 2; los 5
tramos en orden liberan los 55 nodos; migración 0.6.0; Hard/Caos solo
tras su dificultad anterior; estados del nodo grande; contador X/10.
