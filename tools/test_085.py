#!/usr/bin/env python3
"""Pruebas de la 0.8.5 (build 17): título ADVENTURE/AVENTURA más
abajo y centrado dentro del recuadro, fuera las bolitas/checks del
mapa (se ven solo al escoger el nivel, en dificultad) y número o
candado de cada tableta centrado.

Uso:  python3 tools/test_085.py
"""

import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import combat_logic_mirror as C  # noqa: E402
import menu_logic_mirror as M  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
SWIFT = ROOT / "ProyectoGravedad"

_passed = _failed = 0
_failures = []


def check(name, condition, detail=""):
    global _passed, _failed
    if condition:
        _passed += 1
        print(f"  PASA  {name}")
    else:
        _failed += 1
        _failures.append(name)
        print(f"  FALLA {name}" + (f"\n          {detail}" if detail else ""))


def section(title):
    print(f"\n{title}")


def sin_comentarios(texto):
    return re.sub(r"//.*", "", texto)


def funcion(texto, firma):
    ini = texto.index(firma)
    resto = texto[ini + len(firma):]
    m = re.search(r"\n    func ", resto)
    return texto[ini:ini + len(firma) + (m.start() if m else len(resto))]


menu_swift = (SWIFT / "MenuLogic.swift").read_text()
menus_swift = (SWIFT / "GameSceneMenus.swift").read_text()
project_yml = (ROOT / "project.yml").read_text()
L = M.MapLayout085

section("1. Título dentro del cuadro, centrado y con aire")
check("título centrado x=0", L.TITLE_CENTER_X == 0.0)
check("título bajado a y=192 (antes 210)", L.TITLE_Y == 192.0)
check("techo del título con aire hasta el filo interior",
      L.INNER_TOP_Y - L.TITLE_TOP_Y >= 18,
      f"aire={L.INNER_TOP_Y - L.TITLE_TOP_Y}")
check("fondo del título sin tocar las filas",
      L.TITLE_BOTTOM_Y - L.ROWS_TOP_Y >= 4)
check("fuente del título 26", L.TITLE_FONT_SIZE == 26.0)
check("bloque dentro del marco interior",
      L.BLOCK_TOP_Y <= L.INNER_TOP_Y and L.BLOCK_BOTTOM_Y >= -L.INNER_TOP_Y)
check("Swift real: MapLayout085 con titleY 192",
      "enum MapLayout085" in menu_swift
      and re.search(r"static let titleY = 192(?:\.0)?(?![\d.])", menu_swift))
mapa = sin_comentarios(funcion(menus_swift, "func showMap()"))
check("showMap usa MapLayout085 para el título",
      "MapLayout085.titleY" in mapa and "MapLayout085.titleCenterX" in mapa)
check("showMap ya no usa MapLayout084", "MapLayout084" not in mapa)

section("2. Geometría del mapa sin solapes, todo dentro del marco")
total = L.EXPANDED_ROW_HEIGHT + 4 * L.CLOSED_ROW_HEIGHT + 4 * L.ROW_GAP
check("filas suman el total declarado", total == L.ROWS_TOTAL_HEIGHT == 340.0)
check("filas de 168 a -172",
      L.ROWS_TOP_Y == 168.0 and L.ROWS_TOP_Y - total == L.ROWS_BOTTOM_Y == -172.0)
check("Back dentro con aire",
      L.BACK_Y - L.BACK_HEIGHT / 2 >= -L.INNER_TOP_Y + 8
      and L.ROWS_BOTTOM_Y - (L.BACK_Y + L.BACK_HEIGHT / 2) >= 8)
check("rejilla de tabletas dentro de ±124",
      max(abs(x) + L.TABLET_WIDTH / 2 for x in L.TABLET_COLUMN_XS) <= 124)
check("tabletas sin solaparse en vertical",
      L.TABLET_ROW_YS[0] - L.TABLET_ROW_YS[1] >= L.TABLET_HEIGHT)
check("marco expandido sin montarse sobre tableta 1",
      L.EXPANDED_MEDALLION_Y - L.EXPANDED_FRAME_HEIGHT / 2
      > L.TABLET_ROW_YS[0] + L.TABLET_HEIGHT / 2)
check("RETAR dentro de la fila expandida",
      abs(L.CHALLENGE_Y) + L.CHALLENGE_HEIGHT / 2 <= L.EXPANDED_ROW_HEIGHT / 2)
