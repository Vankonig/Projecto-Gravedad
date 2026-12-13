#!/usr/bin/env python3
"""Borikén 0.8.2 (build 14) — auditoría de código fuente.

    python3 tools/auditoria_082.py

Sin toolchain iOS: esto NO compila Swift. Audita el feedback de
William (fotos Bestiary/Settings): botón Menu viejo, letras de
abajo en Settings, 2 opciones de borrar, menús sin centralizar
con títulos fuera del recuadro, BORIKÉN en el menú principal y
splash del sol dorado con brillo que cruza.

Secciones 1-2 (lógica pura + localización) deben ir verdes ya.
Sección 3 es la ESCENA: cada FALLA ahí es trabajo exacto pendiente
de integración (contrato en tools/INTEGRACION-082.md), no un fallo
de la lógica, que se prueba en tools/test_082.py.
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


scene = leer("GameScene.swift")
menus = leer("GameSceneMenus.swift")
style = leer("MenuStyle.swift")
loc = leer("Localization.swift")
logic = leer("CombatLogic.swift")
menu_logic = leer("MenuLogic.swift")
escena = scene + menus
codigo = sin_comentarios(escena)

print("1. Lógica pura 082 (debe ir verde ya)")
for nombre in ["MenuPanel082", "MenuCentering082", "MenuTextWidth082",
               "MainMenuLayout082", "SettingsLayout082", "BestiaryLayout082",
               "PauseLayout082", "LanguageLayout082", "DifficultyLayout082",
               "MapLayout082", "VictoryLayout082", "DefeatLayout082",
               "LevelIntroLayout082", "GameOverLayout082"]:
    check(f"{nombre} en MenuLogic.swift", f"enum {nombre}" in menu_logic)
check("marco interior conservador: 64 arriba/abajo, ±124 lados",
      "frameVerticalInset = 64.0" in menu_logic
      and "contentHalfWidth = 124.0" in menu_logic
      and "visualHeightMax = 590.8" in menu_logic)
check("splash sol: SplashSol con brillo 0.45+1.10, total 2.70, saltable",
      "enum SplashSol" in logic
      and "shineStartSeconds = 0.45" in logic
      and "shineDurationSeconds = 1.10" in logic
      and "totalSeconds = 2.70" in logic
      and "skippableByTap = true" in logic
      and '"splash-sol"' in logic)
check("sin SplashKuku/SplashHeart en lógica (Kukú sigue en el juego)",
      "enum SplashKuku" not in logic and "enum SplashHeart" not in logic
      and "kukuCallSeconds" not in logic)
check("un solo borrado en lógica: DeveloperWipe corto, sin nota",
      'confirmationText = "¿Seguro? Toca otra vez"' in logic
      and ".developerWipeNote" not in logic
      and "keysToDelete = GameKeys.allKeys" in logic)
check("normalWipeKeys conservado solo como base de Reset080",
      "static let normalWipeKeys" in logic
      and "GameKeys.normalWipeKeys" in logic)

print("2. Localización 082 (debe ir verde ya)")
enum_block = loc[loc.index("enum L10nKey"):loc.index("enum L10n {")]
enum_keys = []
for line in enum_block.splitlines():
    line = line.strip()
    if line.startswith("case "):
        enum_keys += [k.strip() for k in line[5:].split(",")]
table = {}
for m in re.finditer(r'\.(\w+): \("((?:[^"\\]|\\.)*)", "((?:[^"\\]|\\.)*)"\)',
                     loc):
    table[m.group(1)] = (m.group(2), m.group(3))
check("176 claves (0.8.3 supersede), enum = tabla",
      len(enum_keys) == len(table) == 176
      and sorted(enum_keys) == sorted(table))
check("fuera deleteProgress*/developerWipeNote de la tabla",
      not any(k in table for k in ["deleteProgress",
                                   "deleteProgressConfirm",
                                   "deleteProgressNote",
                                   "developerWipeNote"]))
check("volver sin «‹» y único en 0.8.3: Atrás/Back (.back)",
      table.get("back") == ("Atrás", "Back")
      and not any(k in table for k in ["backToMenu", "backToMap",
                                       "backToTitle", "titleButton"])
      and not any("‹" in es + en for es, en in table.values()))
check("borrado corto ES/EN que cabe en 248",
      table.get("developerWipe") == ("Borrar todo", "Delete everything")
      and table.get("developerWipeConfirm")
      == ("¿Seguro? Toca otra vez", "Sure? Tap again"))
yml = (ROOT / "project.yml").read_text()
check("project.yml 0.8.6 build 18, bundle intacto",
      'MARKETING_VERSION: "0.8.6"' in yml
      and 'CURRENT_PROJECT_VERSION: "18"' in yml
      and "com.vankonig.proyectogravedad" in yml)
check("asset splash-sol instalado (xcassets)",
      (SWIFT / "Assets.xcassets" / "splash-sol.imageset").is_dir())

print("3. Escena pendiente (cada FALLA = integración exacta, ver INTEGRACION-082)")
menu = funcion(menus, "func showMenu()")
check("principal sin título BORIKÉN y con MainMenuLayout082",
      '"BORIKÉN"' not in menu and "MainMenuLayout082" in menu,
      "showMenu sigue con makeLabel BORIKÉN y centros 081")
settings = funcion(menus, "func showSettings()")
check("Ajustes con SettingsLayout082: título dentro, 6 botones",
      "SettingsLayout082" in settings,
      "showSettings sigue título y=216 y 7 botones")
check("Ajustes sin borrado normal ni nota inferior (un solo borrado)",
      "deleteProgress" not in codigo and "developerWipeNote" not in codigo
      and "btnDelete" not in settings,
      "siguen btnDelete/deleteProgressNote en escena")
check("sin deleteArmed en escena (solo devWipeArmed, doble confirmación)",
      "deleteArmed" not in codigo,
      "deleteArmed sigue en GameScene/GameSceneMenus")
bestiary = funcion(menus, "func showBestiary()")
check("Bestiario con BestiaryLayout082: título dentro, fila Menú 128",
      "BestiaryLayout082" in bestiary,
      "showBestiary sigue título y=216 y fila y=-196")
splash = funcion(menus, "func showSplash()")
check("splash sol: SplashSol + splash-sol + brillo que cruza",
      "SplashSol.layout" in splash and "splash-sol" in splash
      and "shineStartSeconds" in splash,
      "showSplash sigue SplashKuku/splash-fondo")
check("splash sin Kukú ni co-quí (fuera poses y play coqui)",
      "kuku-splash" not in splash and "SplashKuku" not in codigo
      and 'play("coqui"' not in splash)
for pantalla, firma, layout in [
        ("pausa", "func showPause()", "PauseLayout082"),
        ("idioma", "func showLanguage()", "LanguageLayout082"),
        ("dificultad", "func showDifficulty(level: Int)",
         "DifficultyLayout082"),
        ("mapa", "func showMap()", "MapLayout085"),  # 0.8.4 supersede
        ("victoria", "func showCombatVictory(", "VictoryLayout082"),
        ("derrota", "func showCombatDefeat(", "DefeatLayout082"),
        ("intro de nivel", "func showLevelIntro(", "LevelIntroLayout082"),
        ("fin de Mina", "func showGameOver(", "GameOverLayout082")]:
    check(f"{pantalla} centralizada con {layout}",
          layout in funcion(menus, firma),
          f"{firma} sigue con números 081")
# Claves L10n usadas en escena existen (deleteProgress* ya no existen).
usadas = set(re.findall(r"tx\(\.(\w+)", escena)) | \
    set(re.findall(r"L10n\.t\(\.(\w+)", escena)) | \
    set(g for par in re.findall(r"tx\([^)]*\? \.(\w+) : \.(\w+)\)", escena)
        for g in par)
check(f"claves L10n usadas en escena existen ({len(usadas)} usadas)",
      usadas <= set(enum_keys),
      f"faltan (borradas en 0.8.2): {sorted(usadas - set(enum_keys))}")
check("fallback de versión en intro actualizado a 0.8.6",
      '?? "0.8.6"' in menus and '?? "0.8.2"' not in menus,
      "showTitle sigue con fallback 0.8.2")
botones_malos = [(m.group(0), float(m.group(1)))
                 for m in re.finditer(r"fontSize: ([0-9.]+)", menus)
                 if float(m.group(1)) < 16]
check("ningún botón de menú bajo 16pt (volver Mapa/Título incluidos)",
      not botones_malos, f"bajo mínimo: {botones_malos}")
check("panel contenido 85%x70% y textura solo desde 150",
      "panelWidthFraction: CGFloat = 0.85" in style
      and "panelHeightFraction: CGFloat = 0.70" in style
      and "buttonTextureMinWidth: CGFloat = 150" in style)
for nombre in ["GameScene.swift", "GameSceneMenus.swift", "MenuLogic.swift",
               "Localization.swift", "CombatLogic.swift"]:
    texto = leer(nombre)
    limpio = re.sub(r'"(?:[^"\\]|\\.)*"', '""', texto)
    limpio = re.sub(r"//.*", "", limpio)
    check(f"llaves y paréntesis balanceados en {nombre}",
          limpio.count("{") == limpio.count("}")
          and limpio.count("(") == limpio.count(")"),
          f"{{}} {limpio.count('{')}/{limpio.count('}')} "
          f"() {limpio.count('(')}/{limpio.count(')')}")

print(f"\nRESULTADO AUDITORÍA 0.8.2: {pasadas}/{pasadas + falladas} casos pasan")
if fallos:
    print("Fallan (escena pendiente, ver INTEGRACION-082.md):",
          "; ".join(fallos))
sys.exit(1 if falladas else 0)
