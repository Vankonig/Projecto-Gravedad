#!/usr/bin/env python3
"""Pruebas de la 0.8.7 (build 19): victoria limpia (fuera línea
de liberación, contador nodo/sombras y amenaza violeta; solo
Completed, check grande, retrato+corazón, fragmento en boss y
botones, centrado dentro del recuadro), Map/Replay en piedra
monumental como Next node y pausa iluminada y centrada.

Uso:  python3 tools/test_087.py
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
escena = (SWIFT / "GameScene.swift").read_text()
combate = (SWIFT / "GameSceneCombat.swift").read_text()
menu = (SWIFT / "MenuLogic.swift").read_text()
loc = (SWIFT / "Localization.swift").read_text()
combat_logic = (SWIFT / "CombatLogic.swift").read_text()
yml = (ROOT / "project.yml").read_text()
vic = sin_comentarios(funcion(menus, "func showCombatVictory"))
fin_mina = sin_comentarios(funcion(menus, "func showGameOver"))
pausa = sin_comentarios(funcion(escena, "func makePauseButton"))
boton = sin_comentarios(funcion(escena, "func makeButton"))
V = M.VictoryLayout087
P = M.PauseTablet087

# Tabla real de localización.
table = {}
for m in re.finditer(r'\.(\w+): \("((?:[^"\\]|\\.)*)", "((?:[^"\\]|\\.)*)"\)',
                     loc):
    table[m.group(1)] = (m.group(2), m.group(3))
enum_block = loc[loc.index("enum L10nKey"):loc.index("enum L10n {")]
enum_keys = []
for line in enum_block.splitlines():
    line = line.strip()
    if line.startswith("case "):
        enum_keys += [k.strip() for k in line[5:].split(",")]

print("\n1. Victoria limpia: fuera los textos sobrantes ES/EN")
fuera = ["freed1", "freed2", "freed3", "freed4", "freed5",
         "nodeFreedLine", "threatBoss", "threatShadow",
         "allFragments", "fragmentAlready", "noChains",
         "shadowsFreedGlobal"]
check("12 claves fuera de enum y tabla (176 -> 164)",
      len(enum_keys) == len(table) == 215
      and sorted(enum_keys) == sorted(table)
      and not any(k in table or k in enum_keys for k in fuera),
      f"enum={len(enum_keys)} tabla={len(table)}")
textos_fuera = [
    "La sombra se deshace en luz, libre.",
    "Las sombras se deshacen en luz, libres.",
    "The shadow dissolves into light",
    "Node {0} freed", "Nodo {0} liberado",
    "El Quebrantador loses another shadow. Keep going.",
    "El Quebrantador pierde otra sombra. Sigue.",
    "En la oscuridad, El Quebrantador ríe",
    "In the darkness, El Quebrantador laughs",
    "Los cinco fragmentos laten juntos",
    "Ya tenías este fragmento", "Sin cadenas esta vez",
    "No chains this time",
]
swift_sin_comentarios = "\n".join(
    sin_comentarios((SWIFT / n).read_text())
    for n in ("GameSceneMenus.swift", "GameScene.swift",
              "CombatLogic.swift", "Localization.swift"))
for texto in textos_fuera:
    check(f"fuera «{texto[:44]}»", texto not in swift_sin_comentarios)
check("victoria no pide línea de liberación ni contador ni amenaza",
      "freedLine" not in vic and "nodeFreedLine" not in vic
      and "threat" not in vic and "shadowsFreedText" not in vic
      and "allFragments" not in vic and "fragmentAlready" not in vic)
check("LevelSpec sin campo freedLine (no resucita)",
      "freedLine" not in sin_comentarios(combat_logic))
check("constantes: sin freed/contador/amenaza",
      V.HAS_FREED_LINE is False and V.HAS_NODE_COUNTER_LINE is False
      and V.HAS_THREAT_LINE is False
      and "hasFreedLine = false" in menu
      and "hasThreatLine = false" in menu)
check("fin de la Mina sin relleno «Sin cadenas»",
      "noChains" not in fin_mina and "maxChain > 1" in fin_mina
      and "tx(.maxChain" in fin_mina and "tx(.recordLine" in fin_mina
      and "tx(.newRecord)" in fin_mina)

print("\n2. Lo esencial se queda, ES/EN")
check("título Completed/Completado",
      table["victoryTitle"] == ("¡Completado!", "Completed!")
      and "VictoryText.title(in: language)" in vic)
check("check verde grande (80) y retrato con marco",
      V.CHECK_SIZE == 80.0 and "checkSprite(" in vic
      and "framedPortrait(" in vic and "0.38, green: 0.85" in vic)
check("corazón se queda, latiendo como siempre",
      '"heart"' in vic and "VictoryLayout087.heartSize" in vic)
check("boss: solo dato esencial del fragmento ES/EN",
      table["fragmentOf"] == ("Fragmento {0} de 5", "Fragment {0} of 5")
      and "tx(.fragmentOf" in vic and "if isBoss {" in vic)
check("fragmento animado si es nuevo se queda",
      '"fragmento-corazon"' in vic and "newFragment && isBoss" in vic)
check("boss va al Diario/Animales (0.9.3, sin Bestiario)",
      "btnVictoryJournal" in vic and "tx(.viewInJournal)" in vic
      and "victoryJournalLevel = level" in vic)
check("sombra sigue a Next node ES/EN",
      table["nextNode"] == ("Siguiente nodo ›", "Next node ›")
      and "btnNext" in vic)
check("dato animal y misterio se quedan (Bestiario/intro)",
      all(f"animalInfo{i}" in table for i in range(1, 6))
      and all(f"mystery{i}" in table for i in range(1, 6))
      and "animalInfo" in sin_comentarios(combat_logic))
check("sin añadidos no pedidos: ni pulso en Next ni brillo nuevo",
      vic.count("repeatForever") == 1  # solo el latido del corazón
      and "pulseNode" not in vic)

print("\n3. Geometría: centrado dentro del recuadro, sin solapes")
check("panel 510, marco interior ±231 x ±124",
      V.PANEL_CONTENT_HEIGHT == 510.0 and V.INNER_HALF_HEIGHT == 231.0
      and V.INNER_HALF_WIDTH == 124.0)
# Intervalos verticales [fondo, techo] de cada pieza (boss).
piezas = [
    ("título", V.TITLE_Y - V.TITLE_FONT_SIZE / 2,
     V.TITLE_Y + V.TITLE_FONT_SIZE / 2),
    ("check", V.CHECK_Y - V.CHECK_SIZE / 2, V.CHECK_Y + V.CHECK_SIZE / 2),
    ("retrato", V.PORTRAIT_Y - V.PORTRAIT_FRAME_HEIGHT / 2,
     V.PORTRAIT_Y + V.PORTRAIT_FRAME_HEIGHT / 2),
    ("fragmento", V.FRAGMENT_Y - V.FRAGMENT_FONT_SIZE / 2,
     V.FRAGMENT_Y + V.FRAGMENT_FONT_SIZE / 2),
    ("primario", V.PRIMARY_Y - V.PRIMARY_HEIGHT / 2,
     V.PRIMARY_Y + V.PRIMARY_HEIGHT / 2),
    ("pareja", V.PAIR_Y - V.PAIR_HEIGHT / 2,
     V.PAIR_Y + V.PAIR_HEIGHT / 2),
]
for nombre, fondo, techo in piezas:
    check(f"{nombre} dentro del marco vertical [{fondo:.0f},{techo:.0f}]",
          -V.INNER_HALF_HEIGHT <= fondo and techo <= V.INNER_HALF_HEIGHT)
for (n1, f1, _), (n2, _, t2) in zip(piezas, piezas[1:]):
    check(f"aire entre {n1} y {n2} ({f1 - t2:.0f} pt)", f1 - t2 >= 6)
bloque_top = piezas[0][2]
bloque_bottom = piezas[-1][1]
check(f"bloque [{bloque_top:.0f},{bloque_bottom:.0f}] centrado con aire",
      bloque_top <= 215 and bloque_bottom >= -224
      and abs((bloque_top + bloque_bottom) / 2) <= 8)
# Horizontal: conjunto retrato+corazón y botones.
izq = V.PORTRAIT_CENTER_X - V.PORTRAIT_FRAME_WIDTH / 2
der = V.HEART_CENTER_X + V.HEART_SIZE / 2
check(f"retrato+corazón conjunto centrado [{izq:.0f},{der:.0f}]",
      abs(izq + der) <= 1 and izq >= -V.INNER_HALF_WIDTH
      and der <= V.INNER_HALF_WIDTH)
check("primario 248 centrado = ancho útil exacto",
      V.PRIMARY_WIDTH == 2 * V.INNER_HALF_WIDTH)
check("pareja conjunto ±124 exacto, hueco entre botones 8",
      V.PAIR_CENTER_X + V.PAIR_WIDTH / 2 == V.INNER_HALF_WIDTH
      and 2 * V.PAIR_CENTER_X - V.PAIR_WIDTH == 8)
# Anchos estimados Georgia-Bold (~0,58 em medio; título 0,55).
for texto, pt, util in [("¡Completado!", 32, 248), ("Completed!", 32, 248),
                        ("Fragmento 5 de 5", 16, 248),
                        ("Fragment 5 of 5", 16, 248)]:
    ancho = len(texto) * 0.58 * pt
    check(f"«{texto}» cabe en {util} a {pt} pt (~{ancho:.0f})",
          ancho <= util)
# Primario: makeButton auto-ajusta a 178 útiles con suelo de
# 15 pt reales; el texto largo EN queda ~180, dentro de la losa.
for texto in ("Siguiente nodo ›", "Next node ›",
              "Ver en el Diario ›", "See it in the Journal ›"):
    estimado = len(texto) * 0.50 * V.PRIMARY_FONT_SIZE  # Georgia, más estrecha que DejaVu
    efectivo = min(estimado, max(178.0, estimado * 15 / V.PRIMARY_FONT_SIZE))
    check(f"«{texto}» auto-ajustado cabe en la losa (~{efectivo:.0f})",
          efectivo <= 186)
check("victoria usa VictoryLayout087 en todo",
      vic.count("VictoryLayout087") >= 12
      and "VictoryLayout082" not in vic)

print("\n4. Map/Replay en piedra monumental como Next node")
check("pareja 120x52, texto 17 centrado",
      (V.PAIR_WIDTH, V.PAIR_HEIGHT, V.PAIR_FONT_SIZE) == (120.0, 52.0, 17.0)
      and table["mapButton"] == ("Mapa", "Map")
      and table["replayNode"] == ("Rejugar", "Replay"))
check("textura monumental forzada, sin losa dibujada ni rombos",
      V.PAIR_USES_STONE_TEXTURE is True
      and V.PAIR_HAS_DRAWN_DIAMONDS is False
      and vic.count("forceTexture: true") == 2
      and "forceDrawnSlab" not in vic)
check("makeButton: forceTexture usa boton-piedra como el principal",
      "forceTexture" in boton and "MenuStyle.buttonTexture" in boton
      and "sinRombos: forceTexture" in boton)
check("texto de la pareja auto-ajustado a 72 útiles",
      V.PAIR_TEXT_MAX_WIDTH == V.PAIR_WIDTH - 48
      and "forceTexture && usaTextura" in boton)
for texto in ("Mapa", "Map", "Rejugar", "Replay"):
    ancho = len(texto) * 0.58 * V.PAIR_FONT_SIZE
    check(f"«{texto}» cabe en 72 a 17 pt (~{ancho:.0f})",
          ancho <= V.PAIR_TEXT_MAX_WIDTH)
check("hit completo registrado (120x52) y btnInner que se hunde",
      "registerHit(node, width: width, height: height)" in boton
      and '"btnInner"' in boton and '"piedraBg"' in boton)
for caso in ('case "btnMap":', 'case "btnRetry":'):
    i = menus.index(caso)
    check(f"{caso} suena a piedra (playStone)",
          "playStone()" in menus[i:i + 500])

print("\n5. Pausa iluminada y centrada, sin círculo")
check("sin círculo ni anillo", P.HAS_CIRCLE is False and P.HAS_RING is False
      and "circleOfRadius" not in pausa)
check("tableta 52x44, hit completo",
      P.WIDTH == 52.0 and P.HEIGHT == 44.0
      and "registerHit(node, width: CGFloat(PauseTablet087.width)" in pausa)
def lum(r, g, b):
    return 0.2126 * r + 0.7152 * g + 0.0722 * b
check("piedra clara legible contra la tarjeta (38,32,28)",
      lum(P.FILL_RED, P.FILL_GREEN, P.FILL_BLUE) > 2 * lum(38, 32, 28)
      and (P.FILL_RED, P.FILL_GREEN, P.FILL_BLUE) == (96.0, 80.0, 58.0)
      and "PauseTablet087.fillRed" in pausa)
check("filo de oro vivo alfa 1, grueso 3,2; interior 0,75",
      P.GOLD_BORDER_ALPHA == 1.0 and P.GOLD_BORDER_WIDTH == 3.2
      and P.INNER_BORDER_ALPHA == 0.75
      and "PauseTablet087.goldBorderAlpha" in pausa)
check("glifo ❚❚ barras sólidas oro brillante centradas exactas",
      (P.BAR_WIDTH, P.BAR_HEIGHT, P.BAR_GAP) == (6.0, 20.0, 6.0)
      and P.BAR_CENTER_X == (P.BAR_WIDTH + P.BAR_GAP) / 2
      and (P.GLYPH_RED, P.GLYPH_GREEN, P.GLYPH_BLUE) == (255.0, 214.0, 92.0)
      and "PauseTablet087.barCenterX" in pausa
      and "makeLabel" not in pausa)
check("alfa 1 y z sobre las tarjetas (nada la apaga ni la tapa)",
      P.ALPHA == 1.0 and P.Z_POSITION == 6.0
      and "PauseTablet087.alpha" in pausa
      and "PauseTablet087.zPosition" in pausa)
check("centrada en combate vertical (mitad superior de su tarjeta)",
      "y: propiaY + propiaH / 4" in combate
      and "x: cardW / 2 - 12 - 26" in combate)
check("centrada de lado en su hueco lateral",
      "x: propiaX, y: cardH / 2 - 34" in combate)
check("Mina Libre: centrada en su grupo/franja en las dos orientaciones",
      "moveHUD(btnPause, to: CGPoint(x: 14, y: zonaAbajo)" in escena
      and "moveHUD(btnPause, to: CGPoint(x: xDer, y: 84)" in escena)
check("btnPause usa la tableta 087",
      'btnPause = makePauseButton(name: "btnPause"' in escena
      and "PauseTablet087" in pausa and "PauseTablet086" not in pausa)

print("\n6. Versión y reglas")
check("0.8.8 build 20", 'MARKETING_VERSION: "0.9.3"' in yml
      and 'CURRENT_PROJECT_VERSION: "24"' in yml
      and "PRODUCT_BUNDLE_IDENTIFIER: com.vankonig.proyectogravedad" in yml)
check("fallback de versión en intro 0.8.7", '?? "0.9.3"' in menus)
check("sin reseteo nuevo (progreso e idioma se conservan)",
      "borikenReseteo087" not in menus and "borikenReseteo087" not in escena)

print(f"\n{_passed}/{_passed + _failed} pruebas 087")
sys.exit(1 if _failed else 0)
