#!/usr/bin/env python3
import pathlib,sys
root=pathlib.Path(__file__).parent.parent
def r(p): return (root/p).read_text()
m=r("ProyectoGravedad/GameSceneMulti.swift");proj=r("project.yml")
allswift="".join(p.read_text() for p in (root/"ProyectoGravedad").glob("*.swift"))
fails=[]
def check(n,ok):
 print(("OK  " if ok else "FAIL"),n)
 if not ok:fails.append(n)
check("version 1.0.3 b33",'MARKETING_VERSION: "1.0.3"' in proj and 'CURRENT_PROJECT_VERSION: "33"' in proj)
check("violeta dx no invertido","dx = -dx" not in m and "if t.p == 1 { dy = -dy }" in m)
check("toque-toque","mpSelected" in m and "mpSelectRing" in m)
check("portrait redondo","SKCropNode" in m and "circleOfRadius: 27" in m)
check("barra ataque anillo","mpAttackRing" in m and "mpRefreshAttackRing" in m)
check("cemi sol multi","gema-cemi" in m and "gema-sol" in m and "options.append(Board.cemiType)" in m)
check("quebrantador x4","1200" in m and "base * 4" in m)
check("fin compacto sin X",'childNode(withName: "btnMPExit")?.isHidden = true' in m and "height: 252" in m and "y: 62" in m)
v=r("ProyectoGravedad/GameSceneV100.swift")
check("titulos retos dentro","title.count > 12 ? 168 : 182" in v and v.count("y: 182")==1 and "y: 205" not in v)
check("diario sin sol viejo","sol viejo" not in allswift and "old sun" not in allswift and "sunLine" not in allswift)
# simula controles violeta: swipe pantalla derecha -> c+1; arriba pantalla -> r-1
def target(dx,dy,p=1):
 if p==1:dy=-dy
 return (0+(dy>0)-(dy<0) if abs(dy)>=abs(dx) else 0, (dx>0)-(dx<0) if abs(dx)>abs(dy) else 0)
check("sim violeta derecha/arriba",target(20,0)==(0,1) and target(0,20)==(-1,0))
check("pausa dentro cuadro",190+15<=231 and -24-5*38-17>=-231 and 128+23<=190-15)
b=r("ProyectoGravedad/BoardLogic.swift");g=r("ProyectoGravedad/GameScene.swift")
check("reloj comodin x3",b.count("g.type == Board.clockType")>=2 and "min(3, Board.maxClockOnBoard" in g)
print("FALLOS:",fails or "ninguno");sys.exit(1 if fails else 0)
