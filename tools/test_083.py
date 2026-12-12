#!/usr/bin/env python3
"""Pruebas de la 0.8.3 (build 15): mapa Adventure sin contadores
blancos por animal (solo el amarillo 0/50 centrado), ADVENTURE
bajado y centrado dentro del recuadro, Back/Atrás en todos los
menús secundarios, nodos como tabletas de piedra, splash con
brillo solo sobre el sol, versión y §6 (botones del juego en
piedra y marco del portrait de Caona).

Uso:  python3 tools/test_083.py

La lógica se prueba en los espejos `menu_logic_mirror.py` y
`combat_logic_mirror.py`; la tabla de textos y las constantes se
leen además del Swift real. La auditoría de la escena es
`tools/auditoria_083.py`.
"""

import hashlib
import pathlib
import re
import wave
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

L = M.MapLayout083
frame = M.MenuPanel082.inner_frame(L.PANEL_CONTENT_HEIGHT)
W = M.MenuTextWidth082.estimated_georgia_bold_width

# --- 1. Mapa: título y contador centrados dentro del marco -----------------
section("1. Mapa: ADVENTURE centrado dentro del recuadro, un solo contador")
check("panel 510: marco interior ±231 x ±124 (como la 0.8.2)",
      L.PANEL_CONTENT_HEIGHT == 510
      and (frame.top, frame.bottom, frame.left, frame.right)
      == (231, -231, -124, 124))
check("título x=0, y=208, 28pt: borde superior 222 < 231, sin botón encima",
      L.TITLE_CENTER_X == 0 and L.TITLE_Y == 208
      and L.TITLE_FONT_SIZE == 28
      and L.TITLE_Y + L.TITLE_FONT_SIZE / 2 == 222
      and frame.contains(0, L.TITLE_Y, 248, L.TITLE_FONT_SIZE))
check("AVENTURA/ADVENTURE caben a 28pt dentro de ±124 (estimación)",
      all(W(table["adventureTitle"][i], 28) <= 248 for i in (0, 1)),
      f"anchos: {[round(W(table['adventureTitle'][i], 28)) for i in (0, 1)]}")
check("contador amarillo x=0, y=178, 15.5pt, bajo el título sin tocarlo",
      L.SHADOWS_CENTER_X == 0 and L.SHADOWS_Y == 178
      and L.SHADOWS_FONT_SIZE == 15.5
      and L.SHADOWS_Y + L.SHADOWS_FONT_SIZE / 2
      < L.TITLE_Y - L.TITLE_FONT_SIZE / 2
      and frame.contains(0, L.SHADOWS_Y, 248, L.SHADOWS_FONT_SIZE))
check("«Sombras liberadas: 50/50»/«Shadows freed: 50/50» caben en ±124",
      all(W(table["shadowsFreedGlobal"][i].replace("{0}", "50"), 15.5) <= 248
          for i in (0, 1)))
check("sin contadores por animal en el layout (solo el global)",
      L.HAS_SEGMENT_COUNTERS is False
      and "hasSegmentCounters = false" in menu_swift)

# --- 2. Filas + Back dentro del marco, bloque centrado ---------------------
section("2. Filas y Back dentro del marco, bloque centrado, Sapo con aire")
total = L.EXPANDED_ROW_HEIGHT + 4 * L.CLOSED_ROW_HEIGHT + 4 * L.ROW_GAP
check("filas desde y=164: 176 + 4x40 + 4x3 = 348, fondo de filas -184",
      (L.ROWS_TOP_Y, L.EXPANDED_ROW_HEIGHT, L.CLOSED_ROW_HEIGHT,
       L.ROW_GAP, L.ROW_WIDTH) == (164, 176, 40, 3, 248)
      and total == L.ROWS_TOTAL_HEIGHT == 348
      and L.ROWS_TOP_Y - total == L.ROWS_BOTTOM_Y == -184)
