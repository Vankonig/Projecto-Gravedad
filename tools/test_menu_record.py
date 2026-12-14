#!/usr/bin/env python3
import pathlib,sys
root=pathlib.Path(__file__).parent.parent
m=(root/"ProyectoGravedad/GameSceneMenus.swift").read_text()
g=(root/"ProyectoGravedad/GameScene.swift").read_text()
c=(root/"ProyectoGravedad/GameSceneCombat.swift").read_text()
fails=[]
def check(n,ok):
    print(("OK  " if ok else "FAIL"),n)
    if not ok: fails.append(n)
menu=m[m.index("func showMenu()"):m.index("func showSettings()")]
check("sin record en menu principal", "minaRecord" not in menu and "recordY" not in menu)
check("record en FreeMode", "v100Mode.isEmpty" in g and "tx(.minaRecord" in g)
check("contador bossrush/los100", 'v100Mode == "bossrush" ? 13 : 100' in c and "Derrotados" in c and "Defeated" in c)
check("nombre 2 lineas vertical", "conContador ? 2 : 1" in c)
print("FALLOS:",fails or "ninguno"); sys.exit(1 if fails else 0)
