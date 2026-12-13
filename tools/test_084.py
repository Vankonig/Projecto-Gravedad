#!/usr/bin/env python3
"""Pruebas de la 0.8.4 (build 16): sin placa/sombra negra detrás de
panel, botones, flechas, medallones del juego ni marco de Caona;
menú principal sin iconitos ni candado (Daily bloqueado más oscuro,
alfa 0.55, y al tocarlo suena locked-stone sin entrar); mapa
Adventure centrado dentro del recuadro sin contador de sombras ni
texto de «el jefe se reta con 10/10»; botones piedra en Free
Mode/Adventure/Daily; splash con brillo solo sobre el sol;
versión y primer nodo jugable.

Uso:  python3 tools/test_084.py

La lógica se prueba en los espejos `menu_logic_mirror.py` y
`combat_logic_mirror.py`; la tabla de textos y las constantes se
leen además del Swift real. La auditoría de la escena es
`tools/auditoria_084.py`.
"""

import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import combat_logic_mirror as C  # noqa: E402
import menu_logic_mirror as M  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
SWIFT = ROOT / "ProyectoGravedad"

_passed = 0
_failed = 0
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


def const_swift(texto, nombre, valor):
    """`static let nombre = valor` tolerando 0 frente a 0.0."""
    patron = (r"static let " + re.escape(nombre) + r" = "
              + re.escape(str(valor)).replace(r"\.0$", r"(?:\.0)?")
              + r"(?![\d.])")
    return re.search(patron, texto) is not None


menu_swift = (SWIFT / "MenuLogic.swift").read_text()
combat_swift = (SWIFT / "CombatLogic.swift").read_text()
loc_swift = (SWIFT / "Localization.swift").read_text()
scene_swift = (SWIFT / "GameScene.swift").read_text()
menus_swift = (SWIFT / "GameSceneMenus.swift").read_text()
combate_swift = (SWIFT / "GameSceneCombat.swift").read_text()

enum_block = loc_swift[loc_swift.index("enum L10nKey"):
                       loc_swift.index("enum L10n {")]
enum_keys = []
for line in enum_block.splitlines():
    line = line.strip()
    if line.startswith("case "):
        enum_keys += [k.strip() for k in line[5:].split(",")]
table = {}
for m in re.finditer(r'\.(\w+): \("((?:[^"\\]|\\.)*)", "((?:[^"\\]|\\.)*)"\)',
                     loc_swift):
    table[m.group(1)] = (m.group(2), m.group(3))

L = M.MapLayout084
frame = M.MenuPanel082.inner_frame(L.PANEL_CONTENT_HEIGHT)
W = M.MenuTextWidth082.estimated_georgia_bold_width
nombres = [table[f"enemy{i}"][j] for i in range(1, 6) for j in (0, 1)]

# --- 1. Mapa: bloque centrado dentro del marco, sin textos de sombras ------
section("1. Mapa: bloque [224,-222] centrado en ±231, sin contador ni aviso")
check("panel 510: marco interior ±231 x ±124 (como la 0.8.2/0.8.3)",
      L.PANEL_CONTENT_HEIGHT == 510
      and (frame.top, frame.bottom, frame.left, frame.right)
      == (231, -231, -124, 124))
check("título x=0, y=210, 28pt: techo 224, suelo 196, dentro del marco",
      L.TITLE_CENTER_X == 0 and L.TITLE_Y == 210
      and L.TITLE_FONT_SIZE == 28
      and L.TITLE_Y + L.TITLE_FONT_SIZE / 2 == 224
      and L.TITLE_Y - L.TITLE_FONT_SIZE / 2 == 196
      and frame.contains(0, L.TITLE_Y, 248, L.TITLE_FONT_SIZE))
check("AVENTURA/ADVENTURE caben a 28pt dentro de ±124 (estimación)",
      all(W(table["adventureTitle"][i], 28) <= 248 for i in (0, 1)),
      f"anchos: {[round(W(table['adventureTitle'][i], 28)) for i in (0, 1)]}")
check("sin contador de sombras y sin texto «boss opens» en el layout",
      L.HAS_SHADOWS_COUNTER is False and L.HAS_BOSS_NEEDS_TEXT is False
      and "hasShadowsCounter = false" in menu_swift
      and "hasBossNeedsText = false" in menu_swift)
