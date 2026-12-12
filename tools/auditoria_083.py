#!/usr/bin/env python3
"""Borikén 0.8.3 (build 15) — auditoría de código fuente.

    python3 tools/auditoria_083.py

Sin toolchain iOS: esto NO compila Swift. Audita el feedback de
William (foto del mapa Adventure): contadores blancos «0/10» por
animal, ADVENTURE fuera del recuadro, volver que diga Back/Atrás
en todos los menús secundarios, nodos como tabletas de piedra,
brillo del splash solo sobre el sol, las 3 sugerencias
aprobadas (iconitos del menú principal, sonido de nodo bloqueado,
boss que despierta a 10/10) y §6 (botones del juego en piedra y
marco del portrait de Caona). Contrato en tools/INTEGRACION-083.md.

Secciones 1-2 (lógica pura + localización) deben ir verdes ya.
Sección 3 es la ESCENA: cada FALLA ahí es trabajo exacto pendiente
de integración, no un fallo de la lógica, que se prueba en
tools/test_083.py.
"""
import hashlib
import pathlib
import re
import sys
import wave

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
combat = leer("GameSceneCombat.swift")
loc = leer("Localization.swift")
logic = leer("CombatLogic.swift")
menu_logic = leer("MenuLogic.swift")
sound = leer("SoundEngine.swift")
escena = scene + menus
codigo = sin_comentarios(escena)
codigo_juego = sin_comentarios(scene + combat)

print("1. Lógica pura 083 (debe ir verde ya)")
check("MapLayout083 en MenuLogic.swift con las constantes del contrato",
      "enum MapLayout083" in menu_logic
      and all(s in menu_logic for s in [
          "titleCenterX = 0.0", "titleY = 208.0", "titleFontSize = 28.0",
          "shadowsY = 178.0", "shadowsFontSize = 15.5",
          "hasSegmentCounters = false", "rowsTopY = 164.0",
          "expandedRowHeight = 176.0", "closedRowHeight = 40.0",
          "rowsBottomY = -184.0", "backWidth = 160.0",
          "backY = -208.0", 'backTexture = "boton-piedra"',
          "tabletWidth = 46.0", "tabletHeight = 40.0",
          "tabletHitWidth = 46.0", "tabletHitHeight = 44.0",
          "closedNameMaxWidth = 137.0"]))
check("MainMenuIcon083: 5 pares botón->icono y medidas -88/16/+14",
      "enum MainMenuIcon083" in menu_logic
      and all(f'("{b}", "{i}")' in menu_logic for b, i in [
          ("btnPlay", "compass"), ("btnFree", "pick"),
          ("btnBestiary", "paw"), ("btnDaily", "sun"),
          ("btnSettings", "gear")])
      and "iconCenterX = -88.0" in menu_logic
      and "iconRadius = 16.0" in menu_logic
      and "labelShiftX = 14.0" in menu_logic)
check("GameButtonStyle083: medallón radio 21, hit 48x48, filo "
      "grueso 3.0, anillo 17.5, glifo 21, rombitos 6 a ±18.5, "
      "+LÍNEA losa 92x44",
      "enum GameButtonStyle083" in menu_logic
      and all(s in menu_logic for s in [
          'buttonNames = ["btnCCW", "btnCW", "btnPause"]',
          "drawnRadius = 21.0", "hitWidth = 48.0",
          "hitHeight = 48.0", "goldBorderWidth = 3.0",
          "innerRingRadius = 17.5", "innerRingWidth = 1.2",
          "glyphSize = 21.0", "diamondSize = 6.0",
          "diamondOffsetY = 18.5", "lineButtonWidth = 92.0",
          "lineButtonHeight = 44.0", "lineButtonFontSize = 16.0"]))
