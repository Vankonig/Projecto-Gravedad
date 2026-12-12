#!/usr/bin/env python3
"""Pruebas de la 0.8.0 (build 12): idioma ES/EN, reseteo único,
checks verdes, splash, sonido de piedra y versión.

Uso:  python3 tools/test_080.py

La tabla de textos se lee DIRECTAMENTE de
``ProyectoGravedad/Localization.swift`` (la fuente que compila el
juego), no de una copia: si un texto cambia allí, esta prueba lo ve.
La lógica de idioma/reseteo/checks/splash se prueba en el espejo
``combat_logic_mirror.py``, como el resto del proyecto (no hay Swift
en esta máquina Linux).
"""

import pathlib
import re
import sys
import unicodedata
import wave

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import combat_logic_mirror as C  # noqa: E402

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


# --- Leer la tabla real de Localization.swift -----------------------------
loc = (SWIFT / "Localization.swift").read_text()
combat = (SWIFT / "CombatLogic.swift").read_text()

enum_block = loc[loc.index("enum L10nKey"):loc.index("enum L10n {")]
enum_keys = []
for line in enum_block.splitlines():
    line = line.strip()
    if line.startswith("case "):
        enum_keys += [k.strip() for k in line[5:].split(",")]

table = {}
for m in re.finditer(r'\.(\w+): \("((?:[^"\\]|\\.)*)", "((?:[^"\\]|\\.)*)"\)', loc):
    table[m.group(1)] = (m.group(2), m.group(3))

section("1. Tabla de textos ES/EN (Localization.swift, la fuente real)")
check("claves del enum = claves de la tabla, sin duplicados",
      sorted(enum_keys) == sorted(table) and len(enum_keys) == len(set(enum_keys)),
      f"enum {len(enum_keys)}, tabla {len(table)}, "
      f"solo enum {sorted(set(enum_keys)-set(table))}, "
      f"solo tabla {sorted(set(table)-set(enum_keys))}")
check("0.8.2: 180 claves (184 - 4 del borrado normal/nota de Ajustes)", len(table) == 180,
      f"hay {len(table)}")
check("ningún texto vacío en ES ni EN",
      all(es.strip() and en.strip() for es, en in table.values()))
ph_bad = [k for k, (es, en) in table.items()
          if sorted(re.findall(r"\{\d+\}", es)) != sorted(re.findall(r"\{\d+\}", en))]
check("los {n} coinciden entre ES y EN en todas las claves", not ph_bad,
      f"mal: {ph_bad}")
check("PRESS START localizado: ES TOCA PARA EMPEZAR / EN TAP TO START",
      table["pressStart"] == ("TOCA PARA EMPEZAR", "TAP TO START"))
check("0.8.1: sin clave kukuCall (co-quí solo audible, nunca escrito)",
      "kukuCall" not in table)
check("cero «croa» en los textos visibles",
      not any("croa" in (es + en).lower() for es, en in table.values()))
check("sin estrellas en textos visibles ES ni EN",
      not any(re.search(r"estrella|\bstars?\b", (es + " " + en).lower())
              for es, en in table.values()))
check("sin «Modo Caos» ni «Chaos Mode» en textos visibles",
      not any("modo caos" in (es + en).lower()
              or "chaos mode" in (es + en).lower()
              for es, en in table.values()))
check("Caos/Chaos como dificultad",
      table["difficultyChaos"] == ("CAOS", "CHAOS")
      and table["completedChaos"] == ("Completado en Caos", "Completed on Chaos"))

# Lista blanca explícita: nombres propios + animal de raíz + selector.
WHITELIST = ["Borikén", "Caona", "Kukú", "El Quebrantador",
             "Vankonig Studios", "Español", "English",
             "juey", "guabá", "culebrón", "múcaro", "sapo concho",
             "cemí", "ceiba", "co-quí"]
