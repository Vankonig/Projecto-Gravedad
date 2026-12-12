# DESBLOQUEO 0.7.1 — causa raíz del bloqueo total de la 0.7.0 (build 9)

Reporte de William en su iPhone: "ahora no me deja iniciar ningún
combate porque todo sale bloqueado", con "Fragmentos 0 de 5".

## Causa raíz (demostrada en código, NO es la migración)

`ProyectoGravedad/CombatLogic.swift`, `AdventureLoop.firstNode(inSegment:)`:

```swift
// 0.7.0 (build 9) — MAL:
static func firstNode(inSegment segment: Int) -> Int {
    max(1, min(4, segment)) * 11 + 1
}
// 0.7.1 (build 10) — BIEN:
static func firstNode(inSegment segment: Int) -> Int {
    max(0, min(4, segment)) * 11 + 1
}
```

Los tramos son 0...4. Con el clamp a 1, el tramo 0 (Juey) empezaba en
`1 * 11 + 1 = 12`, no en 1. Consecuencias exactas con 0 progreso:

| Pieza | Con la fórmula 0.7.0 | Correcto 0.7.1 |
|---|---|---|
| Spawns del tramo Juey | 12...21 | 1...10 |
| Nodos visibles jugables | 0 (12 exige el 11; el 11 exige el 10; ninguno consta) | 1 (nodo 1, abierto por regla) |
| `segmentState(0).availableNode` | `nil` (nada brilla) | `1` |
| `segmentState(0).shadowsDone` | cuenta nodos 12...21 (0/10, pero del tramo equivocado) | cuenta 1...10 (0/10) |
| Nodo 1 | jugable en lógica (`canPlayNode(1) == true`) pero **invisible**: no pertenece a ningún tramo dibujado | visible y brillante en el tramo Juey |
| Tramos 1...4 | correctos por coincidencia (12/23/34/45), pero con candado sin liberar al Juey | iguales, con candado hasta liberar al Juey |

Resultado en pantalla: Juey expandido enseñando 10 candados (nodos
12...21), los otros 4 animales con candado, el jefe esperando 10/10
que nunca se pueden conseguir. Bloqueo total, tal cual lo reportó
William. La migración 0.6.0 -> 0.7.0 no tuvo la culpa: con 0 jefes
viejos no concede nada (correcto) y el nodo 1 ya estaba abierto en
`canPlayNode`; simplemente el mapa nunca lo dibujaba.

## Por qué las pruebas de la 0.7.0 no lo cazaron

El espejo Python (`tools/combat_logic_mirror.py`, `first_node`) siempre
tuvo `max(0, min(4, in_segment)) * 11 + 1`. Swift y espejo divergieron
en un solo carácter y las 426 pruebas probaban el espejo.
`tools/test_desbloqueo_071.py` añade una guardia que lee la fórmula
DEL PROPIO Swift y exige el clamp a 0, para que no vuelva a pasar en
silencio.

## Arreglo (solo lógica pura; la escena no necesita parche)

La escena ya consultaba bien: `showMap` dibuja
`AdventureLoop.spawnNodes(inSegment: seg)` y pregunta
`progress.canPlayNode(n)` / `progress.segmentState(seg)`
(GameSceneMenus.swift). **No hace falta ningún parche de escena para
el desbloqueo.** Cambios de este hotfix:

1. `CombatLogic.swift` — `firstNode(inSegment:)`: clamp `max(1, ...)`
   -> `max(0, ...)`. Es EL arreglo.
2. `CombatLogic.swift` — `GameProgress.init`: reparación en ambos
   sentidos. Si el nodo jefe (11/22/33/44/55) consta liberado pero su
   espejo de jefe no, el espejo se rellena antes de conceder el tramo
   (el contador "Fragmentos X de 5" lee `liberated.count`). Corre en
   cada arranque, es idempotente y solo AÑADE lo ya ganado: fragmentos,
   checks, sombras, diario y récord intactos.
3. `CombatLogic.swift` — `playableNodes(difficulty:)` y
   `nextPlayableNode()` nuevos: la garantía anti-bloqueo explícita
   (en Normal siempre hay al menos 1 nodo jugable; el primer
   incompleto siempre se puede jugar).
4. `tools/combat_logic_mirror.py` — espejo actualizado con 2 y 3
   (el clamp ya estaba bien; se anotó la divergencia).
5. `tools/test_desbloqueo_071.py` — 55 casos nuevos (ver abajo).
6. `project.yml` — 0.7.1 build 10. Bundle intacto:
   `com.vankonig.proyectogravedad`.

Regla dura resultante: el nodo 1 (primera sombra del Juey, Normal)
está desbloqueado y visible con progreso nuevo, migrado con 0
progreso, migrado con jefes viejos y tras cualquier borrado.
Progresión: sombra -> siguiente sombra; 10/10 -> boss; boss liberado
-> siguiente tramo. Hard por nodo tras su Normal; Caos tras su Hard
(como en la 0.7.0, sin cambios).

## Pruebas (conteos exactos)

- `tools/test_desbloqueo_071.py`: **55/55** (nuevo; incluye guardia
  Swift<->espejo, reproducción del bug con la fórmula vieja, los 3
  estados + borrados, progresión completa 1->55 en Normal/Hard/Caos,
  migración idempotente en 5 estados con 2 relanzamientos, 56
  prefijos y 400 estados con huecos al azar sin cero nodos
  disponibles).
- `tools/test_logic.py`: **426/426** (igual que antes).
- `tools/test_orientacion.py`: **30/30** (igual que antes).
- `tools/test_giro_050.py`: **9/9** (igual que antes).

## Sin probar en el iPhone de William

- Que el mapa de la build 10 enseñe las sombras 1...10 del Juey con
  el nodo 1 brillante y tocable hasta entrar en combate (la lógica y
  el espejo lo garantizan; falta verlo en el aparato).
- Que su progreso guardado de la 0.7.0 (0 fragmentos) abra la 0.7.1
  sin perder nada y con el nodo 1 disponible.
- Compilación Swift real: en esta máquina no hay toolchain de iOS; el
  cambio es de un carácter más código aditivo revisado a mano.
