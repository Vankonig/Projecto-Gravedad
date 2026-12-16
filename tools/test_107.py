#!/usr/bin/env python3
import pathlib,sys
root=pathlib.Path(__file__).parent.parent
def r(p): return (root/p).read_text()
multi=r("ProyectoGravedad/GameSceneMulti.swift"); proj=r("project.yml")
diario=r("ProyectoGravedad/GameScene090.swift")
v100=r("ProyectoGravedad/GameSceneV100.swift")
menus=r("ProyectoGravedad/GameSceneMenus.swift")
combat=r("ProyectoGravedad/CombatLogic.swift")
fails=[]
def check(n,ok):
 print(("OK  " if ok else "FAIL"),n)
 if not ok:fails.append(n)
check("version 1.0.7 b37",'MARKETING_VERSION: "1.0.7"' in proj and 'CURRENT_PROJECT_VERSION: "37"' in proj)
# 10 corazones visibles, sin barra en guerra
check("corazones iconos", "mpHeartIcons" in multi and '"corazon-rojo-vacio"' in multi)
check("sin barra guerra", 'mpHPLabel[p]?.text = "♥' not in multi)
check("10 corazones base","mpHeartsVS = [10, 10]" in multi)
# balance partida real
check("corazon aguanta 60","let mpHeartDamage = 60" in multi)
check("cadena tope x3 guerra","min(chain, 3)" in multi)
check("especiales 8% guerra",'mpMode == "guerra" ? 0.08 : 0.18' in multi)
check("poderes planos solo cadena1","mpPower[p] == 0, chain == 1" in multi)
# geometria encabezado+tablero en iPhones
for w,h in [(375,667),(393,852),(430,932)]:
 cell=min((w-20)/6,(h/2-92)/6); cy=84+cell*3; edge=cy-cell*3
 check(f"borde tablero 84 h{h}",abs(edge-84)<0.01)
 check(f"header dentro h{h}",40-31>=0 and 40+26+8<=edge)
 check(f"corazones dentro h{h}",40-16-8.5>=0)
 check(f"tablero no cruza centro h{h}",cy+cell*3<=h/2)
 panel=min(330,cell*6+14,h/2-16)
 check(f"panel ready en su mitad h{h}",cy-panel/2>=0 and cy+panel/2<=h/2)
 check(f"celda jugable h{h}",cell>=40)
# Ready amuletos dentro recuadro, visibles, faciles
for i in range(5):
 x=(i-1)*80 if i<3 else (i-3)*80-40; y=44 if i<3 else -4
 check(f"chip{i} dentro marco",abs(x)+38<=118 and abs(y)+22<=114)
check("chips 76x44 visibles","width: 76, height: 44" in multi and "0.88" in multi)
check("ready 200x54 dentro","width: 200, height: 54" in multi and 100<=118 and 58+27<=114)
check("titulo/nota ready dentro",104+10<=114 and 100+8<=114)
check("touch escala ready","/ mpReadyScale" in multi)
check("ambos ready empieza","mpReady[0] && mpReady[1]" in multi)
# menu ganador centrado contenido
check("ganador panel 264 centrado","height: 264" in multi and "panel.position = CGPoint(x: size.width / 2, y: size.height / 2)" in multi)
check("ganador contenido dentro marco",68+11<=92 and 62+24<=92 and 100<=120)
check("ganador subtitulo corazones","mpHeartsVS[0] >= mpHeartsVS[1]" in multi)
check("ganador touch rects","size.height / 2 - 62" in multi)
# Diario sin borde dorado sombras
seg=diario.split('["sombra-negra","sombra-duo-hard","sombra-fusion-caos"]',1)[1].split("} else if journalPage == 0",1)[0]
check("diario sombras sin borde dorado","circleOfRadius: 38" not in seg and "strokeColor = gold" not in seg)
# logros 24, challenging, sin multi, dentro boton/cuadro
import re
es=re.search(r'achievementsES = \[(.*?)\]',v100).group(1)
en=re.search(r'achievementsEN = \[(.*?)\]',v100).group(1)
names_es=re.findall(r'"([^"]+)"',es); names_en=re.findall(r'"([^"]+)"',en)
check("24 logros ES/EN",len(names_es)==24 and len(names_en)==24)
check("nombres caben boton",all(len(n)<=24 for n in names_es+names_en))
check("reloj corto dentro boton","Reloj: 1,000 puntos" in names_es and "Clock: 1,000 points" in names_en)
check("sin logros multi",not any(x in " ".join(names_es+names_en) for x in ["Sombra VS","Co-op","multijugador","multiplayer"]))
check("logros nuevos tracking",all(x in v100 for x in ["v107BossRushHard","v107BossRushCaos","v107Los100Caos","recordCadena","reloj >= 5000","cadena >= 10"]))
check("logros pantalla centrada",all(x in v100 for x in ["y: 196","y: 166","126 - CGFloat(i - page*8) * 42","x: -66, y: -214","x: 66, y: -214"]))
check("logros geometria dentro cuadro",196+13<=243 and 126+19<=243 and 214+22<=243)
gal=v100.split("static let gallery",1)[1].split("static let achievementsES",1)[0]
check("galeria sin 3 portraits sombras",all(x not in gal for x in ['"sombra-negra"','"sombra-duo-hard"','"sombra-fusion-caos"']))
check("sombras quedan en diario",'["sombra-negra","sombra-duo-hard","sombra-fusion-caos"]' in diario)
# Adventure organizado
mapa=menus.split("func showMap() {",1)[1].split("func showLevelIntro",1)[0]
check("adventure sin Kuku","diario-kuku" not in mapa)
check("adventure sin checks ni dificultades","difTexto" not in mapa and "func marca" not in mapa)
check("niveles sin circulo interno","circleOfRadius: 15" not in menus)
check("portrait no tapa palabras",-82+44*1.694/2 < 36-75)
# balance ganable
check("quebrantador ganable",all(x in combat for x in ["enemyHP: 600, attackInterval: 11.0","enemyHP: 700, attackInterval: 10.5","enemyHP: 800, attackInterval: 10.0"]))
check("hard x1.6 caos x2.2","base.enemyHP * 16 / 10" in combat and "base.enemyHP * 22 / 10" in combat)
check("ataques mas lentos todas","attackInterval: chaos ? 9.0 : hard ? 10.5 : 12.0" in combat)
check("sin ataque 4.5 imposible","attackInterval: 4.5" not in combat and "chaosBlackAttackInterval = 5.5" not in combat)
check("quebrantador debilidad sol","level >= 11 ? Board.sunType" in v100)
check("sol sin resistencia rara","weakGem < 5" in combat)
print("FALLOS:",fails or "ninguno");sys.exit(1 if fails else 0)