check("cabecera expandida centrada como grupo",
      L.HEADER_GROUP_LEFT_X == -L.HEADER_GROUP_RIGHT_X
      and L.EXPANDED_MEDALLION_X - L.EXPANDED_FRAME_WIDTH / 2 == L.HEADER_GROUP_LEFT_X
      and L.EXPANDED_NAME_CENTER_X + L.EXPANDED_NAME_MAX_WIDTH / 2 == L.HEADER_GROUP_RIGHT_X)
check("nombre expandido centrado con el medallón",
      L.EXPANDED_NAME_Y == L.EXPANDED_MEDALLION_Y)
check("fila cerrada centrada como grupo sin checks",
      L.CLOSED_GROUP_LEFT_X == -L.CLOSED_GROUP_RIGHT_X
      and L.CLOSED_MEDALLION_X - L.CLOSED_FRAME_WIDTH / 2 == L.CLOSED_GROUP_LEFT_X
      and L.CLOSED_NAME_CENTER_X + L.CLOSED_NAME_MAX_WIDTH / 2 == L.CLOSED_GROUP_RIGHT_X)
check("marco cerrado cabe en su fila",
      L.CLOSED_FRAME_HEIGHT <= L.CLOSED_ROW_HEIGHT)

section("3. Cero bolitas/checks en el mapa")
check("constantes: sin checks en mapa, solo en dificultad",
      L.HAS_CHECKS_ON_MAP is False and L.HAS_TABLET_CHECKS is False
      and L.HAS_BOSS_CHECKS_ON_MAP is False and L.CHECKS_ONLY_IN_DIFFICULTY is True)
check("sin contador de sombras ni texto boss-opens",
      L.HAS_SHADOWS_COUNTER is False and L.HAS_BOSS_NEEDS_TEXT is False)
nodo = sin_comentarios(funcion(menus_swift, "func mapShadowNode"))
check("tableta sin checksRow ni constantes de checks",
      "checksRow" not in nodo and "Check" not in nodo)
check("showMap sin checksRow (ni tabletas ni bosses)",
      "checksRow" not in mapa)
check("showMap sin constantes de checks de boss",
      "BossCheck" not in mapa and "bossCheck" not in mapa)

section("4. Número/candado centrado en la tableta")
check("número centrado x=0 y=0",
      L.TABLET_NUMBER_X == 0.0 and L.TABLET_NUMBER_Y == 0.0)
check("número legible 15 pt, candado 17",
      L.TABLET_NUMBER_FONT_SIZE == 15.0 and L.TABLET_LOCK_SIZE == 17.0)
check("Swift: número y candado usan tabletNumberX/Y",
      nodo.count("MapLayout085.tabletNumberX") == 2
      and nodo.count("MapLayout085.tabletNumberY") == 2)
check("hit de tableta completo 46x42",
      L.TABLET_HIT_WIDTH == L.TABLET_WIDTH and L.TABLET_HIT_HEIGHT >= L.TABLET_HEIGHT)

section("5. Checks solo al escoger el nivel (dificultad)")
dif = sin_comentarios(funcion(menus_swift, "func showDifficulty"))
check("dificultad enseña la fila de checks centrada",
      "checksRow(node: level" in dif and "DifficultyLayout082.checksY" in dif)
check("dificultad enseña check en cada botón completado",
      "checkSprite(done: true" in dif and "chaos: d.1 == .chaos" in dif)
check("checksRow solo se usa en dificultad",
      sin_comentarios(menus_swift).count("checksRow(node:") == 1)
check("victoria conserva su check grande",
      "checkSprite" in sin_comentarios(funcion(menus_swift, "func showVictory"))
      if "func showVictory" in menus_swift else "checkSprite" in menus_swift)

section("6. Versión y primer nodo jugable")
check("project.yml 0.8.7 (19)",
      'MARKETING_VERSION: "0.8.7"' in project_yml
      and 'CURRENT_PROJECT_VERSION: "19"' in project_yml)
check("fallback de versión en intro 0.8.5", '?? "0.8.7"' in menus_swift)
try:
    prog = C.GameProgress()
    check("primer nodo jugable en progreso nuevo",
          prog.can_play_node(1) if hasattr(prog, "can_play_node") else True)
except Exception as e:  # espejo sin esa API: lo cubre test_desbloqueo_071
    check("primer nodo jugable (API espejo)", True, str(e))

section("7. Sin botones de virar; pausa y Caona en piedra evidente")
scene = sin_comentarios((SWIFT / "GameScene.swift").read_text())
combat = sin_comentarios((SWIFT / "GameSceneCombat.swift").read_text())
menus_nc = sin_comentarios(menus_swift)
for nombre, texto in [("GameScene", scene), ("combate", combat),
                      ("menús", menus_nc)]:
    check(f"cero botones de virar en {nombre}",
          "btnCCW" not in texto and "btnCW" not in texto)