check("CaonaFrame083: marco 1.22x1.24 (crece ~5-6pt/lado, techo "
      "7), disco 0.06/0.55, rombitos 0.11/0.55, plinto "
      "0.92x0.12 a -0.56, tamaños 44/56/52/56",
      "enum CaonaFrame083" in menu_logic
      and all(s in menu_logic for s in [
          "portraitSizes = [44.0, 56.0, 52.0, 56.0]",
          "frameWidthRatio = 1.22", "frameHeightRatio = 1.24",
          "maxGrowthPerSide = 7.0", "discRadiusRatio = 0.06",
          "discCenterYRatio = 0.55", "diamondDiagonalRatio = 0.11",
          "diamondCenterXRatio = 0.55", "plinthWidthRatio = 0.92",
          "plinthHeightRatio = 0.12", "plinthCenterYRatio = -0.56",
          "static func frameSize(portraitSize: Double)"]))
check("sin segmentShadowsText en la lógica; conteo por tramo sigue",
      "segmentShadowsText" not in logic
      and "func segmentSpawnCount" in logic
      and "func shadowsFreedText" in logic)
check("splash: shineOnName=false y brillo del disco intacto",
      "shineOnName = false" in logic
      and "shineStartSeconds = 0.45" in logic
      and "shineDurationSeconds = 1.10" in logic
      and "totalSeconds = 2.70" in logic
      and "skippableByTap = true" in logic)
check("LockedStoneSound junto a ButtonStoneSound (locked-stone, 0.6)",
      "enum LockedStoneSound" in logic
      and 'resourceName = "locked-stone"' in logic
      and "volume = 0.6" in logic
      and "enum ButtonStoneSound" in logic)
check("bossReady en la lógica (segmentState, solo a 10/10)",
      "bossReady: canChallengeBoss" in logic)
check("mute: SoundEngine.play guarda enabled antes de sonar",
      "guard enabled else { return }" in sound)
locked = SWIFT / "Sounds" / "locked-stone.wav"
if locked.exists():
    with wave.open(str(locked)) as wv:
        dur = wv.getnframes() / wv.getframerate()
    hashes = {n: hashlib.sha256((SWIFT / "Sounds" / n).read_bytes())
              .hexdigest()
              for n in ("locked-stone.wav", "button-stone.wav",
                        "denied.wav")}
    check(f"locked-stone.wav existe, dura {dur:.2f}s (0.2-0.4) y su "
          "hash difiere de button-stone/denied",
          0.2 <= dur <= 0.4 and len(set(hashes.values())) == 3)
else:
    check("locked-stone.wav existe en ProyectoGravedad/Sounds", False,
          "aún no instalado por el coordinador (rojo exacto §5.2)")

print("2. Localización 083 (debe ir verde ya)")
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
check("176 claves (180-5+1), enum = tabla",
      len(enum_keys) == len(table) == 176
      and sorted(enum_keys) == sorted(table))
check("clave única .back = Atrás/Back",
      table.get("back") == ("Atrás", "Back"))
check("fuera backToMenu/backToMap/backToTitle/titleButton/"
      "shadowsFreedSegment de la tabla",
      not any(k in table for k in ["backToMenu", "backToMap",
                                   "backToTitle", "titleButton",
                                   "shadowsFreedSegment"]))
check("mapButton se queda (Mapa/Map) y sin «{0}/10», con «{0}/50»",
      table.get("mapButton") == ("Mapa", "Map")
      and not any("{0}/10" in es + en for es, en in table.values())
      and table.get("shadowsFreedGlobal")
      == ("Sombras liberadas: {0}/50", "Shadows freed: {0}/50"))
yml = (ROOT / "project.yml").read_text()
check("project.yml 0.8.3 build 15, bundle intacto",
      'MARKETING_VERSION: "0.8.3"' in yml
      and 'CURRENT_PROJECT_VERSION: "15"' in yml
      and "com.vankonig.proyectogravedad" in yml)