SPANISH_WORDS = {
    "el", "la", "los", "las", "de", "del", "una", "uno", "para", "con",
    "sin", "que", "por", "al", "su", "se", "es", "y", "o", "cada",
    "vira", "toca", "libera", "sombras", "sombra", "nodo", "tramo",
    "jefe", "corazón", "corazones", "línea", "líneas", "gravedad",
    "fragmento", "fragmentos", "menú", "mapa", "título", "ajustes",
    "sonido", "vibración", "sensibilidad", "borrar", "progreso",
    "desarrollador", "bestiario", "aventura", "diario", "desafío",
    "récord", "mina", "cadena", "escudo", "roca", "rocas", "raíces",
    "lodo", "cristal", "completado", "liberado", "liberadas",
    "bloqueado", "primero", "anterior", "teléfono",
    "oscuridad", "agua", "cueva", "árbol", "hueco", "charca",
    "vereda", "mojada", "escondida", "boca", "enredado", "pausa",
    "seguir", "jugando", "reiniciar", "salir", "otra", "vez",
    "nuevo", "máxima", "hoy", "ataca", "vuelve", "viene", "ahí",
    "enrosca", "apaga", "luz", "sol", "viejo", "isla", "limpia",
    "tierra", "cangrejo", "veneno", "noche", "ojos", "pies",
    "desnudos", "único", "nativo", "peligro", "extinción", "crestas",
    "sobre", "entre", "esperando", "respira", "dentro", "algo",
    "brilla", "bajo", "mueven", "solas", "parpadea", "mueve",
    "sacude", "pierde", "sigue", "terminado", "rinde", "aguantó",
    "seguro", "quieres", "elige", "idioma", "empezar", "giro",
    "centrado", "centrar", "alta", "sí", "no",
}


def strip_whitelist(text):
    out = text
    for phrase in sorted(WHITELIST, key=len, reverse=True):
        out = re.sub(re.escape(phrase), " ", out, flags=re.IGNORECASE)
    return out


bad_en = []
for key, (es, en) in sorted(table.items()):
    rest = strip_whitelist(en)
    if re.search(r"[áéíóúñ¡¿]", rest):
        bad_en.append((key, en, "acento/signo español fuera de la lista blanca"))
        continue
    tokens = {t.strip("·.,:;!?¡¿()«»›‹×/+-").lower()
              for t in rest.split()}
    tokens = {t for t in tokens if len(t) > 1}  # letras sueltas: S T U D I O S
    hit = tokens & SPANISH_WORDS
    # «no»/«sí» sueltos no cuentan: «No» es igual en EN y va en yes/no.
    hit.discard("no")
    if hit:
        bad_en.append((key, en, f"palabras en español: {sorted(hit)}"))
check("en English no queda español salvo la lista blanca explícita",
      not bad_en, f"{bad_en[:8]}")
check("la lista blanca de nombres propios está en el Swift",
      all(f'"{n}"' in loc for n in
          ["Borikén", "Caona", "Kukú", "El Quebrantador", "Vankonig Studios"]))
check("nombres propios sin traducir donde aparecen",
      "Borikén" in table["gameTitle"][1]
      and "Caona" in table["caonaNoGiveUp"][1]
      and "El Quebrantador" in table["threatBoss"][1]
      and table["enemy4"] == ("Múcaro", "Múcaro")
      and table["enemy5"] == ("Sapo Concho", "Sapo Concho"))
check("Bestiario localizado entero: 5 datos, 5 trucos, 5 pistas",
      all(f"bestiary{kind}{i}" in table
          for kind in ("Info", "Trick", "Hint") for i in range(1, 6))
      and table["bestiaryInfo1"][0] != table["bestiaryInfo1"][1]
      and "Puerto Rico" in table["bestiaryInfo3"][1])
check("tutorial/ayudas localizados (sol y pistas; 0.8.1 sin menuHint)",
      table["sunLine"][1].startswith("The island")
      and table["hintTurn"][1].startswith("Turn the phone")
      and "menuHint" not in table)
check("Desafío Diario localizado (0.8.1: botón sin descripción)",
      table["dailyChallenge"] == ("DESAFÍO DIARIO", "DAILY CHALLENGE")
      and not any(k in table for k in
                  ("dailyCard", "dailyLockedSuffix", "dailyRuleRapid",
                   "dailyRuleDoubleGravity", "dailyRuleSlowAttacks")))

