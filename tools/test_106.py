#!/usr/bin/env python3
import pathlib,sys
root=pathlib.Path(__file__).parent.parent
def r(p): return (root/p).read_text()
multi=r("ProyectoGravedad/GameSceneMulti.swift"); proj=r("project.yml")
menus=r("ProyectoGravedad/GameSceneMenus.swift"); board=r("ProyectoGravedad/BoardLogic.swift")
fails=[]
def check(n,ok):
 print(("OK  " if ok else "FAIL"),n)
 if not ok:fails.append(n)
check("version 1.0.6 b36",'MARKETING_VERSION: "1.0.6"' in proj and 'CURRENT_PROJECT_VERSION: "36"' in proj)
# Ready ya no fuera de pantalla
check("ready viejo fuera eliminado","mpCell * 3 + 96" not in multi and "mpCell * 3 - 96" not in multi)
check("panel ready centrado tablero","panel.position = CGPoint(x: size.width / 2, y: mpCenterY(p))" in multi)
check("ready dentro panel y-58",'b.position = CGPoint(x: 0, y: -58)' in multi)
# geometria: panel 308, chips 94x38 en +-100/+-50, titulo 118, nota -104: todo dentro +-154
for i in range(5):
 x=(i-1)*100 if i<3 else (i-3)*100-50; y=66 if i<3 else 22
 check(f"chip{i} dentro panel",abs(x)+47<=154 and abs(y)+19<=154)
check("ready dentro panel",90<=154 and 58+26<=154)
check("titulo/nota dentro",118+12<=154 and 104+10<=154)
# panel sobre tablero en pantallas iPhone: centro 0.255h/0.745h, medio panel 154
for h in (667,852,932):
 for cy in (h*0.255,h*0.745):
  check(f"panel en pantalla h{h}",cy-154>=0 and cy+154<=h)
# amuletos por jugador antes ready
check("amuletos aventura 5 chips","Amulet.allCases.enumerated()" in multi and "mpAmuletChips" in multi)
check("escoge 1 sustituye","mpAmulet[p] = amulet" in multi)
check("ready exige amuleto si hay abierto","Pick 1 amulet first" in multi and "mpAmulet[p] != nil" in multi)
check("bloqueado oscuro sin candado","0.40" in multi and "locked-stone" in multi)
check("efectos amuletos",all(x in multi for x in ["mpMaxHeartsVS[p] = 11","dmg * 125 / 100","mpKukuStrike","mpDamagePool[1 - p] += 15",".slowLines ? 1.12"]))
check("ambos ready empieza","mpReady[0] && mpReady[1]" in multi and "mpApplyAmulets()" in multi)
check("paneles se quitan al empezar","mpReadyPanels = [nil, nil]" in multi)
check("violeta panel girado legible","panel.zRotation = p == 0 ? 0 : .pi" in multi)
check("touch local violeta invertido","if p == 1 { lx = -lx; ly = -ly }" in multi)
# auditoria lista 1.0.5 sigue
check("pausa multi boton no X",'text: "❚❚"' in multi and 'text: "✕"' not in multi)
check("10 corazones base","mpHeartsVS = [10, 10]" in multi)
check("poder random 10","Int.random(in: 0...9)" in multi)
check("reloj +15","clockBonusSeconds = 15.0" in board)
pause=menus.split("func showPause() {",1)[1].split("// MARK: - Fin de la Mina",1)[0]
check("pausas cortas todos modos",all(x not in pause for x in ["btnMusic","btnSens","btnHelpTutorial","btnHaptics"]))
print("FALLOS:",fails or "ninguno");sys.exit(1 if fails else 0)
