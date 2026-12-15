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
b=(root/"ProyectoGravedad/BoardLogic.swift").read_text(); g=(root/"ProyectoGravedad/GameScene.swift").read_text()
check("reloj no comodin","g.type == Board.sunType || g.type == Board.clockType" not in b)
check("reloj max3 80%","maxClockOnBoard = 3" in b and "clockSpawnChance = 0.80" in b)
check("especiales en linea","lineTypes[lane] = type" in g and "spawnClock" not in g and "spawnCemi" not in g)
check("fin reloj menu","Reintentar" in v100 and "Récord:" in v100)
print("FALLOS:",fails or "ninguno"); sys.exit(1 if fails else 0)