total = L.EXPANDED_ROW_HEIGHT + 4 * L.CLOSED_ROW_HEIGHT + 4 * L.ROW_GAP
check("filas desde y=184: 184 + 4x40 + 4x3 = 356, fondo de filas -172, "
      "aire 12 bajo el título",
      (L.ROWS_TOP_Y, L.EXPANDED_ROW_HEIGHT, L.CLOSED_ROW_HEIGHT,
       L.ROW_GAP, L.ROW_WIDTH) == (184, 184, 40, 3, 248)
      and total == L.ROWS_TOTAL_HEIGHT == 356
      and L.ROWS_TOP_Y - total == L.ROWS_BOTTOM_Y == -172
      and (L.TITLE_Y - L.TITLE_FONT_SIZE / 2) - L.ROWS_TOP_Y == 12)
check("Back 160x40 a 17pt en x=0, y=-202: techo -182 (aire 10 sobre "
      "las filas), fondo -222 (aire 9 sobre el marco)",
      (L.BACK_WIDTH, L.BACK_HEIGHT, L.BACK_FONT_SIZE, L.BACK_CENTER_X,
       L.BACK_Y) == (160, 40, 17, 0, -202)
      and L.BACK_Y + L.BACK_HEIGHT / 2 == -182
      and L.ROWS_BOTTOM_Y - (L.BACK_Y + L.BACK_HEIGHT / 2) == 10
      and L.BACK_Y - L.BACK_HEIGHT / 2 == -222
      and (L.BACK_Y - L.BACK_HEIGHT / 2) - frame.bottom == 9
      and frame.contains(0, L.BACK_Y, L.BACK_WIDTH, L.BACK_HEIGHT)
      and frame.contains(0, (L.ROWS_TOP_Y + L.ROWS_BOTTOM_Y) / 2,
                         L.ROW_WIDTH, total))
check("bloque [224,-222] centrado en y=0 (centro 1) y dentro de ±231",
      (L.BLOCK_TOP_Y, L.BLOCK_BOTTOM_Y) == (224, -222)
      and L.BLOCK_TOP_Y == L.TITLE_Y + L.TITLE_FONT_SIZE / 2
      and L.BLOCK_BOTTOM_Y == L.BACK_Y - L.BACK_HEIGHT / 2
      and abs((L.BLOCK_TOP_Y + L.BLOCK_BOTTOM_Y) / 2) <= 1
      and L.BLOCK_TOP_Y <= frame.top and L.BLOCK_BOTTOM_Y >= frame.bottom)
for expandido in range(5):
    y = L.ROWS_TOP_Y
    fondos = []
    for seg in range(5):
        h = L.EXPANDED_ROW_HEIGHT if seg == expandido else L.CLOSED_ROW_HEIGHT
        fondos.append(y - h)
        y -= h + L.ROW_GAP
    check(f"expandido el tramo {expandido}: última fila fondo -172, "
          f"aire 10 sobre el Back y 59 sobre el marco",
          fondos[4] == -172
          and fondos[4] - (L.BACK_Y + L.BACK_HEIGHT / 2) == 10
          and fondos[4] - frame.bottom == 59)
check("Back/Atrás a 17pt caben en el botón de 160",
      W("Back", 17) <= 160 - 30 and W("Atrás", 17) <= 160 - 30)

# --- 2. Tramo expandido ------------------------------------------------------
section("2. Expandido (±92): cabecera simétrica, tabletas, RETAR sin solapes")
check("medallón D=36 (marco 61x54) en x=-81, y=62: conjunto "
      "-111.5..-50.5 x 35..89, aire 3 al techo de la fila",
      (L.EXPANDED_MEDALLION_D, L.EXPANDED_FRAME_WIDTH,
       L.EXPANDED_FRAME_HEIGHT, L.EXPANDED_MEDALLION_X,
       L.EXPANDED_MEDALLION_Y) == (36, 61, 54, -81, 62)
      and L.EXPANDED_MEDALLION_X - L.EXPANDED_FRAME_WIDTH / 2 == -111.5
      and L.EXPANDED_MEDALLION_X + L.EXPANDED_FRAME_WIDTH / 2 == -50.5
      and L.EXPANDED_MEDALLION_Y - L.EXPANDED_FRAME_HEIGHT / 2 == 35
      and L.EXPANDED_MEDALLION_Y + L.EXPANDED_FRAME_HEIGHT / 2 == 89
      and 92 - 89 == 3)