section("2. Accesores localizados en la lógica (CombatLogic.swift)")
for token in ["func placeName(in language: GameLanguage)",
              "func enemyName(in language: GameLanguage)",
              "func mysteryLine(in language: GameLanguage)",
              "func freedLine(in language: GameLanguage)",
              "static func bossName(level: Int, in language: GameLanguage)",
              "static func difficultyName(",
              "static func title(in language: GameLanguage)",
              "func bestiaryEntry(_ level: Int, in language: GameLanguage)",
              "static func infoLine(for level: Int, in language: GameLanguage)",
              "static func trickLine(for level: Int, in language: GameLanguage)",
              "static func nextHint(after level: Int, in language: GameLanguage)",
              "static func sunLine(in language: GameLanguage)",
              "func segmentShadowsText(_ segment: Int, in language: GameLanguage)",
              "func shadowsFreedText(in language: GameLanguage)",
              "static func confirmationText(in language: GameLanguage)"]:
    check(f"existe {token.split('(')[0]}", token in combat)

section("3. Idioma: primera apertura, guardado y cambio en Ajustes")
store = {}
check("primera apertura (sin clave): hay que elegir idioma",
      C.LanguageStore.needs_choice(store)
      and C.LanguageStore.chosen(store) is None)
check("mientras no se elige, se pinta en español",
      C.LanguageStore.current(store) == "es")
C.LanguageStore.save(store, "en")
check("elegir English se guarda y ya no se pregunta",
      store == {"borikenIdioma": "en"}
      and not C.LanguageStore.needs_choice(store)
      and C.LanguageStore.current(store) == "en")
C.LanguageStore.save(store, "es")
check("cambiar en Ajustes a Español se guarda igual",
      C.LanguageStore.current(store) == "es")
check("valor guardado inválido = hay que elegir otra vez",
      C.LanguageStore.needs_choice({"borikenIdioma": "fr"})
      and C.LanguageStore.needs_choice({"borikenIdioma": 7}))
check("clave de idioma sincronizada Swift/espejo",
      '"borikenIdioma"' in loc and '"borikenIdioma"' in combat
      and C.GameKeys.LANGUAGE == "borikenIdioma")

section("4. Reseteo único 0.8.0")
old = {k: "x" for k in C.GameKeys.ALL_KEYS}
del old[C.GameKeys.RESET_080]           # viene de la 0.7.2: sin marca
old[C.GameKeys.LANGUAGE] = "en"         # ni idioma, pero si lo hubiera…
old["record"] = 12345
check("antes del reseteo: toca resetear", C.Reset080.should_reset(old))
check("el reseteo borra 11 claves de progreso + idioma y pone la marca",
      C.Reset080.apply_if_needed(old) is True
      and all(k not in old for k in C.Reset080.PROGRESS_KEYS)
      and C.GameKeys.LANGUAGE not in old
      and old[C.GameKeys.RESET_080] is True)
check("conserva sonido, vibración, sensibilidad y Desarrollador",
      all(old[k] == "x" for k in C.Reset080.PRESERVED_KEYS)
      and set(old) == set(C.Reset080.PRESERVED_KEYS) | {C.GameKeys.RESET_080})
check("tras el reseteo se pide idioma de nuevo",
      C.LanguageStore.needs_choice(old))
# Progreso nuevo tras el reseteo: la segunda apertura no lo toca.
old[C.GameKeys.NODES] = [1, 2, 3]
old[C.GameKeys.LANGUAGE] = "es"
old["record"] = 777
snapshot = dict(old)
check("segunda apertura: no resetea y el progreso nuevo sobrevive",
      C.Reset080.apply_if_needed(old) is False and old == snapshot)
fresh = {}
check("instalación nueva: reseteo sobre vacío, marca puesta, idioma pedido",
      C.Reset080.apply_if_needed(fresh) is True
      and fresh == {C.GameKeys.RESET_080: True}
      and C.LanguageStore.needs_choice(fresh))
