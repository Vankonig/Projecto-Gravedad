#!/usr/bin/env python3
"""Borikén 0.8.1 (build 13) — auditoría de código fuente.

    python3 tools/auditoria_081.py

Sin toolchain iOS en esta máquina: esto NO compila Swift. Audita en
la fuente lo que William pidió tras la 0.8.0: cero detalles del
menú viejo en TODAS las pantallas, texto de pausa y mínimos de
menú, menú principal limpio, hit box = botón completo, splash
Kukú sin corazón ni texto «co-quí» con co-quí audible x2 y
saltable, y botones que se hunden con sonidito de piedra.

Un FALLA aquí es trabajo exacto para escena/push (ver
tools/INTEGRACION-081.md), no un fallo de la lógica pura: esa se
prueba en tools/test_081.py.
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
    """Quita comentarios de línea para no contar menciones históricas."""
    return re.sub(r"//.*", "", texto)


def funcion(texto, firma):
    """Cuerpo aproximado de una función: de su firma a la siguiente
    `func ` al mismo nivel (suficiente para auditar una pantalla)."""
    ini = texto.index(firma)
    resto = texto[ini + len(firma):]
    m = re.search(r"\n    func ", resto)
    return texto[ini:ini + len(firma) + (m.start() if m else len(resto))]


scene = leer("GameScene.swift")
menus = leer("GameSceneMenus.swift")
combat_scene = leer("GameSceneCombat.swift")
style = leer("MenuStyle.swift")
loc = leer("Localization.swift")
logic = leer("CombatLogic.swift")
menu_logic = leer("MenuLogic.swift")
escena = scene + menus
codigo = sin_comentarios(escena)

print("1. Cero detalles del menú viejo en todas las pantallas")
check("sin emoji candado en código de escena (candado piedra+oro)",
      "🔒" not in codigo and "makeLockIcon" in scene)
check("Bestiario sin flechas ‹ › de botón: medallones flecha-piedra-*",
      'text: "‹"' not in menus and 'text: "›"' not in menus
      and "makeArrowButton" in menus
      and "flecha-piedra-izquierda" in style
      and "flecha-piedra-derecha" in style)
check("sin tarjeta diaria ni descripción (dailyCard/menuHint fuera)",
      "dailyCard" not in codigo and "menuHint" not in codigo
      and "dailyRule" not in codigo)
check("sin fila de piedritas en idioma/principal/pausa/Bestiario",
      codigo.count("fragmentRow(") <= 1,  # solo la definición, si queda
      f"llamadas fragmentRow: {codigo.count('fragmentRow(')}")
check("sin coquí/retrato/info de Caona en menús (splash sí Kukú)",
      "caona-retrato" not in codigo and "caonaRole" not in sin_comentarios(loc)
      and "caona-celebra" not in sin_comentarios(menus),
      "caona-celebra sigue en GameSceneMenus (victoria)")
check("checks verdes y Caos verde filo violeta, sin dorado/violeta viejo",
      "check-dorado" not in codigo and "check-violeta" not in codigo
      and '"check-caos"' in logic and '"check-verde"' in logic)
check("panel contenido 85%x70% (cambiar no es agrandar)",
      "panelWidthFraction: CGFloat = 0.85" in style
      and "panelHeightFraction: CGFloat = 0.70" in style)

print("2. Texto legible: pausa y mínimos en todos los menús")
pausa = funcion(menus, "func showPause()")
check("pausa: primarios 19 y secundarios 17 a ancho completo (PauseLayout081)",
      "PauseLayout081" in pausa
      and "pausePrimarySize" in pausa and "pauseSecondarySize" in pausa
      and "width: 118" not in pausa and "fontSize: 13.5" not in pausa)
check("pausa sin fragmentos ni contador abajo",
      "fragmentRow" not in pausa and "fragmentsCount" not in pausa)
check("mínimos en MenuStyle: botón efectivo 15, nota 13.5, roles 16/14.5/13.5",
      "buttonFontMin: CGFloat = 15" in style
      and "noteFontMin: CGFloat = 13.5" in style
      and "minButtonSize" in style and "minBodySize" in style
      and "minNoteSize" in style)
# Literales de fuente en pantallas de menú: botón >= 16, etiqueta >= 13.5
# (excepción única: versión 12 en la esquina de la intro).
botones_malos = [(m.group(0), float(m.group(1)))
                 for m in re.finditer(r"fontSize: ([0-9.]+)", menus)
                 if float(m.group(1)) < 16]
check("ningún botón de menú bajo 16pt", not botones_malos,
      f"bajo mínimo: {botones_malos}")
etiquetas_malas = []
for m in re.finditer(r"makeLabel\([^)]*?size: ([0-9.]+)", menus, re.S):
    if float(m.group(1)) < 13.5 and float(m.group(1)) != 12:
        linea = menus[:m.start()].count("\n") + 1
        etiquetas_malas.append((linea, float(m.group(1))))
check("ninguna etiqueta de menú bajo 13.5pt (salvo versión intro)",
      not etiquetas_malas, f"bajo mínimo (línea, pt): {etiquetas_malas}")
check("auto-ajuste con suelo: xScale nunca bajo buttonFontMin reales",
      "MenuStyle.buttonFontMin / fontSize" in scene)

print("3. Menú principal limpio")
menu = funcion(menus, "func showMenu()")
check("5 botones normales centrados, Diario botón normal sin descripción",
      menu.count("makeButton(") == 1  # un bucle para los 5
      and '"btnDaily", .dailyChallenge' in menu
      and "dailyCard" not in menu and "ruleText" not in menu)
check("fuera gravity obeys y Fragmentos n de 5 del menú principal",
      "menuHint" not in menu and "fragmentsCount" not in menu
      and "fragmentRow" not in menu)
check("fragmentos quedan en mapa/victoria/Bestiario (fragmentsCount en uso)",
      "fragmentsCount" in codigo,
      "fragmentsCount sin uso en escena: enseñar en Bestiario o mapa")

print("4. Hit box completo en todos los botones")
check("buttonHit por rectángulo registrado, no por nodes(at:)/alfa",
      "registerHit" in scene
      and "nodes(at:" not in sin_comentarios(
          funcion(scene, "func buttonHit(at point: CGPoint)"))
      and "abs(local.x) <= w / 2" in scene
      and "abs(local.y) <= h / 2" in scene)
for nombre, firma in [("makeButton", "func makeButton("),
                      ("makeArrowButton", "func makeArrowButton("),
                      ("makeCircleButton", "func makeCircleButton(")]:
    check(f"{nombre} registra su rectángulo entero",
          "registerHit" in funcion(scene, firma))
check("mapa: nodos sombra y filas de tramo registran hit",
      menus.count("registerHit") >= 2,
      f"registerHit en menús: {menus.count('registerHit')}")
check("intro: botón TOCA PARA EMPEZAR + toque en cualquier parte",
      '"btnPressStart"' in menus and "case .title:" in scene
      and 'handleMenuButton("btnPressStart")' in scene)
check("mínimo táctil 44pt en registerHit y en MenuHitGeometry",
      "max(width, 44)" in scene and "max(height, 44)" in scene
      and "minTouchHeight = 44.0" in menu_logic)

print("5. Splash Kukú sin corazón, co-quí x2 audible, saltable")
splash = funcion(menus, "func showSplash()")
check("splash con SplashKuku, fondo y poses brinca/aterriza",
      "SplashKuku.layout" in splash and "splash-fondo" in splash
      and "kuku-splash-brinca" in splash
      and "kuku-splash-aterriza" in splash)
check("sin corazón cayendo ni esquirlas en el splash",
      "fragmento-corazon" not in splash and "shard" not in splash
      and "SplashHeart" not in codigo)
check("co-quí audible x2 con coqui.wav, sin texto escrito",
      splash.count('play("coqui"') == 2
      and "co-quí" not in sin_comentarios(splash)
      and ".kukuCall:" not in loc)
check("splash saltable tocando (estado .splash en touchesBegan)",
      "case .splash:" in scene and "totalSeconds" in splash)
check("splash sol guardado en concepts/, no usado en escena",
      (ROOT / "concepts" / "0.8.1" / "splash-sol-guardado.webp").exists()
      and "splash-sol" not in codigo)
for asset in ["splash-fondo", "kuku-splash-brinca", "kuku-splash-aterriza",
              "flecha-piedra-izquierda", "flecha-piedra-derecha"]:
    check(f"asset {asset} instalado (xcassets + b64)",
          (SWIFT / "Assets.xcassets" / f"{asset}.imageset").is_dir()
          and ((ROOT / "AssetsBase64" / f"{asset}.png.b64").exists()
               or (ROOT / "AssetsBase64" / f"{asset}.jpg.b64").exists()))

print("6. Botones se hunden + sonidito de piedra en todos los menús")
press = funcion(scene, "func pressFeedback(")
check("hundimiento: btnInner baja 2pt y encoge a 0.94, hit no se mueve",
      "btnInner" in press and "moveBy(x: 0, y: -2" in press
      and "scale(to: 0.94" in press)
check("pressFeedback en menú, intro y HUD (touchesBegan)",
      scene.count("pressFeedback(hit.node)") >= 3)
check("sonidito de piedra en acciones de menú (playStone)",
      menus.count("playStone()") >= 20
      and "ButtonStoneSound" in scene)
hud = funcion(scene, "func handleHUDButton(")
check("sonidito de piedra también en botones HUD (giro/línea/pausa)",
      hud.count("playStone()") >= 3,
      f"playStone en handleHUDButton: {hud.count('playStone()')}")

print("7. Versión, bundle y llaves")
yml = (ROOT / "project.yml").read_text()
check("bundle y versión 0.8.1 build 13",
      "com.vankonig.proyectogravedad" in yml
      and 'MARKETING_VERSION: "0.8.1"' in yml
      and 'CURRENT_PROJECT_VERSION: "13"' in yml)
for nombre in ["GameScene.swift", "GameSceneMenus.swift", "MenuLogic.swift",
               "MenuStyle.swift", "Localization.swift", "CombatLogic.swift"]:
    texto = leer(nombre)
    limpio = re.sub(r'"(?:[^"\\]|\\.)*"', '""', texto)
    limpio = re.sub(r"//.*", "", limpio)
    check(f"llaves y paréntesis balanceados en {nombre}",
          limpio.count("{") == limpio.count("}")
          and limpio.count("(") == limpio.count(")"),
          f"{{}} {limpio.count('{')}/{limpio.count('}')} "
          f"() {limpio.count('(')}/{limpio.count(')')}")

print(f"\nRESULTADO AUDITORÍA 0.8.1: {pasadas}/{pasadas + falladas} casos pasan")
if fallos:
    print("Fallan:", "; ".join(fallos))
sys.exit(1 if falladas else 0)
