#!/usr/bin/env python3
"""Modelo pareado 0.9.2 Parte 3: mismas semillas, tablero real,
medio/bueno, CON supers y trucos de sombra (banderas PARTE090_*
en combat_logic_mirror; amuletos fuera del modelo: default ninguno).
Trucos en nodos pares: tools/balance_092_parte3.py.
Uso: python3 tools/modelo_090.py [partidas] [semilla]"""
import statistics, sys
from concurrent.futures import ProcessPoolExecutor
import balance_090 as B
import combat_logic_mirror as C

def cell(args):
    kind, idx, diff, profile, games, seed = args
    if kind == "boss":
        spec = {"normal": C.spec, "hard": C.hard_spec, "chaos": C.chaos_spec}[diff](idx+1)
        res = B.run(spec, profile, games, seed)
        hp = spec.enemy_hp
    else:
        node = (1,12,23,34,45)[idx]
        fight = C.ShadowFight.for_node_difficulty(node, diff, {"normal":1,"hard":2,"chaos":3}[diff])
        res = B.run(fight, profile, games, seed, shadow=fight)
        hp = fight.total_hp
    wins = [r for r in res if r.outcome == "liberado"]
    return kind, idx, diff, profile, hp, len(wins), statistics.mean(r.seconds for r in res)

def main():
    games = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 20261212
    jobs = [(k,i,d,p,games,seed) for k in ("boss","shadow") for d in ("normal","hard","chaos")
            for i in range(5) for p in ("medio","bueno")]
    with ProcessPoolExecutor(4) as ex:
        out = list(ex.map(cell, jobs))
    for kind in ("boss","shadow"):
        for diff in ("normal","hard","chaos"):
            for profile in ("medio","bueno"):
                rows = [r for r in out if r[0]==kind and r[2]==diff and r[3]==profile]
                tot = sum(r[5] for r in rows)
                print(f"{kind} {diff} {profile}: {tot}/{games*5} ({100*tot/(games*5):.0f}%) "
                      + " · ".join(f"{r[4]}HP {r[5]}/{games} {r[6]:.0f}s" for r in rows))
if __name__ == "__main__":
    main()
