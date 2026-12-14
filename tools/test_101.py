#!/usr/bin/env python3
"""1.0.1 QoL + mapa páginas: auditoría de fuentes."""
import pathlib,sys
root=pathlib.Path(__file__).parent.parent
def read(p): return (root/p).read_text()
m,g,v,o,c,s = [read(f"ProyectoGravedad/{x}") for x in
 ["GameSceneMenus.swift","GameScene.swift","GameSceneV101.swift",
  "GameScene090.swift","GameSceneCombat.swift","SoundEngine.swift"]]
fails=[]
def check(n,ok):
    print(("OK  " if ok else "FAIL"),n)
    if not ok: fails.append(n)
check("mapa paginas 5+5+final", "Array(0..<5)" in m and "Array(5..<10)" in m and "[10, 11]" in m)
check("grid 20 sin crash", "72 - (i / 5) * 37" in m and "tabletRowYs[min(1, i / 5)]" in m)
check("quebrantador 131-133", "[131, 132, 133]" in m)
check("portrait nombre dificultad", "difTexto" in m and "Normal" in m and "Caos" in m)
check("flechas pagina", "btnMapPrev" in m and "btnMapNext" in v)
check("tutorial fotos 7 paginas", v.count('("historia-3"')==1 and "v101TutorialPages" in v and "btnTutNext" in v)
check("tutorial viejo fuera", "tutorial viejo fuera" in o)
check("nivel1 popup", '"v101TutorialSeen"' in c and 'returnTo: "level1"' in c)
check("mini retos/multi", "v101MiniRetosSeen" in read("ProyectoGravedad/GameSceneV100.swift"))
check("vibracion 3 niveles", "v101VibrationLevel" in v and "intensity: nivel == 1 ? 0.45 : 1.0" in g)
check("musica/efectos separados", "musicEnabled" in s and "btnMusic" in m)
check("auto-pausa", "willResignActiveNotification" in g)
check("confirmar salir", "showExitConfirm101" in m and "btnExitConfirm" in v)
check("ayuda en pausa", "btnHelpTutorial" in m)
check("idioma/ajustes no reset", "conservar" in m and "GameKeys.language" in m)
check("carga rapida fade", "fadeIn(withDuration: 0.08)" in g)
check("version 1.0.1 b31", 'MARKETING_VERSION: "1.0.1"' in read("project.yml") and 'CURRENT_PROJECT_VERSION: "31"' in read("project.yml"))
print("FALLOS:",fails or "ninguno"); sys.exit(1 if fails else 0)
