#!/usr/bin/env python3
import pathlib,sys
root=pathlib.Path(__file__).parent.parent
m=(root/"ProyectoGravedad/GameSceneMulti.swift").read_text()
v=(root/"ProyectoGravedad/GameSceneV100.swift").read_text()
g=(root/"ProyectoGravedad/GameScene.swift").read_text()
a=(root/"ProyectoGravedad/ProyectoGravedadApp.swift").read_text()
fails=[]
def check(n,ok):
    print(("OK  " if ok else "FAIL"),n)
    if not ok: fails.append(n)
check("guerra real", 'startMulti("guerra")' in v and "startGame()" not in v.split("btnVGuerra")[1].split("btnVCoop")[0])
check("coop real", 'startMulti("coop")' in v)
check("dos tableros", "mpGrid[p]" in m and "for p in 0...1" in m)
check("sin sensor", "if mpActive { mpTick(dt); return }" in g)
check("multitouch", "isMultipleTouchEnabled = true" in a)
check("vida x3 fases", "900" in m and "base * 3" in m)
check("ataque contraria", "let foe = 1 - p" in m)
print("FALLOS:",fails or "ninguno"); sys.exit(1 if fails else 0)