check("claves del reseteo: 11 progreso, 4 conservadas, sin solape",
      len(C.Reset080.PROGRESS_KEYS) == 11
      and len(C.Reset080.PRESERVED_KEYS) == 4
      and not set(C.Reset080.PROGRESS_KEYS) & set(C.Reset080.PRESERVED_KEYS)
      and C.GameKeys.MINA_RECORD in C.Reset080.PROGRESS_KEYS
      and C.GameKeys.DAILY in C.Reset080.PROGRESS_KEYS)
prog = C.GameProgress()
check("primer nodo desbloqueado y brillando tras el reseteo",
      prog.can_play_node(1) and prog.next_playable_node() == 1
      and prog.available_node(0, "normal") == 1
      and prog.playable_nodes("normal") == [1])
check("claves de progreso (9, base de Reset080; sin borrado normal en UI 0.8.2) sin idioma ni marca",
      C.GameKeys.LANGUAGE not in C.GameKeys.NORMAL_WIPE_KEYS
      and C.GameKeys.RESET_080 not in C.GameKeys.NORMAL_WIPE_KEYS
      and len(C.GameKeys.NORMAL_WIPE_KEYS) == 9)
check("borrado de desarrollador sigue: 17 claves, todo fuera",
      len(C.GameKeys.ALL_KEYS) == 17
      and C.GameKeys.LANGUAGE in C.GameKeys.ALL_KEYS
      and C.GameKeys.RESET_080 in C.GameKeys.ALL_KEYS)
dev = {k: "x" for k in C.GameKeys.ALL_KEYS}
check("tras borrado total, la siguiente apertura pide idioma (reseteo sobre vacío)",
      C.DeveloperWipe.wipe(dev) and dev == {}
      and C.Reset080.apply_if_needed(dev) is True
      and C.LanguageStore.needs_choice(dev))
check("Reset080 sincronizado en el Swift",
      "enum Reset080" in combat and '"borikenReseteo080"' in combat
      and C.GameKeys.RESET_080 == "borikenReseteo080")

section("5. Checks verdes")
check("Normal/Hard verde, Caos violeta, vacío gris",
      C.GameProgress.check_color_name("normal") == "verde"
      and C.GameProgress.check_color_name("hard") == "verde"
      and C.GameProgress.check_color_name("chaos") == "violeta"
      and C.CheckStyle.color_name(False, "normal") == "vacio")
check("assets de check: check-verde / check-caos (verde filo violeta) / check-vacio",
      C.CheckStyle.asset_name(True, "normal") == "check-verde"
      and C.CheckStyle.asset_name(True, "hard") == "check-verde"
      and C.CheckStyle.asset_name(True, "chaos") == "check-caos"
      and C.CheckStyle.asset_name(False, "chaos") == "check-vacio")
check("tintes exactos y distinguibles (verde ≠ violeta ≠ gris)",
      C.CheckStyle.tint_rgb(True, "normal") == (0.22, 0.78, 0.38)
      and C.CheckStyle.tint_rgb(True, "chaos") == (0.62, 0.35, 0.95)
      and len({C.CheckStyle.GREEN_RGB, C.CheckStyle.VIOLET_RGB,
               C.CheckStyle.EMPTY_RGB}) == 3)
p2 = C.GameProgress(nodes_liberated={1}, nodes_hard_liberated={1},
                    nodes_chaos_liberated={1})
check("checkMark: hecho y color por dificultad",
      p2.check_mark(1, "normal") == (True, "verde")
      and p2.check_mark(1, "hard") == (True, "verde")
      and p2.check_mark(1, "chaos") == (True, "violeta")
      and p2.check_mark(2, "normal") == (False, "verde"))
check("CheckStyle sincronizado en el Swift",
      "enum CheckStyle" in combat and '"check-verde"' in combat
      and '"verde"' in combat)

section("6. Splash 0.8.2: sol dorado, brillo que cruza, sin Kukú")
for w, h in [(390, 844), (375, 667), (430, 932)]:
    lay = C.SplashSol.layout(w, h)
    check(f"{w}x{h}: banda de {lay['shine_from_x']:.0f} a "
          f"{lay['shine_to_x']:.0f} (fuera por los dos lados), "
          f"sol en ({lay['sun_center_x']:.0f},{lay['sun_center_y']:.0f})",
          lay["shine_from_x"] < -w / 2 and lay["shine_to_x"] > w / 2
          and abs(lay["sun_center_x"]) < w * 0.01
          and 0 < lay["sun_disc_radius"] < lay["sun_full_radius"] < w / 2)