check("bloqueado: alfa 0.55 y candado 16 sobre el medallón D=36",
      L.EXPANDED_LOCKED_ALPHA == 0.55 and L.EXPANDED_LOCK_SIZE == 16
      and L.EXPANDED_LOCK_SIZE < L.EXPANDED_MEDALLION_D)
anchos_exp = [W(n, L.EXPANDED_NAME_FONT_SIZE) for n in nombres]
check("nombre centrado x=36.5, y=74, 16.5pt, máx 150: caja "
      "-38.5..111.5, hueco 12 al marco y dentro de ±124",
      (L.EXPANDED_NAME_CENTER_X, L.EXPANDED_NAME_Y,
       L.EXPANDED_NAME_FONT_SIZE, L.EXPANDED_NAME_MAX_WIDTH)
      == (36.5, 74, 16.5, 150)
      and L.EXPANDED_NAME_CENTER_X - L.EXPANDED_NAME_MAX_WIDTH / 2 == -38.5
      and L.EXPANDED_NAME_CENTER_X + L.EXPANDED_NAME_MAX_WIDTH / 2 == 111.5
      and -38.5 - (-50.5) == 12
      and all(L.EXPANDED_NAME_CENTER_X
              - min(a, L.EXPANDED_NAME_MAX_WIDTH) / 2 > -50.5
              and L.EXPANDED_NAME_CENTER_X
              + min(a, L.EXPANDED_NAME_MAX_WIDTH) / 2 <= 124
              for a in anchos_exp),
      f"anchos: {[round(a) for a in anchos_exp]}")
check("solo «Guabá de las Raíces» ES pasa de 150 y encoge; el resto cabe",
      [n for n, a in zip(nombres, anchos_exp)
       if a > L.EXPANDED_NAME_MAX_WIDTH] == ["Guabá de las Raíces"])
checks_exp_w = 3 * L.EXPANDED_BOSS_CHECK_SIZE + 2 * L.EXPANDED_BOSS_CHECK_GAP
check("checks del boss x=36.5, y=48, 18pt hueco 6 (conjunto 3.5..69.5 "
      "x 39..57): sin solapar marco (-50.5), nombre ni tabletas (26)",
      (L.EXPANDED_BOSS_CHECKS_CENTER_X, L.EXPANDED_BOSS_CHECKS_Y,
       L.EXPANDED_BOSS_CHECK_SIZE, L.EXPANDED_BOSS_CHECK_GAP)
      == (36.5, 48, 18, 6)
      and checks_exp_w == 66
      and L.EXPANDED_BOSS_CHECKS_CENTER_X - checks_exp_w / 2 == 3.5
      and L.EXPANDED_BOSS_CHECKS_CENTER_X + checks_exp_w / 2 == 69.5
      and L.EXPANDED_BOSS_CHECKS_Y + L.EXPANDED_BOSS_CHECK_SIZE / 2
      < L.EXPANDED_NAME_Y - L.EXPANDED_NAME_FONT_SIZE / 2
      and L.EXPANDED_BOSS_CHECKS_Y - L.EXPANDED_BOSS_CHECK_SIZE / 2 == 39)
check("cabecera simétrica: grupo -111.5..111.5 (marco a la izquierda, "
      "caja del nombre a la derecha), dentro de ±124 con aire 12.5",
      (L.HEADER_GROUP_LEFT_X, L.HEADER_GROUP_RIGHT_X) == (-111.5, 111.5)
      and L.HEADER_GROUP_LEFT_X == -L.HEADER_GROUP_RIGHT_X
      and L.HEADER_GROUP_LEFT_X - frame.left == 12.5
      and frame.right - L.HEADER_GROUP_RIGHT_X == 12.5)
