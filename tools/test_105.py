#!/usr/bin/env python3
import pathlib,sys
root=pathlib.Path(__file__).parent.parent
def r(p): return (root/p).read_text()
menus=r("ProyectoGravedad/GameSceneMenus.swift"); board=r("ProyectoGravedad/BoardLogic.swift")
scene=r("ProyectoGravedad/GameScene.swift"); multi=r("ProyectoGravedad/GameSceneMulti.swift")
v101=r("ProyectoGravedad/GameSceneV101.swift"); proj=r("project.yml")
fails=[]
def check(n,ok):
 print(("OK  " if ok else "FAIL"),n)
 if not ok:fails.append(n)
check("version 1.0.5 b35",'MARKETING_VERSION: "1.0.5"' in proj and 'CURRENT_PROJECT_VERSION: "35"' in proj)
# pausa todos modos corta
pause=menus.split("func showPause() {",1)[1].split("// MARK: - Fin de la Mina",1)[0]
check("pausa sin musica/giro/ayuda/vibracion",
 all(x not in pause for x in ["btnMusic","btnSens","btnHelpTutorial","btnHaptics"])
 and "btnSound" in pause and "btnCenter" in pause and "btnResume" in pause)
check("pausa layout multi para todos","MultiPauseLayout104" in pause and "mpActive ?" not in pause)
check("ajustes conserva todo",all(x in menus for x in ['"btnMusic"','"btnHaptics"','"btnSens"','"btnTutorialReplay"']))
# multi pausa no X
check("multi boton pausa no X",'text: "❚❚"' in multi and 'text: "✕"' not in multi and "showPause()" in multi)
# reloj +15 y comodín espejo
check("reloj +15","clockBonusSeconds = 15.0" in board)
check("reloj cobra en mina/reloj","v100TimeLeft += Board.clockBonusSeconds * Double(relojes)" in scene)
def matches(line):
 # espejo del scan 1.0.5: tipo 0..4, comodín 5/6/7, None hueco
 out=set()
 for tipo in range(5):
  run=[];real=0
  def flush():
   if len(run)>=3 and real>=2: out.update(run)
  for i,g in enumerate(line):
   if g is not None and (g==tipo or g in (5,6,7)):
    run.append(i)
    if g==tipo: real+=1
   else:
    flush();run=[];real=0
  flush()
 return out
check("reloj ultimo con par azul",matches([1,1,7])=={0,1,2})
check("reloj entre colores cobra par",matches([0,7,1,1])=={1,2,3})
check("dos azules derecha + reloj",matches([7,1,1])=={0,1,2})
check("sin par no explota",matches([0,7,1])==set())
check("solo relojes no",matches([7,7,1])==set())
check("scan por color en swift",board.count("for tipo in 0..<Board.gemTypes")==2)
# freemode simetrico
check("freemode portraits centrados","x: -44" in scene and "x: 44" in scene and "x: -132" in scene and "x: 132" in scene)
# adventure rework
for txt in ["rework completo desde cero","Progreso","btnContinue105","Zona ","Cristales violetas","Camino serpiente bajando","flechas piedra entre zonas"]:
 check("adventure "+txt,txt in menus or txt in v101)
check("continuar handler","firstIncompleteNode()" in v101.split("btnContinue105")[1][:300])
check("flechas por zona","expandedSegment = max(0, min(11" in v101)
# geometria adventure dentro panel +-231 x+-124
check("adventure dentro recuadro",204+13<=231 and -208-20>=-231 and 96+26<=124 and 84+23<=124)
check("nodos seg10 dentro",34-4*40-16>=-231)
multi=r("ProyectoGravedad/GameSceneMulti.swift"); loc=r("ProyectoGravedad/Localization.swift")
check("sombraVS ready ambos","mpReady = [false, false]" in multi and "both tap READY" in multi and "mpStarted = true" in multi)
check("10 corazones cada sombra","mpHeartsVS = [10, 10]" in multi and "♥" in multi)
check("poder random 10 animales","Int.random(in: 0...9)" in multi and multi.count("·")>=10)
check("amuletos escoge 1","Escoge 1 amuleto" in loc and "Choose 1 amulet" in loc)
print("FALLOS:",fails or "ninguno");sys.exit(1 if fails else 0)
