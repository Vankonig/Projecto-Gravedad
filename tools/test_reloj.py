#!/usr/bin/env python3
"""b30 Contra el Reloj: timer grande centrado, HUD abajo, gema reloj."""
import pathlib, sys
root=pathlib.Path(__file__).parent.parent
b=(root/"ProyectoGravedad/BoardLogic.swift").read_text()
g=(root/"ProyectoGravedad/GameScene.swift").read_text()
v=(root/"ProyectoGravedad/GameSceneV100.swift").read_text()
e=(root/"ProyectoGravedad/GameSceneEffects.swift").read_text()
fails=[]
def check(n,ok):
    print(("OK  " if ok else "FAIL"),n)
    if not ok: fails.append(n)
check("tipo7 exclusivo", "static let clockType = 7" in b and "maxClockOnBoard = 1" in b)
check("mediana 35% +5s", "clockSpawnChance = 0.35" in b and "clockBonusSeconds = 5.0" in b)
check("comodin 3 escaneos", b.count("|| g.type == Board.clockType")>=2 and "|| g.type == Board.clockType {" in b)
check("clockCleared x3", b.count("clockCleared: cleared.filter") == 3)
check("spawn solo reloj", 'if v100Mode == "reloj", fightLines >= 2' in g and "spawnClock" in g)
check("arte reloj", '"reloj-piedra-gema"' in g)
check("timer grande centrado", "v100PlaceTimer(x: 0, y: zonaArriba + 22, size: 40)" in g)
check("abajo centrado", "x: -42, y: zonaAbajo" in g and "x: 42, y: zonaAbajo" in g and "x: -128" in g and "x: 128" in g)
check("timer formato/rojo", 'String(format: "%d:%02d"' in v and "v100TimeLeft <= 10" in v)
check("romper suma tiempo", "v100TimeLeft += Board.clockBonusSeconds" in e and 'step.clockCleared > 0, v100Mode == "reloj"' in e)
print("FALLOS:",fails or "ninguno"); sys.exit(1 if fails else 0)
