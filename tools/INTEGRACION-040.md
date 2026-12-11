# Integración 0.4.0 — lógica pura → escena

La lógica (`BoardLogic.swift`, `CombatLogic.swift`) ya está en 0.4.0 y la
escena **no compila** hasta hacer este mapa: los botones de poder y el
bonus de 4+ se fueron a propósito, sin compatibilidad de mentira. Todo lo
de abajo está probado en `tools/test_logic.py` (209 casos) y el balance en
`tools/balance_040.py`. Progreso (`borikenLiberados`), récord de la Mina y
claves de UserDefaults: intactos, la lógica no los toca.

## La idea en una frase

Todo pega solo: cada escalón se calcula **en papel** (`MatchStep`), se
cobra en paquetes de daño por color (`MatchEffects` → `AppliedEffects`),
se anima, y solo entonces se limpia el tablero. El Corazón y el
multiplicador son dos llamadas al cerrar/empezar la cascada. No queda
ningún botón que presionar para pegar.

## Firmas nuevas exactas

```swift
// BoardLogic.swift
struct MatchRun { let type: Int; let cells: [Pos]; let isHorizontal: Bool }
enum MatchSpecialKind: String { case laneClear, heartBlast }
struct MatchSpecial { let kind: MatchSpecialKind; let type: Int
                      let anchor: Pos; let affected: Set<Pos>
                      let longestRun: Int; let isIntersection: Bool }
enum ClearedSource { case matched, swept, blasted }
struct ClearedGem { let pos: Pos; let gem: Gem; let source: ClearedSource }
struct MatchStep { let runs: [MatchRun]; let matched: Set<Pos>
                   let specials: [MatchSpecial]; let cleared: [ClearedGem]
                   let rocksBroken: [(pos: Pos, gem: Gem)]
                   var isEmpty: Bool; var clearedPositions: Set<Pos>
                   var laneClears: Int; var heartBlasts: Int }
struct SwapHint { let a: Pos; let b: Pos; let matchedCount: Int
                  let clearedCount: Int; let specialCount: Int }

Board.copy() -> Board
Board.findRuns() -> [MatchRun]
Board.findMatchStep(gravity: Gravity) -> MatchStep   // no muta
Board.applyMatchStep(_ step: MatchStep)              // limpia, NO asienta
Board.findHint(gravity: Gravity) -> SwapHint?        // no muta

// CombatLogic.swift
enum DamageKind { case normal, piercing, gravity, heart }   // +piercing
struct DamagePacket { enum Source { case gems, laneClear, heartBlast }
                      let gemType: Int?; let kind: DamageKind
                      let source: Source; let raw: Int }
struct MatchEffects { var packets: [DamagePacket]; var shield, heal: Int
                      var heartCharge, gravityCharge, gems: Int
                      var rawDamage: Int }
MatchEffects.compute(step: MatchStep, chain: Int, gravityHit: Bool,
                     gravityMultiplierTenths: Int = 10) -> MatchEffects
MatchEffects.compute(clearedTypes: [Int], laneClears: Int, heartBlasts: Int,
                     chain: Int, gravityHit: Bool,
                     gravityMultiplierTenths: Int = 10) -> MatchEffects

struct AppliedDamage { let packet: DamagePacket
                       let afterCrystal: Int; let dealt: Int }
struct AppliedEffects { var damage: [AppliedDamage]; var shieldGained: Int
                        var healed, heartChargeGained, gravityChargeGained: Int
                        var damageDealt: Int }        // sigue existiendo
struct GravityCascade { let multiplierTenths: Int; let reservedCharge: Int }
struct AutoHeartEvent { let rawDamage, damageDealt, chargeRemaining: Int }

CombatState.pendingMultiplierTenths: Int   // 10 / 15 / 20 / 25
CombatState.crystalStage: CrystalStage     // intact/cracked/fractured/shattering/liberated
CombatState.takeAutoHeart() -> AutoHeartEvent?              // mutating
CombatState.beginGravityCascade() -> GravityCascade        // mutating
CombatState.endGravityCascade(_ cascade: GravityCascade, matched: Bool)

CombatBalance.lineInterval(base: Double, vertical: Bool) -> Double
MinaBalance.lineInterval(elapsed: Double, vertical: Bool) -> Double
crystalStageFor(enemyHP: Int, maxHP: Int) -> CrystalStage
gravityMultiplierTenths(charge: Int) -> Int
```

