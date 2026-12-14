#!/usr/bin/env python3
import pathlib,sys
root=pathlib.Path(__file__).parent.parent
g=(root/"ProyectoGravedad/GameScene.swift").read_text()
a=(root/"ProyectoGravedad/ProyectoGravedadApp.swift").read_text()
fails=[]
def check(n,ok):
    print(("OK  " if ok else "FAIL"),n)
    if not ok: fails.append(n)
check("sensor 100Hz","1.0 / 100.0" in g)
check("umbrales","0.55 : 0.68" in g and "1.12 : 1.30" in g)
check("confirmacion","0.05 : 0.08" in g)
check("fps maximo","preferredFramesPerSecond = UIScreen.main.maximumFramesPerSecond" in a)
check("culling","shouldCullNonVisibleNodes = true" in a)
print("FALLOS:",fails or "ninguno"); sys.exit(1 if fails else 0)