check("Back 160x40 a 17pt en x=0, y=-208 (fondo -228), textura boton-piedra",
      (L.BACK_WIDTH, L.BACK_HEIGHT, L.BACK_FONT_SIZE, L.BACK_CENTER_X,
       L.BACK_Y, L.BACK_TEXTURE)
      == (160, 40, 17, 0, -208, "boton-piedra")
      and L.BACK_Y - L.BACK_HEIGHT / 2 == -228
      and frame.contains(0, L.BACK_Y, L.BACK_WIDTH, L.BACK_HEIGHT)
      and frame.contains(0, (L.ROWS_TOP_Y + L.ROWS_BOTTOM_Y) / 2,
                         L.ROW_WIDTH, total))
check("bloque [222,-228] centrado en y=0 (centro -3) y dentro de ±231",
      (L.BLOCK_TOP_Y, L.BLOCK_BOTTOM_Y) == (222, -228)
      and abs((L.BLOCK_TOP_Y + L.BLOCK_BOTTOM_Y) / 2) <= 3
      and L.BLOCK_TOP_Y <= frame.top and L.BLOCK_BOTTOM_Y >= frame.bottom)
# Sea cual sea el tramo expandido, la última fila (Sapo Concho) termina
# en -184: dentro del marco, con aire sobre el Back y sobre el borde.
for expandido in range(5):
    y = L.ROWS_TOP_Y
    fondos = []
    for seg in range(5):
        h = L.EXPANDED_ROW_HEIGHT if seg == expandido else L.CLOSED_ROW_HEIGHT
        fondos.append(y - h)
        y -= h + L.ROW_GAP
    check(f"expandido el tramo {expandido}: Sapo Concho fondo -184, "
          f"aire 4 sobre el Back y 47 sobre el marco",
          fondos[4] == -184
          and fondos[4] - (L.BACK_Y + L.BACK_HEIGHT / 2) == 4
          and fondos[4] - frame.bottom == 47)
check("Back/Atrás a 17pt caben en el botón de 160 (y en el de 128)",
      W("Back", 17) <= 160 - 30 and W("Atrás", 17) <= 160 - 30
      and W("Back", 17) <= 128 - 30 and W("Atrás", 17) <= 128 - 30)

# --- 3. Tramo expandido: medallón, nombre, checks, tabletas ----------------
section("3. Expandido: medallón/nombre/checks y 10 tabletas 46x40")
check("medallón D=44 (marco 75x66) en x=-84, y=50, dentro de la fila ±88",
      (L.EXPANDED_MEDALLION_D, L.EXPANDED_FRAME_WIDTH,
       L.EXPANDED_FRAME_HEIGHT, L.EXPANDED_MEDALLION_X,
       L.EXPANDED_MEDALLION_Y) == (44, 75, 66, -84, 50)
      and L.EXPANDED_MEDALLION_X - L.EXPANDED_FRAME_WIDTH / 2 >= -124
      and L.EXPANDED_MEDALLION_Y + L.EXPANDED_FRAME_HEIGHT / 2 <= 88)
check("bloqueado: alfa 0.55, candado 16 sobre el medallón, sin badge",
      L.EXPANDED_LOCKED_ALPHA == 0.55 and L.EXPANDED_LOCK_SIZE == 16
      and L.EXPANDED_LOCK_SIZE < L.EXPANDED_MEDALLION_D
      and L.HAS_CHECK_BADGE_ON_FRAME is False)
nombres = [table[f"enemy{i}"][j] for i in range(1, 6) for j in (0, 1)]
anchos_exp = [W(n, L.EXPANDED_NAME_FONT_SIZE) for n in nombres]
check("nombre centrado x=42, y=68, 16.5pt: los 10 ES/EN dentro de ±124 "
      f"(el más ancho {max(anchos_exp):.0f}pt)",
      (L.EXPANDED_NAME_CENTER_X, L.EXPANDED_NAME_Y,
       L.EXPANDED_NAME_FONT_SIZE) == (42, 68, 16.5)
      and all(L.EXPANDED_NAME_CENTER_X - a / 2
              > L.EXPANDED_MEDALLION_X + L.EXPANDED_FRAME_WIDTH / 2
              and L.EXPANDED_NAME_CENTER_X + a / 2 <= 124
              for a in anchos_exp),
      f"anchos: {[round(a) for a in anchos_exp]}")