Constantes nuevas/cambiadas en `CombatBalance`: `damagePerGem [7,3,3,5,4]`,
`laneClearDamage 12`, `heartBlastDamage 36`, `heartCost 6`,
`heartDamage 38`, `gravityChargeMax 9`, `gravityMultiplierSteps`,
`expelledDamage 4`, `lineGraceSeconds 3.5`, `lateralLineFactor 1.5`,
`bossNormalPercent 50`, `bossGravityPercent 150`. Niveles: HP
200/325/480, líneas 7.5/7.0/6.5; ataques, rocas, raíces y viraje intactos.
Los `tutorial` de `LevelSpec` ya dicen la regla nueva.

## Mapa viejo → nuevo, por sitio

| Dónde (0.3.0) | Qué hay | Qué va |
|---|---|---|
| `GameScene:184-189` `lineInterval` | `levelSpec?.lineInterval ?? max(3.5, 9.0 - elapsed/50)`, `* 1.5` a mano | combate: `CombatBalance.lineInterval(base: spec.lineInterval, vertical: gravity.isVertical)`; Mina: `MinaBalance.lineInterval(elapsed: elapsed, vertical: gravity.isVertical)` |
| `GameScene:1417` gracia | `lineInterval - 4.0` | `lineInterval - CombatBalance.lineGraceSeconds` (3.5) |
| `GameScene:1260-1365` `resolveMatches` | `findMatches()` + `rocksAdjacent` + conteos + `clear`/`breakRocks` | en combate, `findMatchStep(gravity:)` y `applyMatchStep` (ver orden abajo). **La Mina se queda con `findMatches()`** y su puntuación de siempre: los especiales son de combate, para no moverle el feel ni el récord más de lo que ya lo mueve la línea |
| `GameScene:1301-1303` | `MatchEffects.compute(countsByType:chain:gravityHit:gravityCharged:)` | `MatchEffects.compute(step: step, chain: chain, gravityHit: cause == .gravityTurn, gravityMultiplierTenths: tenths)` |
| `GameScene:1304-1316` | avisos «¡CORAZÓN LISTO!» / «¡GRAVEDAD LISTA!» | fuera. En su sitio, si se quiere: destello cuando `pendingMultiplierTenths` sube de paso, y la barra dorada llenándose. El Corazón no se anuncia listo: se dispara |
| `GameScene:1258` firma | `charged: Bool = false` | `multiplierTenths: Int = 10` |
| `GameScene:1439,1456-1462` giro | `let charged = combat?.gravityCharged`; al final `gravityCharged = false` si cobró | `let cascade = combat?.beginGravityCascade()` **antes del settle**; resolver con `cascade?.multiplierTenths ?? 10`; al cerrar, `if let cascade { combat?.endGravityCascade(cascade, matched: matched) }` y **después** los Corazones |
| `GameSceneCombat:379-390` HUD | barras de botón, `gravityPowerCost`, `gravityCharged`, `gravityPowerReady` | indicadores, no botones. Dorada: `min(1, heartCharge/6)` — ojo, `heartCharge` **puede pasar de 6** durante una cascada, no dibujar 14/6. Violeta: `gravityCharge/9` con marcas en 3/6/9 y el multiplicador al lado (`pendingMultiplierTenths`: 10→«—», 15→«x1.5», 20→«x2», 25→«x2.5») |
| `GameSceneCombat:682-733` | `useHeartPower()` / `useGravityPower()` | `useGravityPower` se borra entero. `useHeartPower` se convierte en la animación de un `AutoHeartEvent` (casi todo el cuerpo sirve: golpe, rocas, raíces, settle), llamada por el bucle de cierre, no por un toque |
| `GameScene:1843-1846` | `btnHeartPower` / `btnGravityPower` | fuera del manejo de toques (o que el toque solo enseñe qué hace, sin disparar nada) |
| `GameSceneMenus:292` | «4+ iguales: la extra vale doble» | p. ej. «Todo match pega · 4 en línea sueltan un rayo · 5, un corazón» |
| `showCombatEffects` | un número de daño | `done.damage` trae un paquete por color y por plano; `done.damageDealt` sigue siendo el total si se quiere un solo número grande además |