print("3. Escena (cada FALLA = integración exacta, ver INTEGRACION-083)")
check("escena sin segmentShadowsText (fuera contadores por animal)",
      "segmentShadowsText" not in codigo,
      "showMap sigue pintando el contador blanco por tramo")
check("escena sin backToMenu/backToMap/backToTitle/titleButton",
      not any(k in codigo for k in ["backToMenu", "backToMap",
                                    "backToTitle", "titleButton"]),
      "quedan claves de volver viejas en la escena")
for pantalla, firma in [
        ("mapa", "func showMap()"),
        ("Ajustes", "func showSettings()"),
        ("Bestiario", "func showBestiary()"),
        ("dificultad", "func showDifficulty(level: Int)"),
        ("intro de nivel", "func showLevelIntro("),
        ("derrota", "func showCombatDefeat("),
        ("fin de la Mina", "func showGameOver(")]:
    check(f"{pantalla}: volver dice Back/Atrás con tx(.back)",
          "tx(.back)" in sin_comentarios(funcion(menus, firma)),
          f"{firma} aún no usa tx(.back)")
ajustes = sin_comentarios(funcion(menus, "func showSettings()"))
check("tecla Desarrollador dice Back/Atrás (sin «‹», tx(.back) x2)",
      '"‹"' not in ajustes and ajustes.count("tx(.back)") >= 2,
      "la tecla «‹» del teclado Desarrollador sigue sin renombrar")
victoria = sin_comentarios(funcion(menus, "func showCombatVictory("))
check("mapButton solo en la pareja Mapa/Rejugar de victoria",
      codigo.count("tx(.mapButton)") == 1
      and "tx(.mapButton)" in victoria,
      f"tx(.mapButton) aparece {codigo.count('tx(.mapButton)')} veces")
mapa = funcion(menus, "func showMap()")
check("mapa con MapLayout083 aplicado en showMap",
      "MapLayout083" in mapa
      and "MapLayout083.titleY" in mapa
      and "MapLayout083.shadowsY" in mapa
      and "MapLayout083.backY" in mapa,
      "showMap sigue con MapLayout082/números 082")
nodo = funcion(menus, "func mapShadowNode(")
check("tabletas de piedra: sin SKShapeNode(circleOfRadius: 19) "
      "en mapShadowNode, losa 46x40 con hit 46x44",
      "circleOfRadius: 19" not in nodo
      and ("drawnSlab(width: 46, height: 40" in sin_comentarios(nodo)
           or "MapLayout083.tabletWidth" in sin_comentarios(nodo))
      and ("registerHit(node, width: 46, height: 44)"
           in sin_comentarios(nodo)
           or "MapLayout083.tabletHitWidth" in sin_comentarios(nodo)),
      "mapShadowNode sigue con el circulito negro de borde fino")
splash = funcion(menus, "func showSplash()")
splash_codigo = sin_comentarios(splash)
check("splash sin banda/elipse del nombre (sin nombreCentroY/"
      "elipseNombre) y con la banda del disco",
      "nombreCentroY" not in splash_codigo
      and "elipseNombre" not in splash_codigo
      and "bandaBrillo(mascara: disco" in splash_codigo
      and splash_codigo.count("bandaBrillo(") == 2,
      "showSplash sigue con la banda sobre VANKONIG STUDIOS")
menu = sin_comentarios(funcion(menus, "func showMenu()"))
check("iconitos de piedra en los 5 botones de showMenu "
      "(brújula/pico/huella/sol/engranaje en x=-88, etiqueta +14)",
      "MainMenuIcon083.iconByButton" in menu
      and all(glifo in menu for glifo in [
          '"compass": .brujula', '"pick": .pico',
          '"paw": .huella', '"sun": .sol',
          '"gear": .engranaje'])
      and "makeMenuMedallion(kind)" in menu
      and "MainMenuIcon083.iconCenterX" in menu
      and "MainMenuIcon083.labelShiftX" in menu
      and '"btnInner"' in menu,
      "showMenu aún no pinta los 5 iconitos de MainMenuIcon083")
