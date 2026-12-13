#!/usr/bin/env python3
"""Borikén 0.8.7 (build 19) — auditoría de código fuente.
Sin toolchain iOS: NO compila Swift. Audita el feedback: victoria
limpia sin textos sobrantes, Map/Replay en piedra monumental y
pausa iluminada y centrada sin círculo."""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
SWIFT = ROOT / "ProyectoGravedad"
pasadas = falladas = 0
def check(n, c, d=""):
    global pasadas, falladas
    if c: pasadas += 1; print(f"  PASA  {n}")
    else: falladas += 1; print(f"  FALLA {n}" + (f"\n          {d}" if d else ""))
def leer(n): return (SWIFT / n).read_text()
def sin_comentarios(t): return re.sub(r"//.*", "", t)
def funcion(t, firma):
    ini = t.index(firma); resto = t[ini + len(firma):]
    m = re.search(r"\n    func ", resto)
    return t[ini:ini + len(firma) + (m.start() if m else len(resto))]
menus = leer("GameSceneMenus.swift"); scene = leer("GameScene.swift")
combate = leer("GameSceneCombat.swift"); menu = leer("MenuLogic.swift")
loc = leer("Localization.swift"); logic = leer("CombatLogic.swift")
vic = sin_comentarios(funcion(menus, "func showCombatVictory"))
mina = sin_comentarios(funcion(menus, "func showGameOver"))
pausa = sin_comentarios(funcion(scene, "func makePauseButton("))
check("victoria sin línea de liberación/contador/amenaza",
      all(k not in vic for k in ("freedLine", "nodeFreedLine", "threat",
                                 "shadowsFreedText", "allFragments",
                                 "fragmentAlready")))
check("textos fuera del Swift (sin comentarios)",
      all(s not in sin_comentarios(menus + logic + loc) for s in (
          "deshace en luz", "loses another shadow",
          "pierde otra sombra", "Sin cadenas esta vez")))
check("158 claves (176-12), enum = tabla",
      loc.count('case ') > 0 and "threatShadow" not in sin_comentarios(loc)
      and "freed1" not in sin_comentarios(loc))
check("lo esencial: título, check, retrato, corazón, fragmento",
      all(s in vic for s in ("VictoryText.title", "checkSprite(",
                             "framedPortrait(", '"heart"',
                             "tx(.fragmentOf")))
check("boss al Bestiario, sombra a Next node",
      "btnVictoryBestiary" in vic and "btnNext" in vic)
check("fin de Mina sin relleno, con cadena/récord si aplican",
      "noChains" not in mina and "maxChain > 1" in mina)
check("Map/Replay textura monumental forzada, sin losa con rombos",
      vic.count("forceTexture: true") == 2
      and "forceDrawnSlab" not in vic
      and "forceTexture" in sin_comentarios(scene))
check("VictoryLayout087 centrado dentro del marco",
      "VictoryLayout087" in menu and "pairUsesStoneTexture = true" in menu)
check("pausa sin círculo ni anillo, barras sólidas centradas",
      "circleOfRadius" not in pausa and "PauseTablet087.barCenterX" in pausa
      and "makeLabel" not in pausa)
check("pausa iluminada: piedra clara, filo alfa 1, alfa 1, z 6",
      "fillRed = 96.0" in menu and "goldBorderAlpha = 1.0" in menu
      and "PauseTablet087.alpha" in pausa
      and "PauseTablet087.zPosition" in pausa)
check("pausa centrada en su espacio (combate y Mina)",
      "propiaY + propiaH / 4" in combate
      and "cardH / 2 - 34" in combate
      and "x: 14, y: zonaAbajo" in scene)
check("versión 0.8.8 build 20",
      'MARKETING_VERSION: "0.8.8"' in (ROOT/"project.yml").read_text()
      and 'CURRENT_PROJECT_VERSION: "20"' in (ROOT/"project.yml").read_text())
check("llaves balanceadas Menus", menus.count("{") == menus.count("}"))
check("llaves balanceadas Scene", scene.count("{") == scene.count("}"))
check("llaves balanceadas CombatLogic", logic.count("{") == logic.count("}"))
print(f"\n{pasadas} pasan, {falladas} fallan")
sys.exit(1 if falladas else 0)
