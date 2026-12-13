#!/usr/bin/env python3
"""Pruebas de la 0.8.6 (build 18): título «Sombras»/«Shadows»
centrado dentro del recuadro en selección de dificultad y
opciones no disponibles sin candado, más oscuras (alfa 0,55)
hasta ser accesibles.

Uso:  python3 tools/test_086.py
"""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import menu_logic_mirror as M  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
SWIFT = ROOT / "ProyectoGravedad"
_passed = _failed = 0


def check(name, condition, detail=""):
    global _passed, _failed
    if condition:
        _passed += 1
        print(f"  PASA  {name}")
    else:
        _failed += 1
        print(f"  FALLA {name}" + (f"\n          {detail}" if detail else ""))


def sin_comentarios(t):
    return re.sub(r"//.*", "", t)


def funcion(t, firma):
    ini = t.index(firma)
    resto = t[ini + len(firma):]
    m = re.search(r"\n    func ", resto)
    return t[ini:ini + len(firma) + (m.start() if m else len(resto))]


menus = (SWIFT / "GameSceneMenus.swift").read_text()
menu = (SWIFT / "MenuLogic.swift").read_text()
loc = (SWIFT / "Localization.swift").read_text()
yml = (ROOT / "project.yml").read_text()
dif = sin_comentarios(funcion(menus, "func showDifficulty(level: Int)"))
L = M.DifficultyLayout086

print("\n1. Título Sombras/Shadows centrado dentro del recuadro")
check("clave shadowsTitle ES/EN cortos",
      '.shadowsTitle: ("Sombras", "Shadows")' in loc)
check("dificultad usa shadowsTitle, no el nombre largo",
      "tx(.shadowsTitle)" in dif and "shadowsOfQuebrantador" not in dif)
check("nombre largo se queda fuera de dificultad (combate/Bestiario)",
      '"Sombras del Quebrantador"' in loc)
check("título centrado x=0", L.TITLE_CENTER_X == 0.0
      and "DifficultyLayout086.titleCenterX" in dif)
check("ancho útil dentro del marco (248)", L.TITLE_MAX_WIDTH == 248.0)
# Ancho estimado Georgia-Bold 23pt: ~0,62*pt por carácter.
for texto in ("Sombras", "Shadows", "Guabá de las Raíces",
              "Guabá of the Roots", "Tangled Juey", "Sapo Concho"):
    pt = (L.TITLE_LONG_FONT_SIZE if len(texto) > L.TITLE_LONG_THRESHOLD
          else L.TITLE_FONT_SIZE)
    ancho = len(texto) * 0.62 * pt
    check(f"«{texto}» cabe en 248 a {pt:.0f} pt (~{ancho:.0f})",
          ancho <= L.TITLE_MAX_WIDTH)

print("\n2. Sin candado en opciones no disponibles, más oscuras")
check("constante sin candado", L.HAS_LOCK_ON_LOCKED_OPTION is False
      and "hasLockOnLockedOption = false" in menu)
check("showDifficulty no dibuja candado", "makeLockIcon" not in dif)
check("alfa bloqueada 0,55 como el Daily", L.LOCKED_OPTION_ALPHA == 0.55
      and "lockedOptionAlpha = 0.55" in menu)
check("alfa desbloqueada 1,0", L.UNLOCKED_OPTION_ALPHA == 1.0)
check("botón usa alfa según accesibilidad",
      "DifficultyLayout086.lockedOptionAlpha" in dif
      and "DifficultyLayout086.unlockedOptionAlpha" in dif)
check("checks se quedan en dificultad", "checksRow(node: level" in dif
      and "checkSprite(done: true" in dif)
check("tabletas del mapa conservan candado centrado",
      "makeLockIcon" in sin_comentarios(funcion(menus, "func mapShadowNode")))

print("\n3. Tocar opción oscura: golpe sordo, sin entrar")
for caso in ("btnDiffHard", "btnDiffChaos"):
    i = menus.index(f'case "{caso}":')
    bloque = menus[i:i + 700]
    check(f"{caso} bloqueado suena locked-stone",
          '"locked-stone"' in bloque and '"denied"' not in bloque)
    check(f"{caso} solo entra si canPlayNode",
          "canPlayNode(pendingLevel" in bloque)

print("\n4. Versión y reglas")
check("0.8.7 build 19", 'MARKETING_VERSION: "0.8.7"' in yml
      and 'CURRENT_PROJECT_VERSION: "19"' in yml)
check("sin reseteo nuevo", "borikenReseteo086" not in menus)

print("\n5. Pausa tableta de piedra sin círculo ni anillo")
escena = (SWIFT / "GameScene.swift").read_text()
pausa = sin_comentarios(funcion(escena, "func makePauseButton"))
P = M.PauseTablet086
check("sin círculo ni anillo", P.HAS_CIRCLE is False and P.HAS_RING is False
      and "hasCircle = false" in menu and "hasRing = false" in menu)
check("makeCircleButton ya no existe", "makeCircleButton" not in escena)
check("pausa no dibuja círculos", "circleOfRadius" not in pausa)
check("tableta rectangular 52x44 esquinas talladas",
      P.WIDTH == 52.0 and P.HEIGHT == 44.0 and P.CORNER_RADIUS == 8.0
      and "rectOf:" in pausa)
check("hit completo de la tableta (0.8.7 supersede 086)",
      "registerHit(node, width: CGFloat(PauseTablet087.width)" in pausa)
check("glifo dorado centrado (0.8.7: barras sólidas, sin fuente)",
      "PauseTablet087.barCenterX" in pausa
      and "PauseTablet087.glyphRed" in pausa)
check("btnPause usa la tableta",
      'btnPause = makePauseButton(name: "btnPause"' in escena)

print("\n6. Filo de cada dificultad en su color (sugerencia 2)")
B = M.DifficultyBorder086
check("Normal verde, Hard rojo, Caos dorado-violeta",
      (B.NORMAL_BORDER, B.HARD_BORDER, B.CHAOS_BORDER)
      == ("verde", "rojo", "dorado-violeta") and B.CHAOS_INNER_VIOLET)
check("dificultad usa losa con filo de color",
      "forceDrawnSlab: true" in dif and "accent: filoColor" in dif)
check("colores verde/rojo/dorado en el código",
      "red: 0.38, green: 0.85" in dif
      and "red: 0.92, green: 0.30" in dif
      and "filoColor = gold" in dif)
check("Caos filo violeta por dentro",
      "DifficultyBorder086.innerInset" in dif
      and "HUDPalette.cristal" in dif)
check("filo se apaga con el botón oscuro (alfa del nodo)",
      "DifficultyLayout086.lockedOptionAlpha" in dif)

print(f"\n{_passed}/{_passed + _failed} pruebas 086")
sys.exit(1 if _failed else 0)