handler = sin_comentarios(funcion(menus, "func handleMenuButton("))
check("sonido bloqueado: locked-stone en nodo/boss/tramo bloqueado "
      "y piedra normal (playStone) en disponible",
      handler.count('"locked-stone"') >= 3
      and "LockedStoneSound" in handler
      and "playStone()" in handler,
      f"locked-stone aparece {handler.count(chr(34) + 'locked-stone' + chr(34))} "
      "veces en handleMenuButton (hacen falta 3: nodo, tramo, boss)")
mapa_codigo = sin_comentarios(mapa)
check("boss despierta a 10/10: resplandor violeta + pulso en bossReady",
      "bossReady" in mapa_codigo
      and "pulseNode(med)" in mapa_codigo
      and any(w in mapa_codigo for w in
              ["resplandor", "halo", "aura", "glow", "violeta"]),
      "showMap pulsa el medallón pero aún sin resplandor violeta "
      "detrás en bossReady")
# §6: botones del juego en piedra + marco del portrait de Caona.
circulo = sin_comentarios(funcion(scene, "func makeCircleButton("))
anchos_filo = [float(x) for x in
               re.findall(r"lineWidth = ([0-9.]+)", circulo)]
check("makeCircleButton medallón de piedra: btnInner, disco "
      "piedra, filo de oro grueso (>=2.8 o GameButtonStyle083), "
      "anillo interior, rombitos arriba/abajo, glifo >=20, "
      "hit 48x48, sin el circulito plano viejo (filo 2.2 sin "
      "rombitos)",
      '"btnInner"' in circulo
      and "fillColor = piedra" in circulo
      and ("GameButtonStyle083.goldBorderWidth" in circulo
           or any(w >= 2.8 for w in anchos_filo))
      and any(w in circulo for w in
              ["innerRing", "anillo", "filo"])
      and any(w in circulo.lower() for w in
              ["rombo", "diamond", "GameButtonStyle083.diamond"])
      and ("GameButtonStyle083.glyphSize" in circulo
           or any(int(s) >= 20 for s in
                  re.findall(r"makeLabel\(text, size: (\d+)", circulo)))
      and ("registerHit(node, width: 48, height: 48)" in circulo
           or "GameButtonStyle083.hit" in circulo)
      and not ("lineWidth = 2.2" in circulo
               and "rombo" not in circulo.lower()
               and "diamond" not in circulo.lower()),
      "makeCircleButton sigue circulito plano: filo 2.2, glifo 19, "
      "sin rombitos (ver §6.1)")
check("btnCCW/btnCW/btnPause nacen de makeCircleButton con "
      "glifos ↺/↻/❚❚",
      all(s in codigo_juego for s in [
          'makeCircleButton(name: "btnCCW", text: "↺")',
          'makeCircleButton(name: "btnCW", text: "↻")',
          'makeCircleButton(name: "btnPause", text: "❚❚")']))
boton = sin_comentarios(funcion(scene, "func makeButton("))
check("btnLine sigue losa de piedra: makeButton 92x44 a 16pt y "
      "makeButton cae a drawnSlab (piedra+oro) en estrechos",
      'makeButton(name: "btnLine"' in codigo_juego
      and "width: 92, height: 44, fontSize: 16" in codigo_juego
      and "drawnSlab(width: width, height: height" in boton)
llamadas_caona = sorted(
    float(x) for x in
    re.findall(r"setCaonaPortraitSize\(([0-9.]+)\)", codigo_juego))
directas_caona = codigo_juego.count("caonaSprite.size =")
helper_caona = (sin_comentarios(funcion(scene,
                                        "func setCaonaPortraitSize("))
                if "func setCaonaPortraitSize(" in scene else "")