checks_exp_w = 3 * L.EXPANDED_BOSS_CHECK_SIZE + 2 * L.EXPANDED_BOSS_CHECK_GAP
check("checks del boss x=42, y=42, 18pt hueco 6 (conjunto 9..75), "
      "sin solapar el nombre",
      (L.EXPANDED_BOSS_CHECKS_CENTER_X, L.EXPANDED_BOSS_CHECKS_Y,
       L.EXPANDED_BOSS_CHECK_SIZE, L.EXPANDED_BOSS_CHECK_GAP)
      == (42, 42, 18, 6)
      and checks_exp_w == 66
      and L.EXPANDED_BOSS_CHECKS_CENTER_X - checks_exp_w / 2 == 9
      and L.EXPANDED_BOSS_CHECKS_CENTER_X + checks_exp_w / 2 == 75
      and L.EXPANDED_BOSS_CHECKS_Y + L.EXPANDED_BOSS_CHECK_SIZE / 2
      < L.EXPANDED_NAME_Y - L.EXPANDED_NAME_FONT_SIZE / 2)
check("tabletas 46x40, columnas -98/-49/0/49/98, filas y=8/-34: "
      "rejilla -121..121 dentro de ±124 y ±88",
      (L.TABLET_WIDTH, L.TABLET_HEIGHT) == (46, 40)
      and L.TABLET_COLUMN_XS == [-98, -49, 0, 49, 98]
      and L.TABLET_ROW_YS == [8, -34]
      and all(-124 <= x - 23 and x + 23 <= 124
              for x in L.TABLET_COLUMN_XS)
      and all(-88 <= y - 20 and y + 20 <= 88 for y in L.TABLET_ROW_YS)
      and L.TABLET_COLUMN_XS[1] - L.TABLET_COLUMN_XS[0]
      - L.TABLET_WIDTH == 3
      and L.TABLET_ROW_YS[0] - L.TABLET_ROW_YS[1] - L.TABLET_HEIGHT == 2)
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
check("abajo: aviso/Jefe liberado en y=-72 a 13.5pt, RETAR 228x36 "
      "a 16pt en y=-70 (fondo -88 exacto de la fila)",
      (L.EXPANDED_BOTTOM_Y, L.BOSS_NEEDS_FONT_SIZE, L.CHALLENGE_WIDTH,
       L.CHALLENGE_HEIGHT, L.CHALLENGE_FONT_SIZE, L.CHALLENGE_Y)
      == (-72, 13.5, 228, 36, 16, -70)
      and L.CHALLENGE_Y - L.CHALLENGE_HEIGHT / 2 == -88
      and all(W(table["bossNeedsShadows"][i], 13.5) <= 248
              for i in (0, 1))
      and all(W(table["bossFreed"][i], 15) <= 248 for i in (0, 1)))
check("MapLayout083 sincronizado en el Swift (constantes del contrato)",
      "enum MapLayout083" in menu_swift
      and all(s in menu_swift for s in [
          "titleY = 208.0", "titleFontSize = 28.0", "shadowsY = 178.0",
          "rowsTopY = 164.0", "expandedRowHeight = 176.0",
          "closedRowHeight = 40.0", "backY = -208.0",
          'backTexture = "boton-piedra"', "tabletWidth = 46.0",
          "tabletHeight = 40.0", "tabletHitHeight = 44.0",
          "closedNameMaxWidth = 137.0"]))

# --- 4. Tramo cerrado: nombre y checks sin solaparse ------------------------
section("4. Cerrado: medallón, nombre a la izquierda, checks sin solapar")
check("medallón D=24 (marco 41x36) en x=-100, y=0, candado 16, sin badge",
      (L.CLOSED_MEDALLION_D, L.CLOSED_FRAME_WIDTH, L.CLOSED_FRAME_HEIGHT,
       L.CLOSED_MEDALLION_X, L.CLOSED_MEDALLION_Y, L.CLOSED_LOCK_SIZE)
      == (24, 41, 36, -100, 0, 16)
      and L.CLOSED_MEDALLION_X - L.CLOSED_FRAME_WIDTH / 2 >= -124
      and L.CLOSED_FRAME_HEIGHT / 2 <= L.CLOSED_ROW_HEIGHT / 2)