check("tabletas 46x40, columnas -98/-49/0/49/98, filas y=6/-38: "
      "rejilla -121..121 x 26..-58, hueco 9 bajo el marco (35)",
      (L.TABLET_WIDTH, L.TABLET_HEIGHT) == (46, 40)
      and L.TABLET_COLUMN_XS == [-98, -49, 0, 49, 98]
      and L.TABLET_ROW_YS == [6, -38]
      and all(-124 <= x - 23 and x + 23 <= 124
              for x in L.TABLET_COLUMN_XS)
      and L.TABLET_ROW_YS[0] + 20 == 26
      and L.TABLET_ROW_YS[1] - 20 == -58
      and 35 - 26 == 9
      and L.TABLET_COLUMN_XS[1] - L.TABLET_COLUMN_XS[0]
      - L.TABLET_WIDTH == 3
      and L.TABLET_ROW_YS[0] - L.TABLET_ROW_YS[1] - L.TABLET_HEIGHT == 4)
check("dentro de la tableta: número 13pt/candado 15 en y=8, checks "
      "13pt hueco 1 en y=-11 (fila de 41 < 46), hit 46x44",
      (L.TABLET_NUMBER_FONT_SIZE, L.TABLET_NUMBER_Y, L.TABLET_LOCK_SIZE,
       L.TABLET_CHECKS_Y, L.TABLET_CHECK_SIZE, L.TABLET_CHECK_GAP,
       L.TABLET_HIT_WIDTH, L.TABLET_HIT_HEIGHT)
      == (13, 8, 15, -11, 13, 1, 46, 44)
      and 3 * L.TABLET_CHECK_SIZE + 2 * L.TABLET_CHECK_GAP == 41
      and L.TABLET_CHECKS_Y - L.TABLET_CHECK_SIZE / 2 >= -20
      and L.TABLET_CHECKS_Y + L.TABLET_CHECK_SIZE / 2
      < L.TABLET_NUMBER_Y - L.TABLET_NUMBER_FONT_SIZE / 2)
check("abajo: RETAR 228x32 a 16pt en y=-76 (techo -60, hueco 2 bajo "
      "las tabletas; fondo -92 exacto de la fila) y «Jefe liberado» "
      "en y=-76 sin tocar tabletas ni fondo",
      (L.EXPANDED_BOTTOM_Y, L.CHALLENGE_WIDTH, L.CHALLENGE_HEIGHT,
       L.CHALLENGE_FONT_SIZE, L.CHALLENGE_Y) == (-76, 228, 32, 16, -76)
      and L.CHALLENGE_Y + L.CHALLENGE_HEIGHT / 2 == -60
      and -58 - (-60) == 2
      and L.CHALLENGE_Y - L.CHALLENGE_HEIGHT / 2 == -92
      and L.EXPANDED_BOTTOM_Y + 15 / 2 < -58
      and L.EXPANDED_BOTTOM_Y - 15 / 2 > -92
      and all(W(table["bossFreed"][i], 15) <= 248 for i in (0, 1))
      # «CHALLENGE THE BOSS ›» estima ~205pt: encoge a ~0.97 sobre
      # la losa de 228, muy por encima del suelo 0.80/15pt.
      and all(M.MenuTextMinimum.horizontal_scale(
                  W(table["challengeBoss"][i], 16),
                  L.CHALLENGE_WIDTH, False, 16) is not None
              for i in (0, 1)))

# --- 3. Tramo cerrado ---------------------------------------------------------
section("3. Cerrado: grupo simétrico ±121.5, nombre y checks sin solapar")
check("medallón D=24 (marco 41x36) en x=-101, y=0, candado 16: "
      "conjunto -121.5..-80.5 x ±18 dentro de la fila de 40",
      (L.CLOSED_MEDALLION_D, L.CLOSED_FRAME_WIDTH, L.CLOSED_FRAME_HEIGHT,
       L.CLOSED_MEDALLION_X, L.CLOSED_MEDALLION_Y, L.CLOSED_LOCK_SIZE)
      == (24, 41, 36, -101, 0, 16)
      and L.CLOSED_MEDALLION_X - L.CLOSED_FRAME_WIDTH / 2 == -121.5
      and L.CLOSED_MEDALLION_X + L.CLOSED_FRAME_WIDTH / 2 == -80.5
      and L.CLOSED_FRAME_HEIGHT / 2 <= L.CLOSED_ROW_HEIGHT / 2)