Borrados sin sustituto directo: `damagePerRedGem`, `gravityPowerCost`,
`gravityPowerShield` (el +10 de escudo del botón violeta **se fue**: la
amatista ahora pega 4/gema y multiplica; el modelo ya lo tiene en
cuenta), `gravityChargedMultiplier`, `bossGravityMultiplier`,
`MatchEffects.units`, `MatchEffects.damage/damageKind`,
`AppliedEffects.damageKind`, `CombatState.gravityCharged`,
`gravityPowerReady`, `useHeart()`, `useGravityPower()`.
`heartReady` sigue, pero significa «hay un Corazón por disparar», no
«botón encendido».

## Orden de resolución recomendado (el contrato)

Separar dos funciones y que nadie llame a los Corazones desde dentro de
un escalón:

```
resolveCascade(chain, cause, multiplierTenths) -> Bool   // solo escalones
  step = board.findMatchStep(gravity:)        // combate
  si step.isEmpty: devolver si cobró algo
  fx = MatchEffects.compute(step, chain, gravityHit: cause == .gravityTurn,
                            gravityMultiplierTenths: multiplierTenths)
  done = combat.apply(fx)                     // cobrar ANTES de animar
  animar el escalón (abajo)
  board.applyMatchStep(step); settle; animar caída
  repetir con chain + 1

cerrarCascada(...)                            // lo que llama todo el mundo
  matched = resolveCascade(...)
  si era giro: endGravityCascade(cascade, matched)   // antes del Corazón
  mientras let event = combat?.takeAutoHeart():
      animar el Corazón (event.damageDealt)
      board.breakAllRocks(); board.releaseAllRoots(); settle; animar
      resolveCascade(chain: 1, cause: .power)  // SIN multiplicador
  finishAction() / checkCombatEnd()
```

Por qué así: el Corazón sale con el tablero asentado y sin matches, como
premio legible, nunca partiendo una cadena; la cascada que deja su
limpieza es `.power` (nadie viró nada) y puede recargar otro Corazón. El
bucle termina siempre —cada disparo gasta 6 cargas y con los relojes
parados las cargas nuevas solo salen de las gemas que quedan— y
`takeAutoHeart` devuelve `nil` si el animal ya está libre, así que no hay
golpes encima de un liberado. `busy` tiene que seguir en `true` durante
todo el bucle, y la victoria se comprueba al final, como ahora: si la
cascada te deja a cero y libera, liberaste.

Casos que la escena tiene que respetar:

- **Giro en vacío con multiplicador**: `endGravityCascade(matched: false)`
  lo devuelve entero. Girar sin cobrar nunca lo gasta.
- **Amatista durante el Golpe**: carga el siguiente. Ya lo garantiza la
  reserva de `beginGravityCascade`; la escena no tiene que hacer nada,
  pero la HUD sí debe releerse al cerrar (puede amanecer un x1.5 nuevo).
- **Línea y swap**: `multiplierTenths: 10` (el defecto). Aunque se pase
  otro por error, `compute` lo ignora si `gravityHit` es `false`.
- **Viraje del culebrón y su vuelta**: son giros como los demás
  (`applyGravity`), así que también apartan y pueden gastar el
  multiplicador. Es a propósito: el jefe te puede disparar tu propio x2.
- **Derrota a mitad**: si una línea expulsa y te deja a cero, la cascada
  y los Corazones se resuelven igual antes de mirar el fin (la victoria
  manda, regla de siempre).

## Eventos a animar, con qué datos

1. **Proyectiles por color.** `done.damage` donde `packet.source == .gems`:
   `packet.gemType` da el color, `dealt` el número, `packet.kind` el
   sabor (`.piercing` guanín que atraviesa el cristal, `.gravity` Golpe,
   `.normal`). Origen: las celdas de `step.cleared` con ese tipo (centro,
   o una chispa por gema que converge). Contra el culebrón,
   `packet.raw` vs `afterCrystal` dice cuánto se comió el cristal: un
   destello de cristal en los `.normal` recortados enseña la regla sin
   texto. No animar paquetes con `dealt == 0` (el animal cayó en un
   paquete anterior del mismo escalón).