anchos_cer = [W(n, L.CLOSED_NAME_FONT_SIZE) for n in nombres]
checks_cer_w = 3 * L.CLOSED_BOSS_CHECK_SIZE + 2 * L.CLOSED_BOSS_CHECK_GAP
check("nombre desde x=-74, y=0, 15.5pt, máx 137: borde derecho 63; "
      "checks x=94, 16pt hueco 3 (67..121); hueco 4 sin solapar",
      (L.CLOSED_NAME_LEFT_X, L.CLOSED_NAME_Y, L.CLOSED_NAME_FONT_SIZE,
       L.CLOSED_NAME_MAX_WIDTH, L.CLOSED_BOSS_CHECKS_CENTER_X,
       L.CLOSED_BOSS_CHECKS_Y, L.CLOSED_BOSS_CHECK_SIZE,
       L.CLOSED_BOSS_CHECK_GAP) == (-74, 0, 15.5, 137, 94, 0, 16, 3)
      and L.CLOSED_NAME_LEFT_X + L.CLOSED_NAME_MAX_WIDTH == 63
      and checks_cer_w == 54
      and L.CLOSED_BOSS_CHECKS_CENTER_X - checks_cer_w / 2 == 67
      and L.CLOSED_BOSS_CHECKS_CENTER_X + checks_cer_w / 2 == 121
      and all(L.CLOSED_NAME_LEFT_X + min(a, L.CLOSED_NAME_MAX_WIDTH)
              < 67 for a in anchos_cer),
      f"anchos: {[round(a) for a in anchos_cer]}")
check("solo «Guabá de las Raíces» ES pasa de 137 y encoge; el resto cabe",
      [n for n, a in zip(nombres, anchos_cer)
       if a > L.CLOSED_NAME_MAX_WIDTH] == ["Guabá de las Raíces"])

# --- 5. Localización 0.8.3 ---------------------------------------------------
section("5. Localización: clave única .back, 180 -> 176, sin «0/10»")
check("176 claves enum = tabla, sin duplicados",
      len(enum_keys) == len(table) == 176
      and sorted(enum_keys) == sorted(table))
check(".back existe ES/EN: Atrás/Back",
      table.get("back") == ("Atrás", "Back"))
fuera = ["backToMenu", "backToMap", "backToTitle", "titleButton",
         "shadowsFreedSegment"]
check(f"5 claves fuera: {', '.join(fuera)}",
      not any(k in table or k in enum_keys for k in fuera))
check("mapButton se queda solo para victoria: Mapa/Map",
      table.get("mapButton") == ("Mapa", "Map"))
check("sin texto «{0}/10» en la tabla y con el global «{0}/50» "
      "(el «10/10» del aviso del jefe se queda)",
      not any("{0}/10" in es + en for es, en in table.values())
      and table["shadowsFreedGlobal"]
      == ("Sombras liberadas: {0}/50", "Shadows freed: {0}/50")
      and "10/10" in table["bossNeedsShadows"][0]
      and "10/10" in table["bossNeedsShadows"][1])
check("ningún texto vacío y los {n} coinciden entre ES y EN",
      all(es.strip() and en.strip() for es, en in table.values())
      and not [k for k, (es, en) in table.items()
               if sorted(re.findall(r"\{\d+\}", es))
               != sorted(re.findall(r"\{\d+\}", en))])
check("EN de .back sin español y sin emoji candado ni «croa» en la tabla",
      not re.search(r"[áéíóúñ¡¿]", table["back"][1])
      and not any("🔒" in es + en or "croa" in (es + en).lower()
                  for es, en in table.values()))
check("segmentShadowsText fuera de la lógica; el conteo por tramo "
      "sigue (segmentSpawnCount) y el global shadowsFreedText también",
      "segmentShadowsText" not in combat_swift
      and "shadowsFreedSegment" not in combat_swift
      and "func segmentSpawnCount" in combat_swift
      and "func shadowsFreedText" in combat_swift)