anchos_cer = [W(n, L.CLOSED_NAME_FONT_SIZE) for n in nombres]
checks_cer_w = 3 * L.CLOSED_BOSS_CHECK_SIZE + 2 * L.CLOSED_BOSS_CHECK_GAP
check("nombre centrado x=-5.5, y=0, 15.5pt, máx 130: caja -70.5..59.5 "
      "(hueco 10 al marco); checks x=94.5, 16pt hueco 3 (67.5..121.5, "
      "hueco 8 al nombre)",
      (L.CLOSED_NAME_CENTER_X, L.CLOSED_NAME_Y, L.CLOSED_NAME_FONT_SIZE,
       L.CLOSED_NAME_MAX_WIDTH, L.CLOSED_BOSS_CHECKS_CENTER_X,
       L.CLOSED_BOSS_CHECKS_Y, L.CLOSED_BOSS_CHECK_SIZE,
       L.CLOSED_BOSS_CHECK_GAP) == (-5.5, 0, 15.5, 130, 94.5, 0, 16, 3)
      and L.CLOSED_NAME_CENTER_X - L.CLOSED_NAME_MAX_WIDTH / 2 == -70.5
      and L.CLOSED_NAME_CENTER_X + L.CLOSED_NAME_MAX_WIDTH / 2 == 59.5
      and -70.5 - (-80.5) == 10
      and checks_cer_w == 54
      and L.CLOSED_BOSS_CHECKS_CENTER_X - checks_cer_w / 2 == 67.5
      and L.CLOSED_BOSS_CHECKS_CENTER_X + checks_cer_w / 2 == 121.5
      and 67.5 - 59.5 == 8
      and all(L.CLOSED_NAME_CENTER_X
              + min(a, L.CLOSED_NAME_MAX_WIDTH) / 2 < 67.5
              for a in anchos_cer),
      f"anchos: {[round(a) for a in anchos_cer]}")
check("solo los dos Guabá pasan de 130 en cerrado y encogen un poco",
      [n for n, a in zip(nombres, anchos_cer)
       if a > L.CLOSED_NAME_MAX_WIDTH]
      == ["Guabá de las Raíces", "Guabá of the Roots"])
check("grupo cerrado simétrico -121.5..121.5 dentro de ±124 (aire 2.5)",
      (L.CLOSED_GROUP_LEFT_X, L.CLOSED_GROUP_RIGHT_X) == (-121.5, 121.5)
      and L.CLOSED_GROUP_LEFT_X == -L.CLOSED_GROUP_RIGHT_X
      and L.CLOSED_GROUP_LEFT_X - frame.left == 2.5
      and frame.right - L.CLOSED_GROUP_RIGHT_X == 2.5)

# --- 4. Constantes 084 sincronizadas en el Swift ------------------------------
section("4. MapLayout084/MainMenuLayout084/MenuShadow084 en el Swift real")
constantes_mapa = [
    ("panelContentHeight", "510.0"), ("titleCenterX", "0.0"),
    ("titleY", "210.0"), ("titleFontSize", "28.0"),
    ("rowsTopY", "184.0"), ("expandedRowHeight", "184.0"),
    ("closedRowHeight", "40.0"), ("rowGap", "3.0"),
    ("rowWidth", "248.0"), ("rowsTotalHeight", "356.0"),
    ("rowsBottomY", "-172.0"), ("backWidth", "160.0"),
    ("backHeight", "40.0"), ("backFontSize", "17.0"),
    ("backCenterX", "0.0"), ("backY", "-202.0"),
    ("blockTopY", "224.0"), ("blockBottomY", "-222.0"),
    ("expandedMedallionD", "36.0"), ("expandedFrameWidth", "61.0"),
    ("expandedFrameHeight", "54.0"), ("expandedMedallionX", "-81.0"),
    ("expandedMedallionY", "62.0"), ("expandedLockedAlpha", "0.55"),
    ("expandedLockSize", "16.0"), ("expandedNameCenterX", "36.5"),
    ("expandedNameY", "74.0"), ("expandedNameFontSize", "16.5"),
    ("expandedNameMaxWidth", "150.0"),
    ("expandedBossChecksCenterX", "36.5"),
    ("expandedBossChecksY", "48.0"), ("expandedBossCheckSize", "18.0"),
    ("expandedBossCheckGap", "6.0"), ("headerGroupLeftX", "-111.5"),
    ("headerGroupRightX", "111.5"), ("tabletWidth", "46.0"),
    ("tabletHeight", "40.0"), ("tabletNumberFontSize", "13.0"),
    ("tabletNumberY", "8.0"), ("tabletLockSize", "15.0"),
    ("tabletChecksY", "-11.0"), ("tabletCheckSize", "13.0"),
    ("tabletCheckGap", "1.0"), ("tabletHitWidth", "46.0"),
    ("tabletHitHeight", "44.0"), ("expandedBottomY", "-76.0"),
    ("challengeWidth", "228.0"), ("challengeHeight", "32.0"),
    ("challengeFontSize", "16.0"), ("challengeY", "-76.0"),
    ("closedMedallionD", "24.0"), ("closedFrameWidth", "41.0"),
    ("closedFrameHeight", "36.0"), ("closedMedallionX", "-101.0"),
    ("closedMedallionY", "0.0"), ("closedLockSize", "16.0"),
    ("closedNameCenterX", "-5.5"), ("closedNameY", "0.0"),
    ("closedNameFontSize", "15.5"), ("closedNameMaxWidth", "130.0"),
    ("closedBossChecksCenterX", "94.5"), ("closedBossChecksY", "0.0"),
    ("closedBossCheckSize", "16.0"), ("closedBossCheckGap", "3.0"),
    ("closedGroupLeftX", "-121.5"), ("closedGroupRightX", "121.5"),
]
faltan = [n for n, v in constantes_mapa
          if not const_swift(menu_swift, n, v)]