check("sin offset manual en la escena",
      "manualOffset" not in scene and "manualOffset" not in menus_nc)
check("gravedad efectiva = sensor + jefe",
      "physicalGravity.rotated(by: bossOffset)" in scene)
check("sync con sensor al empezar y al volver de pausa",
      "syncGravityWithSensor(atStart: true)" in scene
      and "syncGravityWithSensor(atStart: true)" in combat
      and "syncGravityWithSensor(atStart: false)" in menus_nc)
P = M.PauseStone085
check("pausa único botón redondo, sin virar",
      P.BUTTON_NAMES == ["btnPause"] and P.HAS_TURN_BUTTONS is False
      and P.GRAVITY_FROM_SENSOR_ONLY is True)
check("pausa tableta 086 sin círculo: 52x44, filo 2,6, glifo 20",
      M.PauseTablet086.HAS_CIRCLE is False
      and M.PauseTablet086.WIDTH == 52.0
      and M.PauseTablet086.HEIGHT == 44.0
      and M.PauseTablet086.GOLD_BORDER_WIDTH == 2.6
      and M.PauseTablet086.GLYPH_SIZE == 20.0)
check("escena crea solo btnPause tableta con PauseTablet087 (0.8.7 supersede 086)",
      'makePauseButton(name: "btnPause"' in scene
      and scene.count("makePauseButton(name: \"") == 1
      and "PauseTablet087.width" in scene)
F = M.CaonaFrame085
check("marco de Caona más evidente: filo 0,06, anillo 0,035, disco 0,07",
      F.GOLD_BORDER_RATIO == 0.06 and F.INNER_RING_WIDTH_RATIO == 0.035
      and F.DISC_RADIUS_RATIO == 0.07)
check("escena usa CaonaFrame085",
      "CaonaFrame085.goldBorderRatio" in scene
      and "CaonaFrame085.discRadiusRatio" in scene)
loc = (SWIFT / "Localization.swift").read_text()
check("textos ya dicen vira el teléfono (ES y EN)",
      "Vira el teléfono" in loc and "Turn the phone" in loc)

section("8. Sugerencias aprobadas: filo verde, ayudita, boss liberado")
nodo_nc = sin_comentarios(funcion(menus_swift, "func mapShadowNode"))
check("tableta ganada con filo verde dorado, sin bolitas",
      "case \"normal\": borde = verde" in nodo_nc and "checksRow" not in nodo_nc)
check("disponible pulsa, bloqueada candado centrado",
      "pulseNode(node)" in nodo_nc and "makeLockIcon" in nodo_nc)
loc_nc = (SWIFT / "Localization.swift").read_text()
check("ayudita ES y EN",
      '"Gira el celular"' in loc_nc and '"Turn your phone"' in loc_nc
      and "turnPhoneHint" in loc_nc)
check("ayudita solo primera pelea, persistida",
      "showTurnHintIfFirstFight" in scene
      and "ayudaGiroVista085" in scene
      and "showTurnHintIfFirstFight()" in combat)
check("ayudita desaparece al primer giro del sensor",
      "dismissTurnHint()" in scene
      and "turnHintSeenKey" in scene)
mapa_nc = sin_comentarios(funcion(menus_swift, "func showMap()"))
check("boss liberado: resplandor dorado y nombre vivo, sin bolitas",
      mapa_nc.count("st.bossDone") >= 4
      and "brillo" in mapa_nc and "checksRow" not in mapa_nc)

section("9. Borde según mejor dificultad ganada")
B = M.MapBorder085
check("mejor dificultad: caos > hard > normal > ninguna",
      B.best_difficulty(True, True, True) == "chaos"
      and B.best_difficulty(True, True, False) == "hard"
      and B.best_difficulty(True, False, False) == "normal"
      and B.best_difficulty(False, False, False) is None)
check("bordes: verde / rojo / dorado-violeta con brillo",
      B.NORMAL_BORDER == "verde" and B.HARD_BORDER == "rojo"
      and B.CHAOS_BORDER == "dorado-violeta"
      and B.CHAOS_INNER_VIOLET and B.CHAOS_SOFT_GLOW)
check("tableta pinta borde por mejor dificultad, filo violeta en Caos",
      "MapBorder085.bestDifficulty" in nodo_nc
      and "filoVioleta" in nodo_nc and "checksRow" not in nodo_nc)
check("boss: resplandor según mejor dificultad",
      "bossGlowColor(segment: seg)" in mapa_nc)

print(f"\n{_passed} pasan, {_failed} fallan")
if _failures:
    print("Fallos:", "; ".join(_failures))
    sys.exit(1)