# --- 6. Splash: brillo solo sobre el sol -------------------------------------
section("6. Splash: shineOnName=false, brillo del disco intacto")
check("SplashSol.shineOnName = false en Swift y espejo SHINE_ON_NAME",
      C.SplashSol.SHINE_ON_NAME is False
      and "shineOnName = false" in combat_swift)
check("tiempos del disco intactos: brillo 0.45-1.55, total 2.70, saltable",
      C.SplashSol.SHINE_START_SECONDS == 0.45
      and C.SplashSol.SHINE_DURATION_SECONDS == 1.10
      and C.SplashSol.TOTAL_SECONDS == 2.70
      and C.SplashSol.SKIPPABLE_BY_TAP is True
      and "shineStartSeconds = 0.45" in combat_swift
      and "shineDurationSeconds = 1.10" in combat_swift
      and "totalSeconds = 2.70" in combat_swift)
lay = C.SplashSol.layout(390, 844)
check("390x844: la banda cruza el disco (centro ~1,59 r=69) como antes",
      abs(lay["shine_from_x"] + 253.5) < 1e-9
      and abs(lay["shine_to_x"] - 253.5) < 1e-9
      and abs(lay["sun_disc_radius"] - 69.42) < 0.01
      and lay["shine_from_x"] < lay["sun_center_x"] - lay["sun_disc_radius"]
      and lay["shine_to_x"] > lay["sun_center_x"] + lay["sun_disc_radius"]
      and C.SplashSol.shine_progress(1.00) == 0.5)

# --- 7. Versión, progreso, primer nodo ---------------------------------------
section("7. Versión 0.8.3/15, sin reseteo, primer nodo jugable")
yml = (ROOT / "project.yml").read_text()
check("project.yml: 0.8.3 / build 15, bundle intacto",
      'MARKETING_VERSION: "0.8.3"' in yml
      and 'CURRENT_PROJECT_VERSION: "15"' in yml
      and "PRODUCT_BUNDLE_IDENTIFIER: com.vankonig.proyectogravedad" in yml)
store = {C.GameKeys.RESET_080: True, C.GameKeys.LANGUAGE: "en",
         C.GameKeys.NODES: [1, 2, 3], "record": 777}
antes = dict(store)
check("0.8.3 no resetea: progreso e idioma se conservan",
      C.Reset080.apply_if_needed(store) is False and store == antes
      and C.LanguageStore.current(store) == "en")
p = C.GameProgress()
check("de cero: primer nodo jugable (solo el 1), tramo Juey abierto",
      p.can_play_node(1, "normal") and p.playable_nodes("normal") == [1]
      and p.next_playable_node() == 1
      and not p.segment_state(0).locked
      and p.segment_state(0).available_node == 1
      and p.segment_spawn_count(0, "normal") == 0
      and p.shadows_freed_text == "Sombras liberadas: 0/50")
check("HP jefes/sombras 0.7.2 e icono intactos",
      [C.spec(i).enemy_hp for i in range(1, 6)] == [240, 325, 410, 395, 310]
      and list(C.ShadowFight.HP_BY_SEGMENT) == [180, 240, 300, 300, 300]
      and (ROOT / "AssetsBase64" / "icon-1024.png.b64").exists())


# --- 8. Sugerencias aprobadas (§5): iconos, sonido bloqueado, boss 10/10 ---
section("8. Sugerencias: iconitos, locked-stone, boss despierta a 10/10")
I = M.MainMenuIcon083
check("iconos en los 5 botones: brújula/pico/huella/sol/engranaje",
      I.ICON_BY_BUTTON == [("btnPlay", "compass"), ("btnFree", "pick"),
                           ("btnBestiary", "paw"), ("btnDaily", "sun"),
                           ("btnSettings", "gear")]
      and [b for b, _ in I.ICON_BY_BUTTON]
      == M.MainMenuLayout082.BUTTON_NAMES
      and "enum MainMenuIcon083" in menu_swift
      and all(f'("{b}", "{i}")' in menu_swift
              for b, i in I.ICON_BY_BUTTON))
