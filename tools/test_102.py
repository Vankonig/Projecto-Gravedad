#!/usr/bin/env python3
import pathlib,sys
root=pathlib.Path(__file__).parent.parent
def read(p): return (root/p).read_text()
multi,v100,menus,proj=[read(f"ProyectoGravedad/{x}") if x!="project.yml" else read(x) for x in ["GameSceneMulti.swift","GameSceneV100.swift","GameSceneMenus.swift","project.yml"]]
fails=[]
def check(n,ok):
 print(("OK  " if ok else "FAIL"),n)
 if not ok: fails.append(n)
check("startMulti clearOverlay","clearOverlay()   // 1.0.2" in multi)
check("menu Multijugador",'t100("Multijugador","Multiplayer")' in menus)
check("titulo MULTIJUGADOR",'t100("MULTIJUGADOR","MULTIPLAYER")' in v100)
check("Sombra VS y Co-op",'"Sombra VS"' in v100 and '"Co-op"' in v100)
check("sin 2P visible","(2P)" not in v100)
check("titulo no grande","title.count > 12 ? 21 : 26" in v100)
check("version 1.0.2 b32",'MARKETING_VERSION: "1.0.2"' in proj and 'CURRENT_PROJECT_VERSION: "32"' in proj)
print("FALLOS:",fails or "ninguno"); sys.exit(1 if fails else 0)