check("enum MapLayout084 con las 61 constantes del contrato",
      "enum MapLayout084" in menu_swift and not faltan,
      f"faltan o difieren: {faltan}")
check("tabletas en el Swift: columnas [-98,-49,0,49,98], filas [6,-38]",
      "tabletColumnXs = [-98.0, -49.0, 0.0, 49.0, 98.0]" in menu_swift
      and "tabletRowYs = [6.0, -38.0]" in menu_swift)
check("enum MainMenuLayout084: hasIcons=false, hasDailyLock=false, "
      "dailyLockedAlpha=0.55, labelShiftX=0",
      "enum MainMenuLayout084" in menu_swift
      and "hasIcons = false" in menu_swift
      and "hasDailyLock = false" in menu_swift
      and const_swift(menu_swift, "dailyLockedAlpha", "0.55")
      and const_swift(menu_swift, "labelShiftX", "0.0"))
check("enum MenuShadow084: hasBlackBacking=false",
      "enum MenuShadow084" in menu_swift
      and "hasBlackBacking = false" in menu_swift)
check("fuera del Swift makeMenuMedallion/MenuIconKind/MainMenuIcon083 "
      "(el espejo 083 se queda como histórico para test_083)",
      not any(s in sin_comentarios(scene_swift + menus_swift + menu_swift)
              for s in ["makeMenuMedallion", "MenuIconKind",
                        "MainMenuIcon083"])
      and hasattr(M, "MainMenuIcon083"))

# --- 5. Menú principal sin iconos/candado, Daily oscurecido ------------------
section("5. Menú principal: sin iconos ni candado, Daily alfa 0.55")
P = M.MainMenuLayout084
check("espejo: hasIcons=false, hasDailyLock=false, alfa 0.55, "
      "etiqueta centrada (shift 0)",
      P.HAS_ICONS is False and P.HAS_DAILY_LOCK is False
      and P.DAILY_LOCKED_ALPHA == 0.55 and P.LABEL_SHIFT_X == 0)
etiquetas = [table[k][j] for k in ("adventure", "freeMode", "bestiary",
                                   "dailyChallenge", "settings")
             for j in (0, 1)]
check("etiquetas ES/EN a 21pt centradas (shift 0) dentro de ±124",
      all(W(t, 21) / 2 <= 124 for t in etiquetas),
      f"anchos: {[round(W(t, 21)) for t in etiquetas]}")
menu = sin_comentarios(funcion(menus_swift, "func showMenu()"))
check("showMenu sin iconitos ni candado: sin makeMenuMedallion/"
      "makeLockIcon/labelShiftX de la 083",
      not any(s in menu for s in ["makeMenuMedallion", "makeLockIcon",
                                  "MainMenuIcon083", "iconCenterX"]))
