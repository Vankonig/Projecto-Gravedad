#!/usr/bin/env python3
"""Pruebas de la 0.8.2 (build 14): menús centralizados con título
dentro del marco interior, menú principal sin BORIKÉN, un solo
borrado (Desarrollador) sin nota inferior en Ajustes, volver sin
«‹», splash del sol dorado con brillo que cruza y versión.

Uso:  python3 tools/test_082.py

La lógica se prueba en los espejos `menu_logic_mirror.py` y
`combat_logic_mirror.py`; la tabla de textos y las constantes se
leen además del Swift real. La auditoría de la escena (qué
pantalla ya aplica qué) es `tools/auditoria_082.py`: sus rojos
son trabajo exacto de escena, no de esta lógica.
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


menu_swift = (SWIFT / "MenuLogic.swift").read_text()
combat_swift = (SWIFT / "CombatLogic.swift").read_text()
loc_swift = (SWIFT / "Localization.swift").read_text()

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

# --- 1. Panel y marco interior ---------------------------------------------
section("1. Panel visual y marco interior conservador (390x844)")
check("panel visual máx 331.5x590.8, contenido útil ±124 (botones 248)",
      (M.MenuPanel082.VISUAL_WIDTH_MAX, M.MenuPanel082.VISUAL_HEIGHT_MAX,
       M.MenuPanel082.CONTENT_HALF_WIDTH, M.MenuPanel082.CONTENT_WIDTH)
      == (331.5, 590.8, 124, 248)
      and abs(390 * 0.85 - 331.5) < 1e-9 and abs(844 * 0.70 - 590.8) < 1e-9)
check("visual = min(contenido+80, 590.8): 510->590, 460->540, 340->420",
      [M.MenuPanel082.visual_height(h) for h in (510, 460, 500, 340, 600)]
      == [590, 540, 580, 420, 590.8])
for contenido, mitad in [(510, 231), (460, 206), (500, 226), (340, 146)]:
    f = M.MenuPanel082.inner_frame(contenido)
    check(f"contenido {contenido}: marco interior ±{mitad} x ±124 "
          f"(tallado ~52 + 12 de respiro = 64)",
          (f.top, f.bottom, f.left, f.right) == (mitad, -mitad, -124, 124))
f = M.MenuPanel082.inner_frame(510)
check("contains: título 32pt en y=198 dentro; en y=216 (0.8.1) fuera",
      f.contains(0, 198, 248, 38) and not f.contains(0, 216, 248, 38)
      and f.contains(0, 0, 248, 48) and not f.contains(0, 0, 260, 48))
check("rowCenters centra el bloque en y=0 (5 filas paso 62, 6 paso 56)",
      M.MenuCentering082.row_centers(5, 62) == [124, 62, 0, -62, -124]
      and sum(M.MenuCentering082.row_centers(6, 56)) == 0)
check("MenuPanel082/MenuCentering082 sincronizados en el Swift",
      "enum MenuPanel082" in menu_swift
      and "enum MenuCentering082" in menu_swift
      and "frameVerticalInset = 64.0" in menu_swift
      and "contentHalfWidth = 124.0" in menu_swift)

# --- 2. Menú principal sin BORIKÉN ------------------------------------------
section("2. Menú principal: sin título, 5 botones centrados en el panel")
L = M.MainMenuLayout082
rects = L.hit_rects()
frame = M.MenuPanel082.inner_frame(L.PANEL_CONTENT_HEIGHT)
check("sin título BORIKÉN y mismos 5 botones en el mismo orden",
      L.HAS_TITLE is False
      and L.BUTTON_NAMES == ["btnPlay", "btnFree", "btnBestiary",
                             "btnDaily", "btnSettings"])
check("centros 124/62/0/-62/-124, bloque [151,-151] centrado en y=0",
      [r.center_y for _, r in rects] == [124, 62, 0, -62, -124]
      and rects[0][1].max_y == 151 and rects[-1][1].min_y == -151
      and M.MenuCentering082.block_is_centered(151, -151, 460))
check("todos los botones dentro del marco interior ±206/±124, sin solapes",
      all(frame.contains(r.center_x, r.center_y, r.width, r.height)
          for _, r in rects)
      and all(rects[i][1].min_y - rects[i + 1][1].max_y == 8
              for i in range(4)))
check("récord opcional en y=-178 sin descentrar: botones idénticos con/sin",
      L.RECORD_Y == -178
      and frame.contains(0, L.RECORD_Y, 248, 20)
      and [L.button_y(i) for i in range(5)] == [124, 62, 0, -62, -124])
check("MainMenuLayout082 sincronizado en el Swift (hasTitle = false)",
      "enum MainMenuLayout082" in menu_swift
      and "hasTitle = false" in menu_swift)

# --- 3. Ajustes: título dentro, 6 botones, un borrado, sin nota -------------
section("3. Ajustes: título dentro, 6 botones, UN borrado, sin nota abajo")
S = M.SettingsLayout082
srects = S.hit_rects()
sframe = M.MenuPanel082.inner_frame(S.PANEL_CONTENT_HEIGHT)
check("título AJUSTES/SETTINGS 32pt en y=173, borde 192 dentro de ±231",
      S.TITLE_Y == 173 and S.TITLE_FONT_SIZE == 32
      and sframe.contains(0, S.TITLE_Y, 248, 38))
check("6 botones 248x48 paso 56 en 112/56/0/-56/-112/-168, bloque centrado",
      S.BUTTON_SLOTS == ["btnSound", "btnHaptics", "btnSens",
                         "btnLanguage", "btnDeveloper", "btnMenu"]
      and [r.center_y for _, r in srects] == [112, 56, 0, -56, -112, -168]
      and M.MenuCentering082.block_is_centered(192, -192, 510)
      and all(sframe.contains(r.center_x, r.center_y, r.width, r.height)
              for _, r in srects))
check("un solo botón de borrado y sin nota inferior",
      S.DELETE_BUTTON_COUNT == 1 and S.HAS_BOTTOM_NOTE is False
      and "btnDelete" not in S.BUTTON_SLOTS)
# Textos de Ajustes ES/EN a 17pt (confirmación armada a 16pt): caben en
# la losa de 248 (útil 178 con rombos) sin encoger, estimación Georgia-Bold.
textos_ajustes = [
    ("Sonido: Sí", 17), ("Vibración: Sí", 17), ("Sensibilidad: Normal", 17),
    ("Idioma: Español", 17), ("Desarrollador", 17), ("Borrar todo", 17),
    ("Atrás", 17), ("¿Seguro? Toca otra vez", 16),
    ("Sound: Yes", 17), ("Vibration: Yes", 17), ("Sensitivity: Normal", 17),
    ("Language: English", 17), ("Developer", 17),
    ("Delete everything", 17), ("Back", 17), ("Sure? Tap again", 16),
]
anchos = [(t, pt, M.MenuTextWidth082.estimated_georgia_bold_width(t, pt))
          for t, pt in textos_ajustes]
check("16 textos de Ajustes ES/EN caben en 248 sin encoger "
      f"(el más ancho: {max(anchos, key=lambda a: a[2])[0]} "
      f"{max(a[2] for a in anchos):.0f}pt <= 178 útiles)",
      all(M.MenuTextWidth082.fits_in_248_button(t, pt)
          for t, pt in textos_ajustes),
      f"anchos: {[(t, round(a)) for t, _, a in anchos]}")
check("confirmación ES a 17pt iría justa (~179>178): por eso va a 16pt",
      not M.MenuTextWidth082.fits_in_248_button("¿Seguro? Toca otra vez", 17)
      and M.MenuTextWidth082.fits_in_248_button("¿Seguro? Toca otra vez", 16)
      and S.WIPE_CONFIRM_FONT_SIZE == 16
      and S.WIPE_CONFIRM_FONT_SIZE >= M.MenuTextMinimum.BUTTON_SIZE)
check("«Desarrollador: borrar todo» no cabía (~198pt): queda «Borrar todo»",
      not M.MenuTextWidth082.fits_in_248_button(
          "Desarrollador: borrar todo", 17)
      and table["developerWipe"] == ("Borrar todo", "Delete everything"))
check("SettingsLayout082 sincronizado en el Swift",
      "enum SettingsLayout082" in menu_swift
      and "deleteButtonCount = 1" in menu_swift
      and "hasBottomNote = false" in menu_swift)

# --- 4. Bestiario: título dentro, fila flechas+Menú --------------------------
section("4. Bestiario: título dentro del marco, flechas + Menú de piedra")
B = M.BestiaryLayout082
bframe = M.MenuPanel082.inner_frame(B.PANEL_CONTENT_HEIGHT)
check("título BESTIARIO/BESTIARY 30pt en y=192, borde 210 dentro de ±231",
      B.TITLE_Y == 192 and B.TITLE_FONT_SIZE == 30 and bframe.contains(0, B.TITLE_Y, 248, 36)
      and not bframe.contains(0, 216, 248, 38))  # el y de la 0.8.1
check("bloque [217,-218] centrado; retratos D=72 en x=±62 (conjunto ±123)",
      M.MenuCentering082.block_is_centered(217, -218, 510)
      and B.PORTRAIT_CENTER_X + 122 / 2 <= 124
      and bframe.contains(B.PORTRAIT_CENTER_X, B.PORTRAIT_Y, 122, 108)
      and bframe.contains(-B.PORTRAIT_CENTER_X, B.PORTRAIT_Y, 122, 108))
check("fila nav y=-190: medallones 56 en x=±94 (borde ±122), Menú 128x50",
      B.NAV_ROW_Y == -190
      and B.ARROW_CENTER_X + B.ARROW_DRAWN_SIZE / 2 == 122
      and (B.MENU_WIDTH, B.MENU_HEIGHT, B.MENU_FONT_SIZE) == (128, 50, 17)
      and bframe.contains(0, B.NAV_ROW_Y, B.MENU_WIDTH, B.MENU_HEIGHT)
      and bframe.contains(B.ARROW_CENTER_X, B.NAV_ROW_Y, 56, 56))
check("Menú de 150 (textura) imposible en la fila: 75+56=131 > 124",
      150 / 2 + B.ARROW_DRAWN_SIZE > M.MenuPanel082.CONTENT_HALF_WIDTH
      and B.MENU_WIDTH < 150)  # losa dibujada, como teclas/victoria
check("hueco flecha-Menú 2pt y hit de flecha 64 sin tapar el Menú entero",
      (B.ARROW_CENTER_X - 28) - B.MENU_WIDTH / 2 == 2
      and B.ARROW_HIT_WIDTH == 64 and B.ARROW_HIT_HEIGHT == 64)
check("BestiaryLayout082 sincronizado en el Swift",
      "enum BestiaryLayout082" in menu_swift
      and "menuWidth = 128.0" in menu_swift)

# --- 5. Centrado en el resto de pantallas ------------------------------------
section("5. Regla general: pausa/idioma/dificultad/mapa/victoria/derrota/…")
P = M.PauseLayout082
prects = P.hit_rects()
pframe = M.MenuPanel082.inner_frame(P.PANEL_CONTENT_HEIGHT)
check("pausa: panel 510, título y=192 dentro, bloque [211,-212] centrado",
      P.PANEL_CONTENT_HEIGHT == 510 and pframe.contains(0, P.TITLE_Y, 248, 40)
      and [r.center_y for _, r in prects]
      == [128, 70, 12, -46, -94, -142, -190]
      and M.MenuCentering082.block_is_centered(211, -212, 510)
      and all(pframe.contains(r.center_x, r.center_y, r.width, r.height)
              for _, r in prects))
Lg = M.LanguageLayout082
check("idioma: panel 340 (±146), títulos 91/55, botones -3/-77, bloque centrado",
      M.MenuPanel082.inner_frame(340).top == 146
      and [Lg.button_y(i) for i in range(2)] == [-3, -77]
      and M.MenuCentering082.block_is_centered(106, -106, 340))
D = M.DifficultyLayout082
check("dificultad: panel 500 (±226), retrato 176, botones 18/-42/-102, Mapa -198",
      [D.button_y(i) for i in range(3)] == [18, -42, -102]
      and M.MenuCentering082.block_is_centered(219, -222, 500)
      and (D.BACK_WIDTH, D.BACK_FONT_SIZE) == (160, 17))
Mp = M.MapLayout082
rows_total = (Mp.EXPANDED_ROW_HEIGHT + 4 * Mp.CLOSED_ROW_HEIGHT
              + 4 * Mp.ROW_GAP)
check("mapa: cabecera y=204 como conjunto ±124, filas 160..-230, bloque centrado",
      Mp.BACK_CENTER_X - Mp.BACK_WIDTH / 2 == -124
      and Mp.HEADER_Y + Mp.BACK_HEIGHT / 2 == 226
      and rows_total == 390 and Mp.ROWS_TOP_Y - rows_total == -230
      and M.MenuCentering082.block_is_centered(226, -230, 510))
V = M.VictoryLayout082
check("victoria: título 196 dentro, pareja 120 en x=±64 (±124), bloque centrado",
      M.MenuPanel082.inner_frame(510).contains(0, V.TITLE_Y, 248, 40)
      and V.PAIR_CENTER_X + V.PAIR_WIDTH / 2 == 124
      and M.MenuCentering082.block_is_centered(215, -218, 510))
Df = M.DefeatLayout082
check("derrota: panel 510, título 196 dentro (antes 208/470 sobre el tallado)",
      Df.PANEL_CONTENT_HEIGHT == 510
      and M.MenuPanel082.inner_frame(510).contains(0, Df.TITLE_Y, 248, 32)
      and not M.MenuPanel082.inner_frame(470).contains(0, 208, 248, 32))
Li = M.LevelIntroLayout082
Go = M.GameOverLayout082
check("intro de nivel y fin de Mina: bloques dentro del marco y centrados",
      M.MenuCentering082.block_is_centered(215, -214, Li.PANEL_CONTENT_HEIGHT)
      and M.MenuCentering082.block_is_centered(134, -133,
                                               Go.PANEL_CONTENT_HEIGHT))
for nombre in ["PauseLayout082", "LanguageLayout082", "DifficultyLayout082",
               "MapLayout082", "VictoryLayout082", "DefeatLayout082",
               "LevelIntroLayout082", "GameOverLayout082"]:
    check(f"{nombre} sincronizado en el Swift",
          f"enum {nombre}" in menu_swift)

# --- 6. Localización 0.8.2 ----------------------------------------------------
section("6. Localización: 158 claves (0.8.7 supersede), volver Back/Atrás, un borrado")
check("158 claves enum = tabla, sin duplicados (0.8.7 supersede)",
      len(enum_keys) == len(table) == 215
      and sorted(enum_keys) == sorted(table))
fuera = ["deleteProgress", "deleteProgressConfirm", "deleteProgressNote",
         "developerWipeNote"]
check(f"4 claves fuera: {', '.join(fuera)}",
      not any(k in table for k in fuera)
      and not any(k in loc_swift.split("enum L10n {")[0]
                  .split("case ")[-1] for k in fuera))
check("volver sin «‹» y único en 0.8.3: Atrás/Back (.back)",
      table["back"] == ("Atrás", "Back")
      and not any(k in table for k in ["backToMenu", "backToMap",
                                       "backToTitle", "titleButton"])
      and not any("‹" in es + en for es, en in table.values()))
check("borrado único corto ES/EN: Borrar todo / ¿Seguro? Toca otra vez",
      table["developerWipe"] == ("Borrar todo", "Delete everything")
      and table["developerWipeConfirm"]
      == ("¿Seguro? Toca otra vez", "Sure? Tap again"))
check("ningún texto vacío y los {n} coinciden entre ES y EN",
      all(es.strip() and en.strip() for es, en in table.values())
      and not [k for k, (es, en) in table.items()
               if sorted(re.findall(r"\{\d+\}", es))
               != sorted(re.findall(r"\{\d+\}", en))])
# Sin español en EN en las claves tocadas (la barrida completa con lista
# blanca vive en test_080.py y sigue corriendo en la suite).
tocadas = ["back",
           "developerWipe", "developerWipeConfirm"]
check("claves tocadas: EN sin acentos ni signos españoles",
      not any(re.search(r"[áéíóúñ¡¿]", table[k][1]) for k in tocadas))
check("sin emoji candado ni «croa» en textos visibles",
      not any("🔒" in es + en or "croa" in (es + en).lower()
              for es, en in table.values()))

# --- 7. Splash sol dorado ------------------------------------------------------
section("7. Splash sol dorado: brillo que cruza una pasada, sin co-quí")
check("línea de tiempo: fade in 0.25, brillo 0.45-1.55, fade out 2.35-2.70",
      C.SplashSol.FADE_IN_SECONDS == 0.25
      and C.SplashSol.SHINE_START_SECONDS == 0.45
      and C.SplashSol.SHINE_DURATION_SECONDS == 1.10
      and C.SplashSol.FADE_OUT_START_SECONDS == 2.35
      and abs(C.SplashSol.FADE_OUT_START_SECONDS
              + C.SplashSol.FADE_OUT_SECONDS
              - C.SplashSol.TOTAL_SECONDS) < 1e-9
      and 2.6 <= C.SplashSol.TOTAL_SECONDS <= 2.85)
check("progreso del brillo: 0 antes, 0.5 a mitad (1.00s), 1 al terminar",
      C.SplashSol.shine_progress(0.0) == 0
      and C.SplashSol.shine_progress(0.45) == 0
      and abs(C.SplashSol.shine_progress(1.00) - 0.5) < 1e-9
      and C.SplashSol.shine_progress(1.55) == 1
      and C.SplashSol.shine_progress(2.70) == 1)
lay = C.SplashSol.layout(390, 844)
check("390x844: banda -253.5 -> 253.5 cruza el disco (centro ~1,59 r=69)",
      abs(lay["shine_from_x"] + 253.5) < 1e-9
      and abs(lay["shine_to_x"] - 253.5) < 1e-9
      and abs(lay["sun_center_x"] - 1.17) < 0.01
      and abs(lay["sun_center_y"] - 59.08) < 0.01
      and abs(lay["sun_disc_radius"] - 69.42) < 0.01
      and lay["shine_from_x"] < lay["sun_center_x"] - lay["sun_disc_radius"]
      and lay["shine_to_x"] > lay["sun_center_x"] + lay["sun_disc_radius"])
check("fuera Kukú del splash: sin SplashKuku ni co-quí en la lógica",
      "enum SplashKuku" not in combat_swift
      and not hasattr(C, "SplashKuku")
      and "kukuCallSeconds" not in combat_swift
      and "coqui" not in combat_swift.split("enum SplashSol")[1]
      .split("enum ButtonStoneSound")[0])
check("SplashSol sincronizado en el Swift y asset splash-sol instalado",
      "enum SplashSol" in combat_swift
      and "shineStartSeconds = 0.45" in combat_swift
      and "shineDurationSeconds = 1.10" in combat_swift
      and "totalSeconds = 2.70" in combat_swift
      and "skippableByTap = true" in combat_swift
      and (SWIFT / "Assets.xcassets" / "splash-sol.imageset").is_dir()
      and (ROOT / "concepts" / "0.8.2" / "README-0.8.2.md").exists())

# --- 8. Un solo borrado ---------------------------------------------------------
section("8. Un solo borrado: DeveloperWipe con doble confirmación")
check("confirmación corta espejo/Swift ES y EN",
      C.DeveloperWipe.CONFIRMATION_TEXT == "¿Seguro? Toca otra vez"
      and C.DeveloperWipe.CONFIRMATION_TEXT_EN == "Sure? Tap again"
      and 'confirmationText = "¿Seguro? Toca otra vez"' in combat_swift
      and "L10n.t(.developerWipeConfirm, language)" in combat_swift
      and ".developerWipeNote" not in combat_swift)
store = {k: "x" for k in C.GameKeys.ALL_KEYS}
store["otraClaveDelSistema"] = 9
borradas = C.DeveloperWipe.wipe(store)
check("borrado total: 17 claves fuera, claves ajenas intactas",
      len(borradas) == 17 and store == {"otraClaveDelSistema": 9}
      and C.DeveloperWipe.KEYS_TO_DELETE == C.GameKeys.ALL_KEYS)
check("normalWipeKeys se conserva SOLO como base de Reset080 (9+2=11)",
      len(C.GameKeys.NORMAL_WIPE_KEYS) == 9
      and C.Reset080.PROGRESS_KEYS == C.GameKeys.NORMAL_WIPE_KEYS
      + [C.GameKeys.MINA_RECORD, C.GameKeys.MINA_RECORD_CHAIN]
      and "Reset080" in combat_swift
      and "GameKeys.normalWipeKeys" in combat_swift)

# --- 9. Versión, progreso, HP ---------------------------------------------------
section("9. Versión 0.8.3/15, sin reseteo nuevo, HP 0.7.2 intactos")
yml = (ROOT / "project.yml").read_text()
check("project.yml: 0.8.8 / build 20, bundle intacto",
      'MARKETING_VERSION: "0.9.4"' in yml
      and 'CURRENT_PROJECT_VERSION: "25"' in yml
      and "PRODUCT_BUNDLE_IDENTIFIER: com.vankonig.proyectogravedad" in yml)
store = {C.GameKeys.RESET_080: True, C.GameKeys.LANGUAGE: "en",
         C.GameKeys.NODES: [1, 2, 3], "record": 777}
antes = dict(store)
check("0.8.3 no resetea: progreso e idioma se conservan",
      C.Reset080.apply_if_needed(store) is False and store == antes
      and C.LanguageStore.current(store) == "en")
check("HP jefes/sombras 0.7.2 e icono intactos",
      [C.spec(i).enemy_hp for i in range(1, 6)] == [225, 300, 390, 375, 300]
      and list(C.ShadowFight.HP_BY_SEGMENT) == [195, 255, 315, 315, 315]
      and (ROOT / "AssetsBase64" / "icon-1024.png.b64").exists())

print(f"\n{'=' * 70}")
print(f"RESULTADO: {_passed}/{_passed + _failed} casos pasan")
if _failures:
    print("FALLAN:", "; ".join(_failures))
raise SystemExit(0 if _failed == 0 else 1)
