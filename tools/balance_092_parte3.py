#!/usr/bin/env python3
"""Balance Parte 3 (0.9.2): trucos de Sombras en nodos pares.

Modelo pareado sobre el tablero real (balance_090): mismos nodos
pares 2/4/6/8/10 (roca/oscuridad/robar escudo/roca/oscuridad),
misma semilla, trucos ENCENDIDOS contra APAGADOS, con supers y
amuletos fuera del modelo (default ninguno). La oscuridad es
visual en el modelo (sin efecto en lógica, como el Múcaro).
Uso: python3 tools/balance_092_parte3.py [partidas] [semilla]
"""
import statistics, sys
from concurrent.futures import ProcessPoolExecutor
import balance_090 as B
import combat_logic_mirror as C

NODES = (2, 4, 6, 8, 10)


def cell(args):
    node, diff, profile, games, seed, tricks = args
    C.PARTE090_SHADOW_TRICKS = tricks
    group = {"normal": 1, "hard": 2, "chaos": 3}[diff]
    fight = C.ShadowFight.for_node_difficulty(node, diff, group)
    res = B.run(fight, profile, games, seed, shadow=fight)
    wins = sum(1 for r in res if r.outcome == "liberado")
    return node, diff, profile, tricks, wins, statistics.mean(
        r.seconds for r in res)


def main():
    games = int(sys.argv[1]) if len(sys.argv) > 1 else 80
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 20261212
    jobs = [(n, d, p, games, seed, t)
            for d in ("normal", "hard", "chaos")
            for p in ("medio", "bueno") for t in (False, True)
            for n in NODES]
    with ProcessPoolExecutor(4) as ex:
        rows = list(ex.map(cell, jobs))
    for diff in ("normal", "hard", "chaos"):
        for profile in ("medio", "bueno"):
            for tricks in (False, True):
                sel = [r for r in rows if r[1] == diff
                       and r[2] == profile and r[3] == tricks]
                tot = sum(r[4] for r in sel)
                total = games * len(NODES)
                detalle = " · ".join(
                    f"n{r[0]} {C.shadow_trick_for_node(r[0])} "
                    f"{r[4]}/{games} {r[5]:.0f}s" for r in sel)
                print(f"pares {diff} {profile} trucos="
                      f"{'on' if tricks else 'off'}: {tot}/{total} "
                      f"({100*tot/total:.0f}%) · {detalle}")


if __name__ == "__main__":
    main()
