#!/usr/bin/env python3
import pathlib
root=pathlib.Path(__file__).parent.parent
def r(p): return (root/p).read_text()
multi=r("ProyectoGravedad/GameSceneMulti.swift");proj=r("project.yml")
board=r("ProyectoGravedad/BoardLogic.swift");combat=r("ProyectoGravedad/CombatLogic.swift")
scene=r("ProyectoGravedad/GameScene.swift");cscene=r("ProyectoGravedad/GameSceneCombat.swift")
fails=[]
def check(n,ok):
 print(("OK  " if ok else "FAIL"),n)
 if not ok:fails.append(n)
check("version 1.0.8 b38",'MARKETING_VERSION: "1.0.8"' in proj and 'CURRENT_PROJECT_VERSION: "38"' in proj)
check("sin viraje forzado specs","bossTurnInterval: 16" not in combat and "bossTurnInterval: 15" not in combat and "bossTurnInterval: 14" not in combat)
check("sombra sin turnGravity",".turnGravity)" not in combat.split("case 2:")[1][:80])
check("startBossTurn no-op","fuera el viraje forzado" in cscene and "bossOffset = direction" not in cscene)
check("gravedad efectiva sensor","physicalGravity  // 1.0.8" in scene)
check("reloj 3 match","clockRun.count >= 3" in board and board.count("clockRun")>=6)
check("reloj +15 c/u","clockBonusSeconds = 15.0" in board)
check("anti flotantes","anti-flotantes" in scene and "nada flotando" in scene)
check("multi sin amuletos/habilidades","mpAmulet" not in multi and "mpPower" not in multi and "Escoge 1 amuleto" not in multi)
check("ready simple 10 corazones","10 corazones" in multi and "mpHeartsVS = [10, 10]" in multi)
check("cuenta 3-2-1",'["3", "2", "1"]' in multi and "mpCountdown" in multi)
check("revancha rapida","Revancha" in multi and "revancha rápida" in multi)
check("empate","¡EMPATE!" in multi and "mpHeartsVS[0] <= 0 && mpHeartsVS[1] <= 0" in multi)
for w,h in [(375,667),(393,852),(430,932)]:
 cell=min((w-20)/6,(h/2-92)/6);cy=84+cell*3;panel=min(300,cell*6+14,h/2-16)
 check(f"panel ready centrado h{h}",cy-panel/2>=0 and cy+panel/2<=h/2)
print("FALLOS",fails or "ninguno")
raise SystemExit(1 if fails else 0)
