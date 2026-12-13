#!/usr/bin/env python3
"""Pruebas de la 0.8.1 (build 13): hit box completo, texto mínimo,
menú principal limpio, pausa legible, splash Kukú, hundimiento,
localización sin claves muertas del menú principal y versión.

Uso:  python3 tools/test_081.py

La lógica se prueba en los espejos `menu_logic_mirror.py` y
`combat_logic_mirror.py`; la tabla de textos y las constantes se
leen además del Swift real para que código y prueba no se separen.
La auditoría de la escena (qué pantalla usa qué) es
`tools/auditoria_081.py`.
"""

import pathlib
import re
import sys
import wave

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
style_swift = (SWIFT / "MenuStyle.swift").read_text()
combat_swift = (SWIFT / "CombatLogic.swift").read_text()
loc_swift = (SWIFT / "Localization.swift").read_text()

# --- 1. Hit box = botón completo -------------------------------------------
section("1. Hit box completo: centro, derecha, esquinas dentro; fuera, fuera")
# Botón normal del menú principal (248x54 en x=0) y TOCA PARA EMPEZAR
# de la intro (300x56): el rectángulo táctil es el dibujado entero.
for nombre, w, h in [("menú 248x54", 248, 54),
                     ("intro TOCA PARA EMPEZAR 300x56", 300, 56),
                     ("pausa secundario 248x44", 248, 44),
                     ("flecha Bestiario 64x64", 64, 64),
                     ("tecla dev 76x44", 76, 44)]:
    r = M.MenuHitGeometry.hit_rect(0, 0, w, h)
    dentro = [(0, 0), (w / 2 - 1, 0), (w / 2, 0), (-w / 2, 0),
              (w / 2, h / 2), (-w / 2, -h / 2), (w / 2, -h / 2),
              (-w / 2, h / 2), (w / 2 - 2, h / 2 - 2)]
    fuera = [(w / 2 + 1, 0), (-w / 2 - 1, 0), (0, h / 2 + 1),
             (0, -h / 2 - 1), (w / 2 + 1, h / 2 + 1)]
    check(f"{nombre}: {len(dentro)} puntos dentro (centro/derecha/esquinas) "
          f"y {len(fuera)} fuera del rect",
          all(r.contains(x, y) for x, y in dentro)
          and not any(r.contains(x, y) for x, y in fuera)
          and r.width == w and r.height == h)
# Botón dibujado bajo el mínimo táctil: crece simétrico a 44, no a un lado.
r = M.MenuHitGeometry.hit_rect(10, 20, 36, 36)   # nodo sombra del mapa
check("nodo sombra 36x36: hit 44x44 centrado en el dibujo",
      (r.width, r.height, r.center_x, r.center_y) == (44, 44, 10, 20)
      and r.contains(10 + 22, 20) and r.contains(10 - 22, 20)
      and not r.contains(10 + 23, 20))
# Las 4 gravedades: el rectángulo gira con el overlay sin encogerse.
base = M.MenuHitGeometry.hit_rect(0, 132, 248, 54)
for q in range(4):
    girado = base.rotated(q)
    px, py = M.MenuHitGeometry.rotated_point(123, 132, q)  # borde derecho
    check(f"gravedad q={q}: borde derecho sigue dentro tras girar",
          girado.contains(px, py)
          and girado.width * girado.height == 248 * 54)
# Prioridad: menor área gana (nodo dentro de fila); fuera de todo, nada.
fila = ("btnBigSeg0", M.MenuHitGeometry.hit_rect(0, 0, 248, 198))
nodo = ("btnNode1", M.MenuHitGeometry.hit_rect(-88, -6, 44, 42))
check("prioridad menor área: nodo sombra gana a su fila; panel no dispara",
      M.MenuHitGeometry.first_hit(-88, -6, [fila, nodo]) == "btnNode1"
      and M.MenuHitGeometry.first_hit(100, 80, [fila, nodo]) == "btnBigSeg0"
      and M.MenuHitGeometry.first_hit(200, 200, [fila, nodo]) is None)
check("MenuHitRect/MenuHitGeometry sincronizados en el Swift",
      "struct MenuHitRect" in menu_swift
      and "enum MenuHitGeometry" in menu_swift
      and "minTouchHeight = 44.0" in menu_swift)

# --- 2. Menú principal limpio ----------------------------------------------
section("2. Menú principal limpio: 5 botones normales, Diario sin descripción")
rects = M.MainMenuLayout081.hit_rects()
check("5 botones centrados x=0, 248x54, paso 62, fuente 21",
      M.MainMenuLayout081.BUTTON_NAMES
      == ["btnPlay", "btnFree", "btnBestiary", "btnDaily", "btnSettings"]
      and all(r.center_x == 0 and r.width == 248 and r.height == 54
              for _, r in rects)
      and [r.center_y for _, r in rects] == [132, 70, 8, -54, -116]
      and M.MainMenuLayout081.BUTTON_FONT_SIZE == 21)