check("setCaonaPortraitSize definido y usado en los 4 sitios "
      "(44 combate vertical, 56 lateral, 52/56 Mina), sin "
      "asignaciones directas de caonaSprite.size fuera del helper",
      bool(helper_caona)
      and llamadas_caona == [44, 52, 56, 56]
      and directas_caona <= 1
      and (directas_caona == 0
           or "caonaSprite.size =" in helper_caona),
      f"llamadas={llamadas_caona}, directas={directas_caona}: "
      "siguen los 4 caonaSprite.size directos (ver §6.2)")
marco_add = re.search(
    r"caonaWrap\.addChild\((\w*(?:[Mm]arco|[Ff]rame)\w*)\)",
    codigo_juego)
react_add = codigo_juego.find("caonaWrap.addChild(caonaReactNode)")
check("marco de Caona en caonaWrap detrás de caonaReactNode "
      "(añadido antes o con zPosition menor): las reacciones "
      "mueven el portrait, el marco se queda",
      marco_add is not None and react_add >= 0
      and (marco_add.start() < react_add
           or re.search(r"\w*(?:[Mm]arco|[Ff]rame)\w*\.zPosition"
                        r" = -", codigo_juego) is not None),
      "caonaWrap aún no tiene marco detrás de caonaReactNode "
      "(ver §6.2)")
juego_lower = codigo_juego.lower()
check("diseño del marco presente: tableta/arco de piedra con "
      "disco dorado, rombitos y plinto, medido con CaonaFrame083",
      "CaonaFrame083" in codigo_juego
      and any(w in juego_lower for w in ["disco", "disc"])
      and any(w in juego_lower for w in ["rombo", "diamond"])
      and any(w in juego_lower for w in ["plinto", "plinth"])
      and any(w in juego_lower for w in
              ["tableta", "arco", "arquead"]),
      "falta el diseño del marco (disco/rombitos/plinto) o no "
      "usa CaonaFrame083 (ver §6.2)")
check("arte de Caona intacto: 3 reacciones normal/dolor/"
      "celebración sobre caonaReactNode",
      all(s in codigo_juego for s in [
          '"caona-normal"', '"caona-dolor"', '"caona-celebra"',
          "caonaReactNode.addChild(caonaSprite)"]))
usadas = set(re.findall(r"tx\(\.(\w+)", escena)) | \
    set(re.findall(r"L10n\.t\(\.(\w+)", escena)) | \
    set(g for par in re.findall(r"tx\([^)]*\? \.(\w+) : \.(\w+)\)", escena)
        for g in par)
check(f"claves L10n usadas en escena existen ({len(usadas)} usadas)",
      usadas <= set(enum_keys),
      f"faltan (borradas en 0.8.3): {sorted(usadas - set(enum_keys))}")
check("fallback de versión en intro actualizado a 0.8.3",
      '?? "0.8.3"' in menus and '?? "0.8.2"' not in menus,
      "showTitle sigue con fallback 0.8.2")
for nombre in ["GameScene.swift", "GameSceneMenus.swift",
               "GameSceneCombat.swift", "MenuLogic.swift",
               "Localization.swift", "CombatLogic.swift"]:
    texto = leer(nombre)
    limpio = re.sub(r'"(?:[^"\\]|\\.)*"', '""', texto)
    limpio = re.sub(r"//.*", "", limpio)
    check(f"llaves y paréntesis balanceados en {nombre}",
          limpio.count("{") == limpio.count("}")
          and limpio.count("(") == limpio.count(")"),
          f"{{}} {limpio.count('{')}/{limpio.count('}')} "
          f"() {limpio.count('(')}/{limpio.count(')')}")

print(f"\nRESULTADO AUDITORÍA 0.8.3: {pasadas}/{pasadas + falladas} casos pasan")
if fallos:
    print("Fallan (escena pendiente, ver INTEGRACION-083.md):",
          "; ".join(fallos))
sys.exit(1 if falladas else 0)
