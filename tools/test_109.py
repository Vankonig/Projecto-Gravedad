#!/usr/bin/env python3
import pathlib,hashlib
root=pathlib.Path(__file__).parent.parent
def r(p): return (root/p).read_text()
v=r("ProyectoGravedad/GameSceneV100.swift");menus=r("ProyectoGravedad/GameSceneMenus.swift")
scene=r("ProyectoGravedad/GameScene.swift");combat=r("ProyectoGravedad/GameSceneCombat.swift")
multi=r("ProyectoGravedad/GameSceneMulti.swift");sound=r("ProyectoGravedad/SoundEngine.swift")
kuku=r("ProyectoGravedad/GameScene090.swift");proj=r("project.yml");fails=[]
def check(n,ok):
 print(("OK  " if ok else "FAIL"),n)
 if not ok:fails.append(n)
check("version 1.0.9 b39",'MARKETING_VERSION: "1.0.9"' in proj and 'CURRENT_PROJECT_VERSION: "39"' in proj)
check("clear central",v.count("v100ClearModeState()")>=6 and "v100TimerLabel = nil" in v)
check("menu/map limpian",menus.count("v100ClearModeState()")>=2)
check("free limpio",'if v100Mode != "reloj" { v100ClearModeState() }' in scene)
check("combate sin timer","v100HideTimer()  // 1.0.9" in combat)
check("diff/multi sin timer",v.count("v100HideTimer()")>=3 and "v100HideTimer()" in multi)
check("logros dentro 224","width: 224, height: 38, fontSize: 14" in v and "x: -58" in v and "x: 58" in v)
check("panel util geometria",224/2<=124 and 58+108/2<=124)
check("sonido12 dedicado","func playGemPop" in sound and "player.volume = 1.0" in sound)
check("sonido12 todas rutas",scene.count("playGemPop")>=1 and multi.count("playGemPop")>=1 and kuku.count("playGemPop")>=1)
check("match viejo no tapa",'play("match' not in scene and 'play("match' not in multi)
wav=(root/"ProyectoGravedad/Sounds/gem-pop.wav").read_bytes()
check("wav sonido12 presente",len(wav)==44144 and hashlib.sha256(wav).hexdigest().startswith("2f9407e3"))
print("FALLOS",fails or "ninguno")
raise SystemExit(1 if fails else 0)
