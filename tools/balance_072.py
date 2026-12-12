#!/usr/bin/env python3
"""Modelo de balance de Borikén 0.7.2 — HP largos sin muro.

Uso:  python3 tools/balance_072.py [partidas_por_celda] [semilla]
      python3 tools/balance_072.py 80 20261211 --candidate-x4

Compara, con las MISMAS semillas por celda (comparación pareada sobre
balance_070.Game, tablero real y jugador imperfecto medio/bueno):

  - 0.7.1: HP tal como quedaron en la 0.7.1 (tabla OLD_HP de abajo).
  - 0.7.2: HP actuales del espejo (combat_logic_mirror), que son los
    del Swift. Si cambias un HP en el Swift/espejo, esta columna se
    mueve sola; la de 0.7.1 queda fija como referencia histórica.
  - x4 (solo con --candidate-x4): el pedido literal de William
    (Normal y Hard x4, Caos como en 0.7.1), para documentar con
    números por qué se desvió: el medio deja de ganar en Normal y
    Hard x4 queda por debajo de un Caos ganable, así que "Caos más
    duro que Hard" y "Caos ganable por el bueno (30-50%)" no pueden
    cumplirse a la vez con x4 ciego. Ver tools/INTEGRACION-072.md.

Solo cambia el HP entre columnas: líneas, ataques, trucos, gracia,
grupos y daño son los de la 0.7.1 en las tres. Sombras: un grupo
representativo por dificultad (Normal x1, Hard x2, Caos x3; el HP
total es el mismo sea cual sea el grupo, solo cambia el reparto).

Salida: por jefe/tramo y dificultad, victorias/80 y duración media
de TODAS las batallas (victorias y derrotas) del medio y del bueno,
más la mediana de victoria. El bot es un suelo optimista, no una
promesa: el playtest de William manda.
"""

from __future__ import annotations

import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

import balance_070 as B
import combat_logic_mirror as C

# HP exactos de la 0.7.1 (verificados en CombatLogic.swift de esa
# versión): jefes Normal/Hard/Caos y totales de sombra por tramo.
OLD_HP = {
    ("boss", "normal"): (200, 270, 340, 330, 260),
    ("boss", "hard"): (500, 420, 520, 400, 350),
    ("boss", "chaos"): (1500, 1800, 2000, 2200, 2400),
    ("shadow", "normal"): (60, 80, 100, 100, 100),
    ("shadow", "hard"): (120, 160, 200, 200, 200),
    ("shadow", "chaos"): (180, 240, 300, 300, 300),
}
BOSS_NAMES = ("Juey", "Guabá", "Culebrón", "Múcaro", "Sapo")
SHADOW_NODES = (1, 12, 23, 34, 45)          # primer spawn de cada tramo
GROUP_SIZE = {"normal": 1, "hard": 2, "chaos": 3}
DIFFS = ("normal", "hard", "chaos")
DIFF_LABEL = {"normal": "Normal", "hard": "Hard", "chaos": "Caos"}


def new_hp(kind: str, diff: str) -> tuple:
    """HP 0.7.2 leídos del espejo (fuente única con el Swift)."""
    if kind == "boss":
        fn = {"normal": C.spec, "hard": C.hard_spec,
              "chaos": C.chaos_spec}[diff]
        return tuple(fn(n).enemy_hp for n in range(1, 6))
    return tuple(
        C.ShadowFight.for_node_difficulty(node, diff, 1).total_hp
        for node in SHADOW_NODES)


def hp_table(version: str) -> dict:
    if version == "071":
        return OLD_HP
    if version == "072":
        return {(k, d): new_hp(k, d) for k in ("boss", "shadow")
                for d in DIFFS}
    if version == "x4":  # pedido literal: Normal/Hard x4, Caos 0.7.1
        return {(k, d): (tuple(h * 4 for h in OLD_HP[(k, d)])
                         if d != "chaos" else OLD_HP[(k, d)])
                for k in ("boss", "shadow") for d in DIFFS}
    raise ValueError(version)