check("icono x=-88 radio 16 dentro del botón de 248 y su hit box; "
      "etiqueta desplazada a x=+14",
      (I.ICON_CENTER_X, I.ICON_RADIUS, I.LABEL_SHIFT_X) == (-88, 16, 14)
      and I.ICON_CENTER_X - I.ICON_RADIUS == -104 >= -124
      and I.ICON_CENTER_X + I.ICON_RADIUS == -72
      and "iconCenterX = -88.0" in menu_swift
      and "iconRadius = 16.0" in menu_swift
      and "labelShiftX = 14.0" in menu_swift)
# Etiquetas del menú a 21pt desplazadas +14: siguen dentro de ±124.
etiquetas = [table[k][j] for k in ("adventure", "freeMode", "bestiary",
                                   "dailyChallenge", "settings")
             for j in (0, 1)]
check("etiquetas ES/EN a 21pt con desplazamiento +14 dentro de ±124",
      all(I.LABEL_SHIFT_X + W(t, 21) / 2 <= 124 for t in etiquetas),
      f"anchos: {[round(W(t, 21)) for t in etiquetas]}")
check("LockedStoneSound: locked-stone a volumen discreto 0.6, "
      "distinto de button-stone (0.55) y de denied",
      C.LockedStoneSound.RESOURCE_NAME == "locked-stone"
      and C.LockedStoneSound.VOLUME == 0.6
      and "enum LockedStoneSound" in combat_swift
      and 'resourceName = "locked-stone"' in combat_swift
      and "volume = 0.6" in combat_swift)
sonidos = SWIFT / "Sounds"
locked = sonidos / "locked-stone.wav"
check("locked-stone.wav instalado en ProyectoGravedad/Sounds",
      locked.exists(),
      "aún no instalado por el coordinador (rojo exacto §5.2)")
if locked.exists():
    with wave.open(str(locked)) as wv:
        dur = wv.getnframes() / wv.getframerate()
    hashes = {n: hashlib.sha256((sonidos / n).read_bytes()).hexdigest()
              for n in ("locked-stone.wav", "button-stone.wav",
                        "denied.wav")}
    check(f"locked-stone.wav dura ~0.2-0.4s ({dur:.2f}s) y su hash "
          "difiere de button-stone.wav y denied.wav",
          0.2 <= dur <= 0.4
          and len(set(hashes.values())) == 3,
          f"dur={dur:.3f} hashes={ {k: v[:8] for k, v in hashes.items()} }")
sound_swift = (SWIFT / "SoundEngine.swift").read_text()
check("respeta mute: SoundEngine.play guarda enabled antes de sonar",
      "guard enabled else { return }" in sound_swift)
# bossReady SOLO a 10/10 con boss sin liberar (espejo de combate).
q = C.GameProgress()
listo_antes = [q.segment_state(0).boss_ready]
for n in range(1, 11):
    q.liberate_node(n)
    listo_antes.append(q.segment_state(0).boss_ready)
check("bossReady falso con 0..9/10 y verdadero solo a 10/10",
      listo_antes == [False] * 10 + [True]
      and q.segment_spawn_count(0, "normal") == 10
      and not q.segment_state(0).boss_done)
q.liberate_node(11)
# Tras liberar, bossDone manda en escena (rama anterior a bossReady):
# el resplandor/RETAR solo salen con bossReady y boss SIN liberar.
check("tras liberar al boss manda bossDone (sin resplandor ni RETAR)",
      q.segment_state(0).boss_done
      and q.segment_state(0).available_node is None)
check("bossReady en la lógica Swift (segmentState, sin texto nuevo)",
      "bossReady: canChallengeBoss" in combat_swift)

# --- 9. Contrato §6: botones del juego en piedra + marco de Caona ---------
section("9. §6: medallón de piedra (↺ ↻ ❚❚), +LÍNEA losa, marco de Caona")
import math  # noqa: E402