2. **Rayo de 4/cruce.** Por cada `special` con `.laneClear`:
   `special.affected` es la lane entera (dibujar el rayo de borde a
   borde, en dirección de la gravedad), `anchor` donde nace, `type` su
   color, `isIntersection` si vino de una T/L. Las gemas con
   `source == .swept` se pueden cobrar con un pelín de retraso desde el
   ancla. El paquete plano `.laneClear` suma todos los rayos del escalón
   (12 cada uno por cadena y multiplicador; divide exacto entre
   `step.laneClears` si se quiere un número por rayo).
3. **Corazón de 5+.** `.heartBlast`: onda sobre `affected` (3x3 recortado
   al tablero), corazón en `anchor`, gemas `.blasted`, plano de 36.
4. **Corazón automático.** `AutoHeartEvent.damageDealt` (38, o lo que
   quedara), más `breakAllRocks()` y `releaseAllRoots()` de la escena
   para el efecto. Puede salir más de uno seguido: animarlos en serie,
   no en montón.
5. **Multiplicador.** Al girar con `cascade.multiplierTenths > 10`, el
   texto del Golpe puede llevarlo («¡GOLPE DE GRAVEDAD x2!»). Si el giro
   no cobró, no se anuncia nada: no se gastó.
6. **Cristal por etapas.** Guardar la etapa anterior y comparar con
   `combat.crystalStage` tras cada cobro: `cracked` al 75%, `fractured`
   al 50%, `shattering` al 25%. Sirve para arte, sonido y un texto corto.
   En niveles sin cristal la función responde igual por HP; usarla solo
   si `spec.bossShield`.
7. **Hint.** `board.findHint(gravity:)` al quedar el tablero quieto (o
   tras unos segundos sin tocar): resaltar `a` y `b`. Es determinista y
   prefiere especiales; `nil` si no hay swap que cobre —ahí el hint
   honesto es «vira el teléfono»—. Invalidarlo con cualquier cambio de
   tablero o de gravedad; no llamarlo con `busy` (con matches sin
   resolver devuelve `nil` a propósito). Cuesta como mucho 40
   simulaciones de tablero 6x8: una vez por quietud, no por frame.

## Riesgos y cosas que el modelo dice sin maquillar

- **El 5+ es raro de verdad**: 0.01-0.09 por partida en el modelo, y el
  rayo 1-2. El bot no prepara formas a propósito y una persona que
  acomoda la pila verá más, pero nadie debe prometer un corazón por
  pelea. Si William no los ve, el arreglo es de frecuencia (p. ej. que el
  cruce 4+3 sea corazón), no de daño: dilo antes de tocar números.
- **El lento pierde**: guabá 27/80 y culebrón 37/80 en el modelo, sobre
  todo por expulsadas con las líneas rápidas. El medio gana 80/80 en los
  tres. Si en la mano se siente castigo, la primera perilla es la línea
  (7.0/6.5 → 7.5/7.0), no el HP.
- **Dormido, el juey se puede caer solo** 4/80 veces por cascadas de
  línea. Es el precio de «todo pega + líneas rápidas»; bajarlo pedía
  castigar la expulsada. En guabá 0/80 y culebrón 1/80.
- **El bot es optimista**: enumera todos los swaps y giros ±90° y luego
  «no los ve» con una probabilidad. Las medianas (medio 57.6/85.6/115.2 s)
  son un suelo; en la mano, algo más.
- **Sin compilar**: no hay Swift en esta máquina. La lógica está probada
  por espejos fieles y el Swift revisado a mano, pero la primera
  compilación es la de CI. Sitios a mirar si chilla: la tupla
  `(Int, Int, Int)` comparada con `>` en `findHint`, `parent[root(j)]`
  con la clausura `root` mutando `parent` en `findMatchStep`, y el tipo
  anidado `DamagePacket.Source`.