check("showMenu oscurece Daily bloqueado con dailyLockedAlpha "
      "(btnDaily + canPlayNode + alpha)",
      "MainMenuLayout084.dailyLockedAlpha" in menu
      and '"btnDaily"' in menu and "canPlayNode" in menu
      and ".alpha" in menu)
handler = sin_comentarios(funcion(menus_swift, "func handleMenuButton("))
ini = handler.index('case "btnDaily":')
fin = handler.index('case "btnDiffNormal":', ini)
daily = handler[ini:fin]
check("tocar Daily bloqueado: suena locked-stone y NO entra "
      "(startCombat solo tras canPlayNode, en la rama jugable)",
      '"locked-stone"' in daily
      and daily.index("canPlayNode") < daily.index("startCombat")
      < daily.index('"locked-stone"')
      and daily.count("startCombat") == 1)

# --- 6. Sin sombra negra y botones piedra en los tres modos ------------------
section("6. Sin piedraSombra; medallones/losa/pausa/Back en piedra")
check("espejo MenuShadow084.hasBlackBacking = false",
      M.MenuShadow084.HAS_BLACK_BACKING is False)
for nombre, texto in [("GameScene.swift", scene_swift),
                      ("GameSceneMenus.swift", menus_swift)]:
    check(f"sin ningún nodo piedraSombra en {nombre} (ni en comentarios)",
          "piedraSombra" not in texto)
circulo = sin_comentarios(funcion(scene_swift, "func makeCircleButton("))
check("makeCircleButton medallón de piedra sin sombra: btnInner, "
      "disco piedra, filo de oro grueso, rombitos, hit 48x48",
      '"btnInner"' in circulo
      and "fillColor = piedra" in circulo
      and "GameButtonStyle083.goldBorderWidth" in circulo
      and "GameButtonStyle083.diamond" in circulo
      and "GameButtonStyle083.hit" in circulo
      and "piedraSombra" not in circulo)
juego = sin_comentarios(scene_swift + combate_swift)
check("btnCCW/btnCW/btnPause nacen de makeCircleButton (↺/↻/❚❚) y "
      "btnLine es losa makeButton 92x44 a 16pt",
      all(s in juego for s in [
          'makeCircleButton(name: "btnCCW", text: "↺")',
          'makeCircleButton(name: "btnCW", text: "↻")',
          'makeCircleButton(name: "btnPause", text: "❚❚")',
          'makeButton(name: "btnLine"',
          "width: 92, height: 44, fontSize: 16"]))
boton = sin_comentarios(funcion(scene_swift, "func makeButton("))
check("makeButton en piedra (textura boton-piedra o drawnSlab) sin "
      "placa negra detrás",
      ("drawnSlab(width: width, height: height" in boton
       or "buttonTexture" in boton)
      and "piedraSombra" not in boton)
pausa = sin_comentarios(funcion(menus_swift, "func showPause()"))
check("pausa en piedra: primarios y secundarios con makeButton",
      pausa.count("makeButton(") >= 2 and "piedraSombra" not in pausa)
mapa = sin_comentarios(funcion(menus_swift, "func showMap()"))
check("Back del mapa en piedra: makeButton btnHome con tx(.back) y "
      "medidas MapLayout084",
      'makeButton(' in mapa and 'name: "btnHome"' in mapa
      and "tx(.back)" in mapa
      and "MapLayout084.backWidth" in mapa
      and "MapLayout084.backY" in mapa)
check("tres modos comparten los botones piedra: Mina (Free Mode) y "
      "combate Adventure/Daily usan el mismo HUD btnCCW/btnCW/"
      "btnPause/btnLine (daily entra por startCombat con daily:)",
      "mode = .mina" in juego
      and "func startCombat(level: Int, difficulty:" in combate_swift
      and "daily: DailyChallenge?" in combate_swift
      and "startCombat(level: reto.node, difficulty: .normal, "
          "daily: reto)" in sin_comentarios(menus_swift))

# --- 7. Mapa sin textos de sombras; localización 175 --------------------------
section("7. Mapa sin sombras/boss-opens; bossNeedsShadows fuera (175 claves)")
check("showMap con MapLayout084 y sin shadowsFreedText ni "
      "bossNeedsShadows ni MapLayout083",
      "MapLayout084" in mapa
      and "shadowsFreedText" not in mapa
      and "bossNeedsShadows" not in mapa
      and "MapLayout083" not in mapa)