G = M.GameButtonStyle083
check("medallón: radio dibujado 21, hit 48x48 (3pt de dedo por lado, "
      "sobre el mínimo táctil 44), en btnCCW/btnCW/btnPause",
      G.BUTTON_NAMES == ["btnCCW", "btnCW", "btnPause"]
      and G.DRAWN_RADIUS == 21
      and (G.HIT_WIDTH, G.HIT_HEIGHT) == (48, 48)
      and G.HIT_WIDTH / 2 - G.DRAWN_RADIUS == 3
      and G.HIT_WIDTH >= M.MenuHitGeometry.MIN_TOUCH_WIDTH
      and G.HIT_HEIGHT >= M.MenuHitGeometry.MIN_TOUCH_HEIGHT
      and G.hit_rect(0, 0).contains(24, 24)
      and not G.hit_rect(0, 0).contains(24.1, 0))
check("filo de oro grueso 3.0 (más que el 2.2 del circulito plano viejo "
      "y que el 2.4 de las flechas del Bestiario), anillo interior "
      "17.5x1.2 dentro del medallón",
      G.GOLD_BORDER_WIDTH == 3.0
      and G.GOLD_BORDER_WIDTH > 2.2
      and G.GOLD_BORDER_WIDTH > M.BestiaryArrowStyle.GOLD_BORDER_WIDTH
      and (G.INNER_RING_RADIUS, G.INNER_RING_WIDTH) == (17.5, 1.2)
      and G.INNER_RING_RADIUS + G.INNER_RING_WIDTH / 2 < G.DRAWN_RADIUS)
check("glifo dorado legible 21pt (antes 19), dentro del anillo "
      "interior (diámetro 35) sin tocar los rombitos",
      G.GLYPH_SIZE == 21 and G.GLYPH_SIZE > 19
      and G.GLYPH_SIZE < 2 * G.INNER_RING_RADIUS
      and G.GLYPH_SIZE / 2 < G.DIAMOND_OFFSET_Y - G.DIAMOND_SIZE / 2)
punta_rombo = G.DIAMOND_OFFSET_Y + G.DIAMOND_SIZE / math.sqrt(2)
check(f"rombitos arriba/abajo: lado 6 a ±18.5, punta a {punta_rombo:.1f} "
      "(asoma sobre el borde 21, dentro del hit 24); sombra a -3",
      (G.DIAMOND_SIZE, G.DIAMOND_OFFSET_Y, G.SHADOW_OFFSET_Y)
      == (6, 18.5, -3)
      and G.DRAWN_RADIUS < punta_rombo <= G.HIT_HEIGHT / 2)
check("+LÍNEA sigue losa de piedra 92x44 a 16pt (hit de dedo entero)",
      (G.LINE_BUTTON_WIDTH, G.LINE_BUTTON_HEIGHT,
       G.LINE_BUTTON_FONT_SIZE) == (92, 44, 16)
      and G.LINE_BUTTON_HEIGHT >= M.MenuHitGeometry.MIN_TOUCH_HEIGHT)
check("GameButtonStyle083 sincronizado en el Swift real",
      "enum GameButtonStyle083" in menu_swift
      and all(s in menu_swift for s in [
          'buttonNames = ["btnCCW", "btnCW", "btnPause"]',
          "drawnRadius = 21.0", "hitWidth = 48.0", "hitHeight = 48.0",
          "goldBorderWidth = 3.0", "innerRingRadius = 17.5",
          "innerRingWidth = 1.2", "glyphSize = 21.0",
          "diamondSize = 6.0", "diamondOffsetY = 18.5",
          "shadowOffsetY = -3.0", "lineButtonWidth = 92.0",
          "lineButtonHeight = 44.0", "lineButtonFontSize = 16.0",
          "static func hitRect(centerX: Double, centerY: Double)"]))

F = M.CaonaFrame083
check("marco de Caona: proporciones 1.22x1.24 sobre el portrait, "
      "techo de crecimiento 7pt por lado, filo de oro 0.045x",
      (F.FRAME_WIDTH_RATIO, F.FRAME_HEIGHT_RATIO,
       F.MAX_GROWTH_PER_SIDE, F.GOLD_BORDER_RATIO)
      == (1.22, 1.24, 7, 0.045)
      and F.PORTRAIT_SIZES == [44, 56, 52, 56])