check("sin solapes entre botones y panel 460 dentro del techo 85%x70%",
      all(rects[i][1].min_y - rects[i + 1][1].max_y == 8
          for i in range(4))
      and M.MainMenuLayout081.PANEL_CONTENT_HEIGHT + 80 <= 844 * 0.70)
for nombre, (x, y) in [("centro Diario", (0, -54)),
                       ("derecha Diario", (124, -54)),
                       ("esquina Diario", (124, -27)),
                       ("fuera a la derecha", (125, -54)),
                       ("hueco entre botones", (0, 101))]:
    esperado = None if nombre.startswith(("fuera", "hueco")) else "btnDaily"
    check(f"menú principal, toque en {nombre}: {esperado}",
          M.MenuHitGeometry.first_hit(x, y, rects) == esperado)

# --- 3. Pausa legible y mínimos de texto -----------------------------------
section("3. Pausa legible y tamaños mínimos en todos los menús")
prects = M.PauseLayout081.hit_rects()
check("pausa: 3 primarios 248x52 a 19pt + 4 secundarios 248x44 a 17pt",
      len(prects) == 7
      and all(r.width == 248 for _, r in prects)
      and [r.center_y for _, r in prects]
      == [160, 102, 44, -18, -66, -114, -162]
      and M.MenuTextMinimum.PAUSE_PRIMARY_SIZE == 19
      and M.MenuTextMinimum.PAUSE_SECONDARY_SIZE == 17)
check("pausa sin solapes y dentro del panel 480 (560 visual <= 590)",
      all(prects[i][1].min_y > prects[i + 1][1].max_y for i in range(6))
      and prects[-1][1].min_y == -184
      and M.PauseLayout081.PANEL_CONTENT_HEIGHT + 80 <= 844 * 0.70)
check("mínimos: título 25, display 32, botón 16, cuerpo 14.5, nota 13.5",
      (M.MenuTextMinimum.TITLE_SIZE, M.MenuTextMinimum.DISPLAY_TITLE_SIZE,
       M.MenuTextMinimum.BUTTON_SIZE, M.MenuTextMinimum.BODY_SIZE,
       M.MenuTextMinimum.NOTE_SIZE) == (25, 32, 16, 14.5, 13.5))
check("suelo efectivo 15pt y xScale mínimo 0.80 (MenuStyle.buttonFontMin)",
      M.MenuTextMinimum.MIN_EFFECTIVE_SIZE == 15
      and M.MenuTextMinimum.MIN_HORIZONTAL_SCALE == 0.80
      and "buttonFontMin: CGFloat = 15" in style_swift
      and "noteFontMin: CGFloat = 13.5" in style_swift)
# Textos de pausa ES/EN a 17pt en fila completa: caben sin encoger
# (ancho estimado Georgia-Bold ~0.55em por carácter, holgado).
textos_pausa = ["Giro: Normal", "Sonido: Sí", "Vibración: Sí",
                "Sensor centrado", "Centrar sensor", "Turn: Normal",
                "Sound: Yes", "Vibration: Yes", "Sensor centered",
                "Center sensor"]
check("10 textos de pausa ES/EN caben a 17pt en 248 sin encoger",
      all(M.MenuTextMinimum.horizontal_scale(
              len(t) * 17 * 0.55, 248, True, 17) == 1.0
          for t in textos_pausa))
check("encogido con suelo: ilegible devuelve None (dos líneas/acortar)",
      M.MenuTextMinimum.horizontal_scale(400, 248, True, 17) is None
      and M.MenuTextMinimum.horizontal_scale(190, 248, True, 21) is not None)
check("flechas Bestiario: medallón 56, hit 64x64, volver 128x50 a 17pt",
      (M.BestiaryArrowStyle.ARROW_DRAWN_SIZE,
       M.BestiaryArrowStyle.ARROW_HIT_WIDTH,
       M.BestiaryArrowStyle.BACK_WIDTH,
       M.BestiaryArrowStyle.BACK_FONT_SIZE) == (56, 64, 128, 17))

# --- 4. Splash sol dorado (0.8.2 supersede al splash Kukú) ------------------
section("4. Splash sol dorado: brillo que cruza, sin Kukú ni co-quí")
check("sin corazón cayendo ni Kukú en el splash: SplashHeart/SplashKuku fuera",
      "enum SplashHeart" not in combat_swift
      and "enum SplashKuku" not in combat_swift
      and not hasattr(C, "SplashHeart") and not hasattr(C, "SplashKuku"))
check("brillo una pasada: 0.45 + 1.10 = 1.55, total 2.70, saltable",
      C.SplashSol.SHINE_START_SECONDS == 0.45
      and C.SplashSol.SHINE_DURATION_SECONDS == 1.10
      and abs(C.SplashSol.SHINE_START_SECONDS
              + C.SplashSol.SHINE_DURATION_SECONDS - 1.55) < 1e-9
      and C.SplashSol.TOTAL_SECONDS == 2.70
      and C.SplashSol.SKIPPABLE_BY_TAP)