check("175 claves enum = tabla, sin duplicados (176 - bossNeedsShadows)",
      len(enum_keys) == len(table) == 175
      and sorted(enum_keys) == sorted(table),
      f"enum={len(enum_keys)} tabla={len(table)}")
check("bossNeedsShadows eliminada de enum, tabla y escena",
      "bossNeedsShadows" not in enum_keys
      and "bossNeedsShadows" not in table
      and "bossNeedsShadows" not in sin_comentarios(menus_swift))
check("shadowsFreedGlobal se queda solo para victoria: "
      "«Sombras liberadas: {0}/50» y shadowsFreedText fuera del mapa",
      table.get("shadowsFreedGlobal")
      == ("Sombras liberadas: {0}/50", "Shadows freed: {0}/50")
      and "shadowsFreedText" in sin_comentarios(
          funcion(menus_swift, "func showCombatVictory("))
      and "shadowsFreedText" not in mapa)
check("ningún texto «10/10» en la tabla y ningún texto vacío; "
      "los {n} coinciden entre ES y EN",
      not any("10/10" in es + en for es, en in table.values())
      and all(es.strip() and en.strip() for es, en in table.values())
      and not [k for k, (es, en) in table.items()
               if sorted(re.findall(r"\{\d+\}", es))
               != sorted(re.findall(r"\{\d+\}", en))])

# --- 8. Splash, versión, progreso, primer nodo --------------------------------
section("8. Splash brillo solo sol, versión 0.8.4/16, primer nodo jugable")
check("SplashSol.shineOnName = false en Swift y espejo SHINE_ON_NAME",
      C.SplashSol.SHINE_ON_NAME is False
      and "shineOnName = false" in combat_swift)
splash = sin_comentarios(funcion(menus_swift, "func showSplash()"))
check("showSplash sin banda del nombre y con la banda del disco",
      "nombreCentroY" not in splash
      and "elipseNombre" not in splash
      and "bandaBrillo(mascara: disco" in splash
      and splash.count("bandaBrillo(") == 2)
check("tiempos del disco intactos: brillo 0.45-1.55, total 2.70, saltable",
      C.SplashSol.SHINE_START_SECONDS == 0.45
      and C.SplashSol.SHINE_DURATION_SECONDS == 1.10
      and C.SplashSol.TOTAL_SECONDS == 2.70
      and C.SplashSol.SKIPPABLE_BY_TAP is True)
yml = (ROOT / "project.yml").read_text()
check("project.yml: 0.8.4 / build 16, bundle intacto",
      'MARKETING_VERSION: "0.8.4"' in yml
      and 'CURRENT_PROJECT_VERSION: "16"' in yml
      and "PRODUCT_BUNDLE_IDENTIFIER: com.vankonig.proyectogravedad" in yml)
check("fallback de versión en intro actualizado a 0.8.4",
      '?? "0.8.4"' in menus_swift and '?? "0.8.3"' not in menus_swift)
store = {C.GameKeys.RESET_080: True, C.GameKeys.LANGUAGE: "en",
         C.GameKeys.NODES: [1, 2, 3], "record": 777}
antes = dict(store)
check("0.8.4 no resetea: progreso e idioma se conservan",
      C.Reset080.apply_if_needed(store) is False and store == antes
      and C.LanguageStore.current(store) == "en")
p = C.GameProgress()
check("de cero: primer nodo jugable (solo el 1), tramo Juey abierto",
      p.can_play_node(1, "normal") and p.playable_nodes("normal") == [1]
      and p.next_playable_node() == 1
      and not p.segment_state(0).locked
      and p.segment_state(0).available_node == 1
      and p.segment_spawn_count(0, "normal") == 0)
check("HP jefes/sombras 0.7.2 e icono intactos",
      [C.spec(i).enemy_hp for i in range(1, 6)] == [240, 325, 410, 395, 310]
      and list(C.ShadowFight.HP_BY_SEGMENT) == [180, 240, 300, 300, 300]
      and (ROOT / "AssetsBase64" / "icon-1024.png.b64").exists())

print(f"\n{'=' * 70}")
print(f"RESULTADO: {_passed}/{_passed + _failed} casos pasan")
if _failures:
    print("FALLAN:", "; ".join(_failures))
raise SystemExit(0 if _failed == 0 else 1)