check("brillo 0.45+1.10=1.55, total 2.70 s, saltable tocando",
      C.SplashSol.SHINE_START_SECONDS == 0.45
      and C.SplashSol.SHINE_DURATION_SECONDS == 1.10
      and abs(C.SplashSol.SHINE_START_SECONDS
              + C.SplashSol.SHINE_DURATION_SECONDS - 1.55) < 1e-9
      and C.SplashSol.TOTAL_SECONDS == 2.70
      and C.SplashSol.SKIPPABLE_BY_TAP)
check("sin Kukú ni co-quí en el splash (SplashKuku fuera de lógica y espejo)",
      "enum SplashKuku" not in combat and not hasattr(C, "SplashKuku")
      and "kukuCallSeconds" not in combat)
check("SplashSol sincronizado en el Swift, asset splash-sol",
      "enum SplashSol" in combat
      and "shineStartSeconds = 0.45" in combat
      and "shineDurationSeconds = 1.10" in combat
      and "totalSeconds = 2.70" in combat
      and C.SplashSol.BACKGROUND_ASSET == "splash-sol")

section("7. Sonido de botón de piedra")
wav_path = SWIFT / "Sounds" / "button-stone.wav"
check("button-stone.wav existe en el proyecto", wav_path.exists())
if wav_path.exists():
    with wave.open(str(wav_path)) as wf:
        frames, rate = wf.getnframes(), wf.getframerate()
        raw = wf.readframes(frames)
        params = (wf.getnchannels(), wf.getsampwidth())
    import struct
    vals = struct.unpack(f"<{frames}h", raw)
    peak = max(abs(v) for v in vals) / 32767
    check(f"wav corto y discreto: {frames/rate:.2f} s, {rate} Hz, "
          f"mono 16-bit, pico {peak:.2f}",
          params == (1, 2) and rate == 44100
          and 0.08 <= frames / rate <= 0.25 and 0.3 <= peak <= 0.6)
    check("b64 y chunks del sonido en su sitio",
          (ROOT / "AssetsBase64" / "button-stone.wav.b64").exists()
          and (ROOT / "assets-b64" / "button-stone.wav" / "chunk-000").exists())
check("constantes del sonido sincronizadas",
      C.ButtonStoneSound.RESOURCE_NAME == "button-stone"
      and C.ButtonStoneSound.VOLUME == 0.55
      and '"button-stone"' in combat)

section("8. Versión 0.8.2/14, bundle y balance 0.7.2 intacto")
yml = (ROOT / "project.yml").read_text()
check("project.yml: 0.8.2 / build 14, bundle intacto",
      'MARKETING_VERSION: "0.8.2"' in yml
      and 'CURRENT_PROJECT_VERSION: "14"' in yml
      and "PRODUCT_BUNDLE_IDENTIFIER: com.vankonig.proyectogravedad" in yml)
check("HP de jefes 0.7.2 intactos (Normal/Hard/Caos)",
      [C.spec(i).enemy_hp for i in range(1, 6)] == [240, 325, 410, 395, 310]
      and [C.hard_spec(i).enemy_hp for i in range(1, 6)]
          == [600, 505, 625, 480, 420]
      and [C.chaos_spec(i).enemy_hp for i in range(1, 6)]
          == [400, 375, 450, 400, 325])
check("HP de sombras 0.7.2 intactos",
      list(C.ShadowFight.HP_BY_SEGMENT) == [180, 240, 300, 300, 300]
      and list(C.ShadowFight.HP_HARD_BY_SEGMENT) == [240, 320, 400, 400, 400]
      and list(C.ShadowFight.HP_CHAOS_BY_SEGMENT) == [240, 300, 360, 360, 360])

print(f"\n{'=' * 70}")
print(f"RESULTADO: {_passed}/{_passed + _failed} casos pasan")
if _failures:
    print("FALLAN:", "; ".join(_failures))
raise SystemExit(0 if _failed == 0 else 1)
