#!/usr/bin/env python3
"""Hotfix 0.7.1: desbloqueo del primer nodo y migración segura.

Causa raíz de la 0.7.0 (build 9): en Swift,
`AdventureLoop.firstNode(inSegment:)` clampaba el tramo con
`max(1, min(4, segment))`, así que el tramo 0 empezaba en el nodo 12.
El mapa del Juey enseñaba las sombras 12...21 (todas con candado sin
el nodo 11) y el nodo 1 no aparecía en ningún tramo: bloqueo total
con "Fragmentos 0 de 5". El espejo Python siempre tuvo `max(0, ...)`,
por eso las pruebas pasaban y el iPhone no.

Este archivo prueba el espejo fiel de la lógica Swift Y vigila el
propio Swift (la fórmula del clamp) para que espejo y Swift no vuelvan
a divergir en silencio.

Uso: python3 tools/test_desbloqueo_071.py
"""
from __future__ import annotations

import pathlib
import random
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import combat_logic_mirror as C  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
COMBAT_SWIFT = (ROOT / "ProyectoGravedad" / "CombatLogic.swift").read_text()
PROJECT_YML = (ROOT / "project.yml").read_text()

_passed = 0
_failed: list[str] = []


def check(name: str, ok: bool) -> None:
    global _passed
    if ok:
        _passed += 1
        print(f"  PASA  {name}")
    else:
        _failed.append(name)
        print(f"  FALLA {name}")


def snapshot(p: C.GameProgress) -> tuple:
    return (frozenset(p.liberated), frozenset(p.hard_liberated),
            frozenset(p.chaos_liberated), frozenset(p.daily_done),
            frozenset(p.nodes_liberated), frozenset(p.nodes_hard_liberated),
            frozenset(p.nodes_chaos_liberated), p.shadows_liberated)


def relaunch(p: C.GameProgress) -> C.GameProgress:
    """Simula cerrar y reabrir la app: guardar los conjuntos y volver a
    construir GameProgress (la migración/reparación corre en el init)."""
    return C.GameProgress(
        liberated=set(p.liberated), hard_liberated=set(p.hard_liberated),
        chaos_liberated=set(p.chaos_liberated), daily_done=set(p.daily_done),
        nodes_liberated=set(p.nodes_liberated),
        nodes_hard_liberated=set(p.nodes_hard_liberated),
        nodes_chaos_liberated=set(p.nodes_chaos_liberated),
        shadows_liberated=p.shadows_liberated)


def assert_first_node_playable(name: str, p: C.GameProgress) -> None:
    st = p.segment_state(0)
    check(f"{name}: nodo 1 jugable en Normal", p.can_play_node(1, "normal"))
    check(f"{name}: tramo Juey abierto, disponible = nodo 1 o rejuego",
          (not st.locked) and (st.available_node is None
                               or p.can_play_node(st.available_node)))
    check(f"{name}: hay nodos jugables en Normal (nunca cero)",
          len(p.playable_nodes("normal")) >= 1
          and p.can_play_node(p.next_playable_node(), "normal"))


