# Borikén: El Corazón Roto — 0.7.1 (build 10), hotfix de desbloqueo

Hotfix enfocado, sin contenido nuevo. Todo lo demás queda como en la
0.7.0: Caos por nodo, checks dorados/violetas, Piedra del Sol
(25 perforante + 1 escudo), mapa agrupado en 5 nodos grandes, el boss
te mira, liberación automática, Hard más rápido que Normal en todos
los temporizadores, 10 corazones, escudo con tope 5, daño automático,
gemas solo perpendiculares a la gravedad, los animales se liberan y
Kukú dice "co-quí".

## El bloqueo total de la 0.7.0 y su arreglo

William, en la 0.7.0 (build 9): "no me deja iniciar ningún combate
porque todo sale bloqueado", con "Fragmentos 0 de 5".

Causa raíz, en `CombatLogic.swift`: `AdventureLoop.firstNode(inSegment:)`
clampaba el tramo (0...4) con `max(1, min(4, segment))`, así que el
tramo del Juey empezaba en el nodo 12 y el mapa enseñaba las sombras
12...21, todas con candado. El nodo 1 estaba abierto en la lógica
pero no aparecía en ningún tramo dibujado. El espejo Python de las
pruebas siempre tuvo el clamp correcto (`max(0, ...)`), por eso las
426 pruebas pasaban y el iPhone no. Detalle completo y evidencia en
`tools/DESBLOQUEO-071.md`.

Arreglo:

1. Clamp a 0: primer nodo por tramo = 1/12/23/34/45; spawns
   1-10, 12-21, 23-32, 34-43, 45-54. El nodo 1 se ve, brilla y se
   juega desde el primer arranque.
2. Migración/reparación idempotente en ambos sentidos al cargar:
   jefe viejo liberado -> su tramo completo; nodo jefe liberado sin
   espejo de jefe -> espejo rellenado. Solo añade lo ya ganado;
   fragmentos, checks, sombras, diario y récord de Mina Libre
   sobreviven intactos. Un estado guardado por la 0.7.0 se repara
   solo al abrir la 0.7.1.
3. Garantía anti-bloqueo explícita en lógica
   (`playableNodes` / `nextPlayableNode`): en Normal nunca hay cero
   nodos disponibles, en ningún estado alcanzable.

Sin parche de escena para el desbloqueo: el mapa ya dibujaba
`spawnNodes(inSegment:)` y preguntaba `canPlayNode`; solo recibía los
nodos equivocados del tramo 0.

## Versión y pruebas

- `project.yml`: MARKETING_VERSION "0.7.1", CURRENT_PROJECT_VERSION
  "10". Bundle intacto: `com.vankonig.proyectogravedad`. Icono intacto.
- `tools/test_desbloqueo_071.py`: 55/55 (nuevo).
- `tools/test_logic.py`: 426/426. `tools/test_orientacion.py`: 30/30.
  `tools/test_giro_050.py`: 9/9.

## Pendiente de confirmar en el iPhone

Mapa del Juey con sombras 1...10 y nodo 1 tocable hasta combate, y
apertura de la 0.7.1 sobre el progreso guardado de la 0.7.0 sin
pérdidas. Sin toolchain iOS en esta máquina: compilación real por
verificar en el build.