for d, sitio in zip(F.PORTRAIT_SIZES,
                    ["combate vertical", "combate lateral",
                     "Mina vertical", "Mina lateral"]):
    ancho, alto = F.frame_size(d)
    gx, gy = F.growth_per_side(d)
    check(f"portrait {d:.0f} ({sitio}): marco {ancho:.1f}x{alto:.1f}, "
          f"crece {gx:.1f}/{gy:.1f}pt por lado (~5-6, nunca >7)",
          abs(ancho - d * 1.22) < 1e-9 and abs(alto - d * 1.24) < 1e-9
          and 4.5 <= gx <= F.MAX_GROWTH_PER_SIDE
          and 4.5 <= gy <= F.MAX_GROWTH_PER_SIDE)
check("disco dorado en lo alto del arco sin crecer el conjunto: "
      "centro 0.55x + radio 0.06x = 0.61x < alto/2 0.62x, y su "
      "borde inferior 0.49x apenas roza el arte (0.50x)",
      (F.DISC_RADIUS_RATIO, F.DISC_CENTER_Y_RATIO) == (0.06, 0.55)
      and F.DISC_CENTER_Y_RATIO + F.DISC_RADIUS_RATIO
      < F.FRAME_HEIGHT_RATIO / 2
      and F.DISC_CENTER_Y_RATIO - F.DISC_RADIUS_RATIO >= 0.49)
check("rombitos laterales dentro del marco: centro 0.55x + media "
      "diagonal 0.055x = 0.605x < ancho/2 0.61x; filo interior "
      "0.54x justo por fuera del arte (0.5x)",
      (F.DIAMOND_DIAGONAL_RATIO, F.DIAMOND_CENTER_X_RATIO,
       F.INNER_RING_RADIUS_RATIO, F.INNER_RING_WIDTH_RATIO)
      == (0.11, 0.55, 0.54, 0.025)
      and F.DIAMOND_CENTER_X_RATIO + F.DIAMOND_DIAGONAL_RATIO / 2
      < F.FRAME_WIDTH_RATIO / 2
      and 0.5 < F.INNER_RING_RADIUS_RATIO < F.FRAME_WIDTH_RATIO / 2)
check("plinto abajo: 0.92x0.12x, fondo -0.62x = fondo del marco, "
      "techo -0.50x = borde inferior del portrait",
      (F.PLINTH_WIDTH_RATIO, F.PLINTH_HEIGHT_RATIO,
       F.PLINTH_CENTER_Y_RATIO) == (0.92, 0.12, -0.56)
      and abs(F.PLINTH_CENTER_Y_RATIO - F.PLINTH_HEIGHT_RATIO / 2
              + F.FRAME_HEIGHT_RATIO / 2) < 1e-9
      and abs(F.PLINTH_CENTER_Y_RATIO + F.PLINTH_HEIGHT_RATIO / 2
              + 0.5) < 1e-9
      and F.PLINTH_WIDTH_RATIO < F.FRAME_WIDTH_RATIO)
check("CaonaFrame083 sincronizado en el Swift real (frameSize y "
      "growthPerSide incluidos)",
      "enum CaonaFrame083" in menu_swift
      and all(s in menu_swift for s in [
          "portraitSizes = [44.0, 56.0, 52.0, 56.0]",
          "frameWidthRatio = 1.22", "frameHeightRatio = 1.24",
          "maxGrowthPerSide = 7.0", "goldBorderRatio = 0.045",
          "innerRingRadiusRatio = 0.54", "innerRingWidthRatio = 0.025",
          "discRadiusRatio = 0.06", "discCenterYRatio = 0.55",
          "diamondDiagonalRatio = 0.11", "diamondCenterXRatio = 0.55",
          "plinthWidthRatio = 0.92", "plinthHeightRatio = 0.12",
          "plinthCenterYRatio = -0.56",
          "static func frameSize(portraitSize: Double)",
          "static func growthPerSide(portraitSize: Double)"]))

print(f"\n{'=' * 70}")
print(f"RESULTADO: {_passed}/{_passed + _failed} casos pasan")
if _failures:
    print("FALLAN:", "; ".join(_failures))
raise SystemExit(0 if _failed == 0 else 1)