def run_cell(args):
    """Una celda: (versión, tipo, índice 0-4, dificultad, perfil)."""
    version, kind, idx, diff, profile, games, seed = args
    hp = hp_table(version)[(kind, diff)][idx]
    if kind == "boss":
        base = {"normal": C.spec, "hard": C.hard_spec,
                "chaos": C.chaos_spec}[diff](idx + 1)
        results = B.run(replace(base, enemy_hp=hp), profile, games, seed)
    else:
        node = SHADOW_NODES[idx]
        fight = C.ShadowFight.for_node_difficulty(
            node, diff, GROUP_SIZE[diff])
        fight = replace(fight, hp_per_shadow=C.ShadowFight.split_hp(
            hp, GROUP_SIZE[diff]))
        results = B.run(fight, profile, games, seed, shadow=fight)
    wins = [r for r in results if r.outcome == "liberado"]
    return (version, kind, idx, diff, profile, hp, len(wins),
            statistics.mean(r.seconds for r in results),
            statistics.median(r.seconds for r in wins) if wins else 0.0)


def fmt(cell, games: int) -> str:
    _, _, _, _, _, hp, wins, mean_s, med_win = cell
    med = f"/{med_win:.0f}s" if wins else "/—"
    return f"{hp} HP · {wins}/{games} ({100 * wins / games:.0f}%) · {mean_s:.0f}s{med}"


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    games = int(args[0]) if len(args) > 0 else 80
    seed = int(args[1]) if len(args) > 1 else 20261211
    versions = ["071", "072"] + (["x4"] if "--candidate-x4" in sys.argv
                                 else [])
    jobs = [(v, k, i, d, p, games, seed)
            for v in versions for k in ("boss", "shadow")
            for d in DIFFS for i in range(5)
            for p in ("medio", "bueno")]
    with ProcessPoolExecutor(4) as ex:
        cells = {(c[0], c[1], c[2], c[3], c[4]): c
                 for c in ex.map(run_cell, jobs)}

    print(f"Borikén 0.7.2 — modelo antes/después, {games} partidas/celda, "
          f"semilla {seed} (pareado: mismas semillas en cada columna)")
    print("Formato: HP · victorias (victoria %) · duración media de todas "
          "las batallas / mediana de victoria. Solo cambia el HP; "
          "líneas/ataques/trucos/grupos = 0.7.1.")
    for kind, names in (("boss", BOSS_NAMES),
                        ("shadow", tuple(f"Tramo {i}" for i in range(5)))):
        for diff in DIFFS:
            print(f"\n### {'Jefes' if kind == 'boss' else 'Sombras'} "
                  f"{DIFF_LABEL[diff]}"
                  + (f" (grupo x{GROUP_SIZE[diff]})" if kind == "shadow"
                     else ""))
            print("| Enemigo | " + " | ".join(
                f"{v} medio | {v} bueno" for v in versions) + " |")
            print("|---|" + "---|" * (2 * len(versions)))
            for i, name in enumerate(names):
                row = [name]
                for v in versions:
                    for p in ("medio", "bueno"):
                        row.append(fmt(cells[(v, kind, i, diff, p)], games))
                print("| " + " | ".join(row) + " |")
            # Totales por dificultad (la puerta que importa).
            tot = ["**Total**"]
            for v in versions:
                for p in ("medio", "bueno"):
                    wins = sum(cells[(v, kind, i, diff, p)][6]
                               for i in range(5))
                    mean_s = statistics.mean(
                        cells[(v, kind, i, diff, p)][7] for i in range(5))
                    tot.append(f"**{wins}/{5 * games} "
                               f"({100 * wins / (5 * games):.0f}%) · "
                               f"{mean_s:.0f}s**")
            print("| " + " | ".join(tot) + " |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