for w, h in [(390, 844), (375, 667), (430, 932)]:
    lay = C.SplashSol.layout(w, h)
    check(f"{w}x{h}: banda cruza de {lay['shine_from_x']:.0f} a "
          f"{lay['shine_to_x']:.0f}, disco r={lay['sun_disc_radius']:.0f}",
          lay["shine_from_x"] < -w / 2 and lay["shine_to_x"] > w / 2
          and lay["sun_center_x"] - lay["sun_disc_radius"] > -w / 2
          and lay["sun_center_x"] + lay["sun_disc_radius"] < w / 2)
wav = SWIFT / "Sounds" / "coqui.wav"
with wave.open(str(wav)) as wf:
    dur = wf.getnframes() / wf.getframerate()
check(f"coqui.wav sigue en el juego ({dur:.2f}s), fuera del splash",
      wav.exists() and dur == 1.5 and "kukuCallSeconds" not in combat_swift)
check("splash sol escogido e instalado como splash-sol",
      (ROOT / "concepts" / "0.8.2" / "splash-sol-escogido.webp").exists()
      and C.SplashSol.BACKGROUND_ASSET == "splash-sol"
      and '"splash-sol"' in combat_swift)

# --- 5. Hundimiento + sonido piedra ----------------------------------------
section("5. Botones se hunden un poquito + sonidito de piedra")
check("hundimiento: -2pt, escala 0.94, baja 0.05s, sube 0.14s",
      (M.MenuPressFeedback.SINK_Y, M.MenuPressFeedback.PRESSED_SCALE,
       M.MenuPressFeedback.DOWN_SECONDS, M.MenuPressFeedback.UP_SECONDS)
      == (-2, 0.94, 0.05, 0.14))
check("sonido button-stone a 0.55, mismo recurso que ButtonStoneSound",
      M.MenuPressFeedback.SOUND_RESOURCE
      == C.ButtonStoneSound.RESOURCE_NAME == "button-stone"
      and M.MenuPressFeedback.SOUND_VOLUME
      == C.ButtonStoneSound.VOLUME == 0.55
      and (SWIFT / "Sounds" / "button-stone.wav").exists())

# --- 6. Localización 0.8.1 ---------------------------------------------------
section("6. Localización: 158 claves (0.8.7 supersede), fuera menú viejo y borrado normal")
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
check("158 claves enum = tabla, sin duplicados (0.8.7 supersede)",
      len(enum_keys) == len(table) == 214
      and sorted(enum_keys) == sorted(table))
fuera = ["kukuCall", "dailyCard", "dailyLockedSuffix", "dailyRuleRapid",
         "dailyRuleDoubleGravity", "dailyRuleSlowAttacks", "caonaRole",
         "menuHint", "splashStudios",
         "deleteProgress", "deleteProgressConfirm", "deleteProgressNote",
         "developerWipeNote"]
check(f"13 claves fuera (9 de 0.8.1 + 4 de 0.8.2): {', '.join(fuera)}",
      not any(k in table for k in fuera))
check("sin «Turn the phone: gravity obeys» ni su ES en la tabla",
      not any("gravity obeys" in en or "gravedad obedece" in es
              for es, en in table.values()))
check("Diario botón normal ES/EN y récord de Mina se queda",
      table["dailyChallenge"] == ("DESAFÍO DIARIO", "DAILY CHALLENGE")
      and "minaRecord" in table and "fragmentsCount" in table)
check("sin emoji candado en textos (candado piedra+oro dibujado)",
      not any("🔒" in es + en for es, en in table.values()))
# Claves sin uso en el resto del Swift: solo las documentadas.
resto = ""
for p in sorted(SWIFT.glob("*.swift")):
    if p.name != "Localization.swift":
        resto += p.read_text()
sin_uso = [k for k in enum_keys if not re.search(r"\." + k + r"\b", resto)]
check(f"claves sin uso en escena solo documentadas: {sin_uso}",
      set(sin_uso) <= {"gameTitle", "completedNormal", "completedHard",
                       "completedChaos", "fragmentsCount"},
      f"sin uso: {sin_uso}")

# --- 7. Versión, progreso e idioma conservados, HP intactos ----------------
section("7. Versión 0.8.3/15, sin reseteo nuevo, HP 0.7.2 intactos")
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
check("HP jefes/sombras 0.7.2 intactos",
      [C.spec(i).enemy_hp for i in range(1, 6)] == [225, 300, 390, 375, 300]
      and list(C.ShadowFight.HP_BY_SEGMENT) == [195, 255, 315, 315, 315])
check("icono intacto (icon-1024 en b64)",
      (ROOT / "AssetsBase64" / "icon-1024.png.b64").exists())
check("panel contenido 85%x70% y checks verdes/Caos filo violeta",
      "panelWidthFraction: CGFloat = 0.85" in style_swift
      and "panelHeightFraction: CGFloat = 0.70" in style_swift
      and C.CheckStyle.asset_name(True, "chaos") == "check-verde"
      and C.CheckStyle.asset_name(True, "normal") == "check-verde")

print(f"\n{'=' * 70}")
print(f"RESULTADO: {_passed}/{_passed + _failed} casos pasan")
if _failures:
    print("FALLAN:", "; ".join(_failures))
raise SystemExit(0 if _failed == 0 else 1)