def main() -> int:
    print("Borikén 0.7.1 — desbloqueo y migración (hotfix)")

    # --- Guardia Swift <-> espejo: la divergencia que causó el bloqueo ---
    m = re.search(r"static func firstNode\(inSegment segment: Int\) -> Int \{\s*"
                  r"(?:(?!\n    \}).)*?max\((\d+), min\(4, segment\)\) \* 11 \+ 1",
                  COMBAT_SWIFT, re.S)
    check("Swift firstNode clamp a 0 (no a 1: ese era el bloqueo)",
          m is not None and m.group(1) == "0")
    check("Swift canPlayNode: nodo 1 siempre en Normal",
          "return node == 1 || nodesLiberated.contains(node - 1)" in COMBAT_SWIFT)
    check("Swift init repara espejo de jefe desde el nodo jefe",
          "if self.nodesLiberated.contains(boss) { self.liberated.insert(level) }"
          in COMBAT_SWIFT)
    check("versión 0.8.0 build 12 en project.yml (subida en la 0.8.0)",
          'MARKETING_VERSION: "0.8.0"' in PROJECT_YML
          and 'CURRENT_PROJECT_VERSION: "12"' in PROJECT_YML)
    check("bundle intacto com.vankonig.proyectogravedad",
          "PRODUCT_BUNDLE_IDENTIFIER: com.vankonig.proyectogravedad"
          in PROJECT_YML)

    # --- Reproducción del bug 0.7.0 con la fórmula vieja ---
    old_first = max(1, min(4, 0)) * 11 + 1
    empty = C.GameProgress()
    check("bug 0.7.0 reproducido: fórmula vieja da 12 y 12...21 con candado",
          old_first == 12
          and not any(empty.can_play_node(n) for n in range(12, 22))
          and not empty.can_play_node(11))

    # --- Tramos exactos ---
    check("primer nodo por tramo: 1/12/23/34/45",
          [C.AdventureLoop.first_node(s) for s in range(5)]
          == [1, 12, 23, 34, 45])
    check("spawns por tramo: 1-10, 12-21, 23-32, 34-43, 45-54",
          [C.AdventureLoop.spawn_nodes_in_segment(s) for s in range(5)]
          == [list(range(1, 11)), list(range(12, 22)), list(range(23, 33)),
              list(range(34, 44)), list(range(45, 55))])
    all_spawns = [n for s in range(5)
                  for n in C.AdventureLoop.spawn_nodes_in_segment(s)]
    check("los 50 spawns + 5 jefes parten 1...55 sin solapes",
          sorted(all_spawns + C.AdventureLoop.BOSS_NODES) == list(range(1, 56))
          and len(set(all_spawns)) == 50)

    # --- Estado 1: progreso nuevo ---
    p = C.GameProgress()
    assert_first_node_playable("nuevo", p)
    check("nuevo: tramo 0 = abierto, 0/10, boss no listo, brilla el 1",
          (p.segment_state(0).locked, p.segment_state(0).shadows_done,
           p.segment_state(0).boss_ready, p.segment_state(0).boss_done,
           p.segment_state(0).available_node)
          == (False, 0, False, False, 1))
    check("nuevo: tramos 1-4 con candado y sin nodo disponible",
          all(p.segment_state(s).locked
              and p.segment_state(s).available_node is None
              for s in range(1, 5)))
    check("nuevo: solo el nodo 1 jugable; Hard/Caos del 1 con candado",
          p.playable_nodes("normal") == [1]
          and not p.can_play_node(1, "hard")
          and not p.can_play_node(1, "chaos"))

    # --- Estado 2: migrado con 0 progreso (claves viejas vacías) ---
    p = C.GameProgress(liberated=set(), hard_liberated=set(),
                       nodes_liberated=set(), nodes_hard_liberated=set(),
                       shadows_liberated=0)
    assert_first_node_playable("migrado 0 progreso", p)
    check("migrado 0 progreso: 0 fragmentos y brilla el nodo 1",
          len(p.liberated) == 0 and p.segment_state(0).available_node == 1)

    # --- Estado 3: migrado con jefes viejos liberados ---
    p = C.GameProgress(liberated={1}, shadows_liberated=7,
                       daily_done={"2026-12-11"})
    assert_first_node_playable("migrado jefe 1 viejo", p)
    check("migrado jefe 1: tramo 1-11 concedido, 1 fragmento, récord intacto",
          p.nodes_liberated == set(range(1, 12)) and len(p.liberated) == 1
          and p.shadows_liberated == 7 and p.daily_done == {"2026-12-11"})
    check("migrado jefe 1: tramo Guabá abierto y brilla el nodo 12",
          not p.segment_state(1).locked
          and p.segment_state(1).available_node == 12
          and p.segment_state(0).available_node is None)
    p = C.GameProgress(liberated={1, 3}, hard_liberated={2})
    assert_first_node_playable("migrado jefes 1 y 3 + Hard 2", p)
    check("migrado jefes 1,3: tramos 1-11 y 23-33; Hard 12-22; nada regalado",
          set(range(1, 12)) <= p.nodes_liberated
          and set(range(23, 34)) <= p.nodes_liberated
          and 12 not in p.nodes_liberated
          and p.nodes_hard_liberated == set(range(12, 23)))
    p = C.GameProgress(liberated={1, 2, 3, 4, 5})
    check("migrado 5 jefes viejos: 55 nodos, 5 fragmentos, rejuego abierto",
          p.nodes_liberated == set(range(1, 56)) and len(p.liberated) == 5
          and p.playable_nodes("normal") == list(range(1, 56)))

    # --- Reparación: nodo jefe sin espejo (guardado parcial) ---
    p = C.GameProgress(nodes_liberated={11})
    check("reparación nodo 11 suelto: fragmento 1 y tramo 1-11 completo",
          p.liberated == {1} and p.nodes_liberated == set(range(1, 12))
          and p.segment_state(1).available_node == 12)
    p = C.GameProgress(nodes_hard_liberated={22},
                       nodes_chaos_liberated={33})
    check("reparación Hard/Caos: espejos y tramos concedidos",
          p.hard_liberated == {2} and p.chaos_liberated == {3}
          and p.nodes_hard_liberated == set(range(12, 23))
          and p.nodes_chaos_liberated == set(range(23, 34)))
    assert_first_node_playable("reparación parcial", p)

    # --- Tras borrado normal y borrado total de desarrollador ---
    check("borrado normal = 9 claves; borrado total = 17 claves (0.8.0: +idioma +reseteo)",
          len(C.GameKeys.NORMAL_WIPE_KEYS) == 9
          and len(C.GameKeys.ALL_KEYS) == 17)
    for name in ("tras borrado normal", "tras borrado total"):
        p = C.GameProgress()  # claves borradas -> carga vacía
        assert_first_node_playable(name, p)
        check(f"{name}: 0 fragmentos, 0/10, brilla el nodo 1",
              len(p.liberated) == 0
              and p.segment_state(0).shadows_done == 0
              and p.segment_state(0).available_node == 1)

    # --- Progresión completa 1 -> 55 en Normal ---
    p = C.GameProgress()
    ok_chain = True
    ok_boss_gate = True
    ok_segment_open = True
    for n in range(1, 56):
        seg = C.AdventureLoop.segment(n)
        if not p.can_play_node(n, "normal"):
            ok_chain = False
        if p.segment_state(seg).available_node != n:
            ok_chain = False
        if C.AdventureLoop.is_boss_node(n):
            level = C.AdventureLoop.boss_level(n)
            if not (p.segment_spawn_count(seg, "normal") == 10
                    and p.can_challenge_boss(level, "normal")):
                ok_boss_gate = False
        elif p.can_challenge_boss(seg + 1, "normal"):
            # Antes de 10/10 el boss NO se reta (salvo justo tras el 10º
            # spawn, que es el nodo anterior al boss).
            if p.segment_spawn_count(seg, "normal") != 10:
                ok_boss_gate = False
        p.liberate_node(n, "normal")
        if C.AdventureLoop.is_boss_node(n) and n < 55:
            nxt = seg + 1
            if p.segment_state(nxt).locked or \
                    p.segment_state(nxt).available_node != n + 1:
                ok_segment_open = False
    check("progresión 1->55: cada nodo jugable y brillante en su turno",
          ok_chain)
    check("boss solo con 10/10 sombras en esa dificultad", ok_boss_gate)
    check("boss liberado abre el siguiente tramo en su primer nodo",
          ok_segment_open)
    check("fin Normal: 55 nodos, 5 fragmentos, todo rejuego",
          p.nodes_liberated == set(range(1, 56)) and len(p.liberated) == 5
          and p.next_playable_node() == 55 and p.can_play_node(55))
    check("Hard de cada nodo se abre tras su Normal; Caos tras su Hard",
          all(p.can_play_node(n, "hard") for n in range(1, 56))
          and not any(p.can_play_node(n, "chaos") for n in range(1, 56)))
    for n in range(1, 56):
        p.liberate_node(n, "hard")
    check("fin Hard: Caos abierto en los 55, checks Hard completos",
          all(p.can_play_node(n, "chaos") for n in range(1, 56))
          and all(p.check_mark(n, "hard")[0] for n in range(1, 56)))
    for n in range(1, 56):
        p.liberate_node(n, "chaos")
    check("fin Caos: checks completos y Caos violeta / Normal-Hard verde (0.8.0)",
          all(p.checks_for(n) == (True, True, True) for n in range(1, 56))
          and C.GameProgress.check_color_name("chaos") == "violeta"
          and C.GameProgress.check_color_name("normal") == "verde"
          and C.GameProgress.check_color_name("hard") == "verde")

    # --- Migración idempotente: relanzar 2 veces = mismo estado ---
    seeds = [
        C.GameProgress(),
        C.GameProgress(liberated={1, 3}, hard_liberated={2},
                       shadows_liberated=13, daily_done={"2026-12-10"}),
        C.GameProgress(nodes_liberated={11, 12, 13},
                       nodes_hard_liberated={11}),
        C.GameProgress(liberated={5}, nodes_liberated={1, 2, 3}),
        C.GameProgress(nodes_liberated=set(range(1, 56)),
                       nodes_hard_liberated=set(range(1, 23))),
    ]
    check("migración idempotente en 5 estados (2 relanzamientos, sin cambios)",
          all(snapshot(relaunch(relaunch(s))) == snapshot(relaunch(s))
              == snapshot(s) for s in seeds))
    check("migración no borra progreso real (checks/sombras/diario intactos)",
          snapshot(relaunch(seeds[1]))[7] == 13
          and seeds[1].daily_done == {"2026-12-10"}
          and set(range(1, 12)) <= relaunch(seeds[1]).nodes_liberated)

    # --- Ningún estado alcanzable deja cero nodos disponibles ---
    # Prefijos de la progresión (0...55 nodos en orden).
    ok = True
    for k in range(0, 56):
        p = C.GameProgress(nodes_liberated=set(range(1, k + 1)))
        if not p.playable_nodes("normal") or not p.can_play_node(1):
            ok = False
        if k < 55 and not any(p.can_play_node(n) and n not in p.nodes_liberated
                              for n in range(1, 56)):
            ok = False
    check("56 prefijos de progresión: siempre hay nodo jugable", ok)
    # Estados con huecos/corruptos: cualquier subconjunto debe dejar el
    # nodo 1 y un siguiente jugable en Normal.
    rng = random.Random(711)
    ok = True
    for _ in range(400):
        nodes = {n for n in range(1, 56) if rng.random() < 0.4}
        hard = {n for n in range(1, 56) if rng.random() < 0.2}
        chaos = {n for n in range(1, 56) if rng.random() < 0.1}
        bosses = {lv for lv in range(1, 6) if rng.random() < 0.3}
        p = C.GameProgress(liberated=bosses, nodes_liberated=nodes,
                           nodes_hard_liberated=hard,
                           nodes_chaos_liberated=chaos)
        if not p.can_play_node(1, "normal"):
            ok = False
        if not p.playable_nodes("normal"):
            ok = False
        if not p.can_play_node(p.next_playable_node(), "normal"):
            ok = False
        if len(p.nodes_liberated) < 55 and not any(
                p.can_play_node(n) and n not in p.nodes_liberated
                for n in range(1, 56)):
            ok = False
        # El tramo que contiene el siguiente nodo lo enseña disponible
        # o el nodo es rejuego de un tramo completo: nunca invisible.
        nxt = p.next_playable_node()
        seg = C.AdventureLoop.segment(nxt)
        visible = (nxt in C.AdventureLoop.spawn_nodes_in_segment(seg)
                   or C.AdventureLoop.is_boss_node(nxt))
        if not visible or p.segment_state(seg).locked:
            ok = False
    check("400 estados con huecos al azar: nunca cero nodos disponibles", ok)
    check("todo nodo 1...55 vive en exactamente un tramo visible del mapa",
          all(sum(1 for s in range(5)
                  if n in C.AdventureLoop.spawn_nodes_in_segment(s)
                  or n == C.AdventureLoop.boss_node_in_segment(s)) == 1
              for n in range(1, 56)))

    print()
    print("=" * 70)
    total = _passed + len(_failed)
    print(f"RESULTADO: {_passed}/{total} casos pasan")
    if _failed:
        print("FALLAN:", "; ".join(_failed))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
