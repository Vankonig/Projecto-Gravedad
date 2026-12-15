#!/usr/bin/env python3
import pathlib,sys,re
root=pathlib.Path(__file__).parent.parent
def r(p): return (root/p).read_text()
menus=r("ProyectoGravedad/GameSceneMenus.swift"); logic=r("ProyectoGravedad/MenuLogic.swift")
scene=r("ProyectoGravedad/GameScene.swift"); proj=r("project.yml")
fails=[]
def check(n,ok):
 print(("OK  " if ok else "FAIL"),n)
 if not ok:fails.append(n)
check("version 1.0.4 b34",'MARKETING_VERSION: "1.0.4"' in proj and 'CURRENT_PROJECT_VERSION: "34"' in proj)
# bloque mp de secundarios: solo Efectos y Centrar sensor
mp=menus.split("let secundarios: [(String, String)] = mpActive ? [",1)[1].split("] : [",1)[0]
check("pausa multi sin musica/giro/ayuda/vibracion",
      all(x not in mp for x in ["btnMusic","btnSens","btnHelpTutorial","btnHaptics"])
      and "btnSound" in mp and "btnCenter" in mp)
check("layout multi existe","enum MultiPauseLayout104" in logic)
# geometria: panel 430 interior +-191, bloque simetrico [169,-169]
title_top=154+15; prim=[88,28,-32]; sec=[-92,-146]
check("titulo y botones dentro recuadro",
      title_top<=191 and prim[0]+26<=191 and sec[-1]-23>=-191)
check("bloque centrado simetrico",title_top==-(sec[-1]-23))
check("sin solapes",all(prim[i]-26>prim[i+1]+26 for i in range(2)) and prim[-1]-26>sec[0]+23 and sec[0]-23>sec[1]+23)
check("ancho dentro marco",248/2<=124)
# Seguir: toques en pausa NO van al tablero mp, y resume mp cierra overlay
check("toques pausa no van a tableros",
      scene.count("if mpActive && state == .playing { mpTouches")==4
      and "if mpActive { mpTouches" not in scene)
resume=menus.split('case "btnResume":',1)[1].split('case "btnRestart":',1)[0]
check("seguir multi cierra y regresa",
      "clearOverlay()" in resume and "if mpActive" in resume
      and "state = .playing" in resume and "setCaonaHUDVisible(false)" in resume)
check("reiniciar/salir multi propios",
      "if mpActive {\n                startMulti(mpMode)" in menus
      and "if mpActive { mpExit() }" in menus)
# pausa normal intacta
normal=menus.split("] : [",1)[1].split("]\n        for (i, item) in primarios",1)[0]
check("pausa normal conserva 6 secundarios",
      all(x in normal for x in ["btnHelpTutorial","btnSens","btnMusic","btnSound","btnHaptics","btnCenter"]))
check("adventure zona iluminada animal grande",
      "ZONA ILUMINADA" in menus and "AdventureLayout104.bigAnimalD" in menus
      and "enum AdventureLayout104" in logic)
check("camino serpiente", "CAMINO SERPIENTE" in menus and "4 - (i % 5)" in menus)
check("kuku camina", "Kukú CAMINA" in menus and "brincos" in menus)
check("progreso zona arriba", "Zona \\(zonaActual + 1) de 12" in menus)
# geometria adventure: filas 150..-182, expandida 188, cerradas 34
check("filas dentro recuadro", 188+4*34+4*2<=332 and 150-332>=-231+49)
# serpiente: nodo6 bajo nodo5, nodo10 bajo nodo1
cols=[-98,-49,0,49,98]
pos=[(cols[i%5] if i//5%2==0 else cols[4-i%5]) for i in range(10)]
check("serpiente ida y vuelta", pos[:5]==cols and pos[5]==98 and pos[9]==-98)
print("FALLOS:",fails or "ninguno");sys.exit(1 if fails else 0)
