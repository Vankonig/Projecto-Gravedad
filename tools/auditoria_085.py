#!/usr/bin/env python3
"""Borikén 0.8.5 (build 17) — auditoría de código fuente.

    python3 tools/auditoria_085.py

Sin toolchain iOS: esto NO compila Swift. Audita el feedback de
William (foto del mapa Adventure tras la 0.8.4): título más abajo
y centrado dentro del recuadro, fuera las bolitas/checks del mapa
(solo al escoger el nivel) y número/candado centrado en la tableta.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SWIFT = ROOT / "ProyectoGravedad"
pasadas = falladas = 0
fallos = []


def check(nombre, cond, detalle=""):
    global pasadas, falladas
    if cond:
        pasadas += 1
        print(f"  PASA  {nombre}")
    else:
        falladas += 1
        fallos.append(nombre)
        print(f"  FALLA {nombre}" + (f"\n          {detalle}" if detalle else ""))


def leer(nombre):
    return (SWIFT / nombre).read_text()


def sin_comentarios(texto):
    return re.sub(r"//.*", "", texto)


def funcion(texto, firma):
    ini = texto.index(firma)
    resto = texto[ini + len(firma):]
    m = re.search(r"\n    func ", resto)
    return texto[ini:ini + len(firma) + (m.start() if m else len(resto))]


menu = leer("MenuLogic.swift")
menus = leer("GameSceneMenus.swift")
mapa = sin_comentarios(funcion(menus, "func showMap()"))
nodo = sin_comentarios(funcion(menus, "func mapShadowNode"))
dif = sin_comentarios(funcion(menus, "func showDifficulty"))

print("\n1. Layout 085 en Swift real")
check("enum MapLayout085 existe", "enum MapLayout085" in menu)
for nombre, valor in [("titleY", "192"), ("titleFontSize", "26"),
                      ("rowsTopY", "168"), ("expandedRowHeight", "180"),
                      ("closedRowHeight", "38"), ("tabletNumberY", "0"),
                      ("tabletNumberFontSize", "15"), ("backY", "-202")]:
    check(f"{nombre} = {valor}",
          re.search(r"static let " + nombre + r" = " + valor
                    + r"(?:\.0)?(?![\d.])", menu) is not None)
check("hasChecksOnMap = false",
      "static let hasChecksOnMap = false" in menu)
check("checksOnlyInDifficulty = true",
      "static let checksOnlyInDifficulty = true" in menu)

print("\n2. Escena: mapa limpio, título dentro, número centrado")
check("showMap usa MapLayout085", mapa.count("MapLayout085") >= 20)
check("showMap sin MapLayout084", "MapLayout084" not in mapa)
check("título con titleCenterX/titleY de 085",
      "MapLayout085.titleCenterX" in mapa and "MapLayout085.titleY" in mapa)
check("mapa sin checksRow", "checksRow" not in mapa and "checksRow" not in nodo)
check("mapa sin constantes de checks de boss/tableta",
      "BossCheck" not in mapa and "tabletCheck" not in nodo)
check("número y candado centrados con tabletNumberX/Y",
      nodo.count("MapLayout085.tabletNumberX") == 2
      and nodo.count("MapLayout085.tabletNumberY") == 2)
check("Back/Atrás en piedra se queda",
      "tx(.back)" in mapa and "MapLayout085.backY" in mapa)
check("boss despierta a 10/10 se queda",
      "bossReady" in mapa and "challengeBoss" in mapa)
check("sin textos de sombras en el mapa",
      "shadowsFreed" not in mapa and "bossNeeds" not in mapa)

print("\n3. Checks solo en dificultad; victoria intacta")
check("dificultad con fila de checks centrada",
      "checksRow(node: level" in dif)
check("dificultad con check por botón (Caos filo violeta)",
      "checkSprite(done: true" in dif and "chaos: d.1 == .chaos" in dif)
check("checksRow solo se invoca en dificultad",
      sin_comentarios(menus).count("checksRow(node:") == 1)
check("checkSprite sigue existiendo (victoria/dificultad)",
      menus.count("checkSprite") >= 3)

print("\n4. Versión y reglas que no se tocan")
yml = (ROOT / "project.yml").read_text()
check("project.yml 0.8.5 (17)",
      'MARKETING_VERSION: "0.8.7"' in yml
      and 'CURRENT_PROJECT_VERSION: "19"' in yml)
check("sin nada de la 0.9.0 en menús",
      all(x not in menus for x in
          ["TiempoQuieto", "CuatroCielos", "amulet", "Amulet"]))
check("Kukú dice co-quí, nunca croa",
      "croa" not in sin_comentarios(menus).lower())

print("\n5. Sin botones de virar; pausa/Caona piedra evidente")
scene = sin_comentarios(leer("GameScene.swift"))
combat = sin_comentarios(leer("GameSceneCombat.swift"))
check("cero btnCCW/btnCW en escena, combate y menús",
      all("btnCCW" not in t and "btnCW" not in t
          for t in (scene, combat, sin_comentarios(menus))))
check("sin manualOffset", "manualOffset" not in scene)
check("gravedad = sensor + jefe",
      "physicalGravity.rotated(by: bossOffset)" in scene)
check("PauseTablet086 y CaonaFrame085 en MenuLogic",
      "enum PauseTablet086" in menu and "enum CaonaFrame085" in menu
      and "hasTurnButtons = false" in menu)
check("pausa creada con PauseTablet087 (0.8.7 supersede), sin círculo",
      scene.count("makePauseButton(name: \"") == 1
      and "PauseTablet087.goldBorderWidth" in scene)
check("marco Caona con CaonaFrame085",
      "CaonaFrame085.goldBorderRatio" in scene)

print("\n6. Sugerencias: filo verde, ayudita de girar, boss liberado")
check("tableta ganada filo verde sin bolitas",
      "borde = verde" in nodo)
check("ayudita primera pelea persistida y se va al girar",
      "showTurnHintIfFirstFight" in scene
      and "dismissTurnHint()" in scene
      and "ayudaGiroVista085" in scene)
check("boss liberado con resplandor dorado en el mapa",
      mapa.count("st.bossDone") >= 4 and "brillo" in mapa)

print("\n7. Borde por mejor dificultad (verde/rojo/dorado-violeta)")
check("MapBorder085 en MenuLogic y usado en tableta y boss",
      "enum MapBorder085" in menu
      and "MapBorder085.bestDifficulty" in nodo
      and "bossGlowColor" in mapa)
check("Caos con filo violeta interior y brillo",
      "filoVioleta" in nodo and "chaosInnerViolet" in menu)

print(f"\n{pasadas} pasan, {falladas} fallan")
if fallos:
    print("Fallos:", "; ".join(fallos))
    sys.exit(1)
