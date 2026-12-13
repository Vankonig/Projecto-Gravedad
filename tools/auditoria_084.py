#!/usr/bin/env python3
"""Borikén 0.8.4 (build 16) — auditoría de código fuente.

    python3 tools/auditoria_084.py

Sin toolchain iOS: esto NO compila Swift. Audita el feedback de
William (fotos de la 0.8.3): placa/sombra negra detrás de panel,
botones, flechas, medallones del juego y marco de Caona; iconitos
y candado del menú principal (Daily bloqueado ahora más oscuro,
alfa 0.55, con golpe sordo de piedra al tocarlo); mapa Adventure
centrado dentro del recuadro sin contador de sombras ni texto de
«el jefe se reta con 10/10»; botones piedra en Free
Mode/Adventure/Daily; brillo del splash solo sobre el sol.

Secciones 1-2 (lógica pura + localización) deben ir verdes ya.
Sección 3 es la ESCENA: cada FALLA ahí es trabajo exacto pendiente
de integración, no un fallo de la lógica, que se prueba en
tools/test_084.py.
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


def const_swift(texto, nombre, valor):
    """`static let nombre = valor` tolerando 0 frente a 0.0."""
    patron = (r"static let " + re.escape(nombre) + r" = "
              + re.escape(str(valor)).replace(r"\.0$", r"(?:\.0)?")
              + r"(?![\d.])")
    return re.search(patron, texto) is not None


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

print("1. Lógica pura 084 (debe ir verde ya)")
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
          if not const_swift(menu_logic, n, v)]
check("MapLayout084 en MenuLogic.swift con las constantes del contrato "
      "(bloque [224,-222], filas 184..-172, Back y=-202, cabecera "
      "±111.5, cerrado ±121.5)",
      "enum MapLayout084" in menu_logic and not faltan
      and "hasShadowsCounter = false" in menu_logic
      and "hasBossNeedsText = false" in menu_logic
      and "tabletColumnXs = [-98.0, -49.0, 0.0, 49.0, 98.0]"
          in menu_logic
      and "tabletRowYs = [6.0, -38.0]" in menu_logic,
      f"faltan o difieren: {faltan}")
check("MainMenuLayout084: hasIcons=false, hasDailyLock=false, "
      "dailyLockedAlpha=0.55, labelShiftX=0",
      "enum MainMenuLayout084" in menu_logic
      and "hasIcons = false" in menu_logic
      and "hasDailyLock = false" in menu_logic
      and const_swift(menu_logic, "dailyLockedAlpha", "0.55")
      and const_swift(menu_logic, "labelShiftX", "0.0"))
check("MenuShadow084: hasBlackBacking=false (sin placa negra)",
      "enum MenuShadow084" in menu_logic
      and "hasBlackBacking = false" in menu_logic)
check("fuera de la lógica MainMenuIcon083 (iconitos de la 083)",
      "MainMenuIcon083" not in sin_comentarios(menu_logic),
      "MenuLogic.swift aún declara MainMenuIcon083")
check("splash: shineOnName=false y brillo del disco intacto",
      "shineOnName = false" in logic
      and "shineStartSeconds = 0.45" in logic
      and "shineDurationSeconds = 1.10" in logic
      and "totalSeconds = 2.70" in logic
      and "skippableByTap = true" in logic)
check("mute: SoundEngine.play guarda enabled antes de sonar",
      "guard enabled else { return }" in sound)
check("bossReady sigue en la lógica (resplandor/RETAR a 10/10, "
      "sin texto)",
      "bossReady: canChallengeBoss" in logic)

print("2. Localización 084 (debe ir verde ya)")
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
check("175 claves (176-bossNeedsShadows), enum = tabla",
      len(enum_keys) == len(table) == 175
      and sorted(enum_keys) == sorted(table),
      f"enum={len(enum_keys)} tabla={len(table)}")
check("bossNeedsShadows eliminada de enum y tabla; sin «10/10» en textos",
      "bossNeedsShadows" not in enum_keys
      and "bossNeedsShadows" not in table
      and not any("10/10" in es + en for es, en in table.values()))
check("shadowsFreedGlobal se queda (solo victoria): "
      "«Sombras liberadas: {0}/50» / «Shadows freed: {0}/50»",
      table.get("shadowsFreedGlobal")
      == ("Sombras liberadas: {0}/50", "Shadows freed: {0}/50"))
check("clave única .back = Atrás/Back (Back en piedra en los menús)",
      table.get("back") == ("Atrás", "Back"))
yml = (ROOT / "project.yml").read_text()
check("project.yml 0.8.4 build 16, bundle intacto",
      'MARKETING_VERSION: "0.8.4"' in yml
      and 'CURRENT_PROJECT_VERSION: "16"' in yml
      and "com.vankonig.proyectogravedad" in yml)

print("3. Escena (cada FALLA = integración exacta pendiente)")
for nombre, texto in [("GameScene.swift", scene),
                      ("GameSceneMenus.swift", menus)]:
    check(f"sin ningún nodo piedraSombra en {nombre} "
          "(panel, botones, flechas, medallones, marco de Caona)",
          "piedraSombra" not in texto,
          f"quedan {texto.count('piedraSombra')} menciones de piedraSombra")
panel = sin_comentarios(funcion(menus, "func makeContainedMenu("))
check("panel sin placa negra: makeContainedMenu sin piedraSombra",
      "piedraSombra" not in panel)
losa = sin_comentarios(funcion(scene, "func drawnSlab("))
check("losa de piedra sin sombra negra: drawnSlab sin piedraSombra",
      "piedraSombra" not in losa)
flecha = sin_comentarios(funcion(scene, "func makeArrowButton("))
check("flechas del Bestiario sin sombra negra: makeArrowButton "
      "medallón de piedra sin piedraSombra",
      "piedraSombra" not in flecha and '"btnInner"' in flecha)
check("marco de Caona sin sombra negra: caonaMarcoNode presente y "
      "sin piedraSombra en GameScene.swift",
      "caonaMarcoNode" in codigo_juego and "piedraSombra" not in scene)
menu = sin_comentarios(funcion(menus, "func showMenu()"))
check("menú principal sin iconitos ni candado: sin "
      "makeMenuMedallion/MenuIconKind/MainMenuIcon083/makeLockIcon",
      not any(s in menu for s in ["makeMenuMedallion", "MenuIconKind",
                                  "MainMenuIcon083", "makeLockIcon"]),
      "showMenu aún pinta iconitos o el candado de Daily")
check("fuera de toda la escena makeMenuMedallion y MenuIconKind",
      "makeMenuMedallion" not in codigo and "MenuIconKind" not in codigo)
check("Daily bloqueado más oscuro: showMenu aplica "
      "MainMenuLayout084.dailyLockedAlpha al btnDaily sin canPlayNode",
      "MainMenuLayout084.dailyLockedAlpha" in menu
      and '"btnDaily"' in menu and "canPlayNode" in menu
      and ".alpha" in menu,
      "showMenu aún no oscurece el Daily bloqueado (alfa 0.55)")
handler = sin_comentarios(funcion(menus, "func handleMenuButton("))
ini = handler.index('case "btnDaily":')
fin = handler.index('case "btnDiffNormal":', ini)
daily = handler[ini:fin]
check("tocar Daily bloqueado suena locked-stone sin entrar "
      "(startCombat solo en la rama canPlayNode)",
      '"locked-stone"' in daily
      and daily.count("startCombat") == 1
      and daily.index("canPlayNode") < daily.index("startCombat")
      < daily.index('"locked-stone"'),
      "el case btnDaily aún no suena locked-stone al estar bloqueado")
mapa = funcion(menus, "func showMap()")
mapa_codigo = sin_comentarios(mapa)
check("mapa con MapLayout084 aplicado en showMap (título, filas, Back)",
      "MapLayout084" in mapa_codigo
      and "MapLayout084.titleY" in mapa_codigo
      and "MapLayout084.rowsTopY" in mapa_codigo
      and "MapLayout084.backY" in mapa_codigo
      and "MapLayout083" not in mapa_codigo,
      "showMap sigue con MapLayout083/números 083")
check("mapa sin contador de sombras ni texto boss-opens: sin "
      "shadowsFreedText ni bossNeedsShadows en showMap",
      "shadowsFreedText" not in mapa_codigo
      and "bossNeedsShadows" not in mapa_codigo,
      "showMap sigue pintando sombras o el aviso del jefe")
check("shadowsFreedText solo en victoria (showCombatVictory), "
      "ningún otro sitio de la escena",
      codigo.count("shadowsFreedText") == 1
      and "shadowsFreedText" in sin_comentarios(
          funcion(menus, "func showCombatVictory(")),
      f"shadowsFreedText aparece {codigo.count('shadowsFreedText')} "
      "veces en la escena")
check("expandido 084 en showMap: medallón/nombre/checks/tabletas/"
      "RETAR con constantes MapLayout084",
      all(s in mapa_codigo for s in [
          "MapLayout084.expandedMedallionD",
          "MapLayout084.expandedMedallionX",
          "MapLayout084.expandedMedallionY",
          "MapLayout084.expandedLockedAlpha",
          "MapLayout084.expandedNameCenterX",
          "MapLayout084.expandedNameMaxWidth",
          "MapLayout084.expandedBossChecksCenterX",
          "MapLayout084.tabletColumnXs",
          "MapLayout084.tabletRowYs",
          "MapLayout084.challengeWidth",
          "MapLayout084.challengeY",
          "MapLayout084.expandedBottomY"]))
check("cerrado 084 en showMap: medallón/nombre centrado/checks con "
      "constantes MapLayout084 (sin nombre alineado a la izquierda)",
      all(s in mapa_codigo for s in [
          "MapLayout084.closedMedallionD",
          "MapLayout084.closedMedallionX",
          "MapLayout084.closedNameCenterX",
          "MapLayout084.closedNameMaxWidth",
          "MapLayout084.closedBossChecksCenterX"])
      and "closedNameLeftX" not in mapa_codigo
      and "horizontalAlignmentMode = .left" not in mapa_codigo)
check("boss despierta a 10/10 sin texto: resplandor + pulso en "
      "bossReady y botón RETAR, sin aviso de espera",
      "bossReady" in mapa_codigo
      and "pulseNode(med)" in mapa_codigo
      and any(w in mapa_codigo for w in
              ["resplandor", "halo", "aura", "glow", "violeta"])
      and '"btnBoss' in mapa_codigo
      and "bossNeeds" not in mapa_codigo)
nodo = sin_comentarios(funcion(menus, "func mapShadowNode("))
check("tabletas de piedra 46x40 con hit 46x44 y sin sombra negra",
      "circleOfRadius: 19" not in nodo
      and ("drawnSlab(width: 46, height: 40" in nodo
           or "MapLayout084.tabletWidth" in nodo
           or "MapLayout083.tabletWidth" in nodo)
      and ("registerHit(node, width: 46, height: 44)" in nodo
           or "tabletHitWidth" in nodo)
      and "piedraSombra" not in nodo)
splash_codigo = sin_comentarios(funcion(menus, "func showSplash()"))
check("splash sin banda/elipse del nombre y con la banda del disco "
      "(brillo solo sol)",
      "nombreCentroY" not in splash_codigo
      and "elipseNombre" not in splash_codigo
      and "bandaBrillo(mascara: disco" in splash_codigo
      and splash_codigo.count("bandaBrillo(") == 2,
      "showSplash sigue con la banda sobre VANKONIG STUDIOS")
# Botones piedra en Free Mode / Adventure / Daily: mismo HUD.
circulo = sin_comentarios(funcion(scene, "func makeCircleButton("))
check("makeCircleButton medallón de piedra sin sombra: btnInner, "
      "disco piedra, filo de oro grueso, anillo, rombitos, glifo "
      "grande, hit 48x48",
      '"btnInner"' in circulo
      and "fillColor = piedra" in circulo
      and ("GameButtonStyle083.goldBorderWidth" in circulo
           or any(float(x) >= 2.8 for x in
                  re.findall(r"lineWidth = ([0-9.]+)", circulo)))
      and any(w in circulo for w in ["innerRing", "anillo", "filo"])
      and any(w in circulo.lower() for w in ["rombo", "diamond"])
      and ("GameButtonStyle083.glyphSize" in circulo
           or any(int(s) >= 20 for s in
                  re.findall(r"makeLabel\(text, size: (\d+)", circulo)))
      and ("registerHit(node, width: 48, height: 48)" in circulo
           or "GameButtonStyle083.hit" in circulo)
      and "piedraSombra" not in circulo,
      "makeCircleButton aún no es medallón de piedra limpio")
check("btnCCW/btnCW/btnPause nacen de makeCircleButton con "
      "glifos ↺/↻/❚❚ (HUD común a Mina y combate)",
      all(s in codigo_juego for s in [
          'makeCircleButton(name: "btnCCW", text: "↺")',
          'makeCircleButton(name: "btnCW", text: "↻")',
          'makeCircleButton(name: "btnPause", text: "❚❚")']))
boton = sin_comentarios(funcion(scene, "func makeButton("))
check("btnLine losa de piedra: makeButton 92x44 a 16pt y "
      "makeButton en piedra (textura o drawnSlab) sin placa negra",
      'makeButton(name: "btnLine"' in codigo_juego
      and "width: 92, height: 44, fontSize: 16" in codigo_juego
      and ("drawnSlab(width: width, height: height" in boton
           or "buttonTexture" in boton)
      and "piedraSombra" not in boton)
pausa = sin_comentarios(funcion(menus, "func showPause()"))
check("pausa en piedra: primarios y secundarios con makeButton, "
      "sin sombra negra",
      pausa.count("makeButton(") >= 2 and "piedraSombra" not in pausa)
check("Back en piedra: btnHome con tx(.back) vía makeButton en el "
      "mapa (MapLayout084) y en los menús secundarios",
      'name: "btnHome"' in mapa_codigo
      and "tx(.back)" in mapa_codigo
      and "makeButton(" in mapa_codigo
      and codigo.count("tx(.back)") >= 5)
check("tres modos con los mismos botones piedra: Free Mode "
      "(mode .mina), Adventure y Daily entran por startCombat "
      "(daily: reto) sobre el HUD común",
      "mode = .mina" in codigo_juego
      and "func startCombat(level: Int, difficulty:"
          in sin_comentarios(combat)
      and "daily: DailyChallenge?" in sin_comentarios(combat)
      and "startCombat(level: reto.node, difficulty: .normal, "
          "daily: reto)" in codigo)
usadas = set(re.findall(r"tx\(\.(\w+)", escena)) | \
    set(re.findall(r"L10n\.t\(\.(\w+)", escena)) | \
    set(g for par in re.findall(r"tx\([^)]*\? \.(\w+) : \.(\w+)\)", escena)
        for g in par)
check(f"claves L10n usadas en escena existen ({len(usadas)} usadas)",
      usadas <= set(enum_keys),
      f"faltan (borradas en 0.8.4): {sorted(usadas - set(enum_keys))}")
check("fallback de versión en intro actualizado a 0.8.4",
      '?? "0.8.4"' in menus and '?? "0.8.3"' not in menus,
      "showTitle sigue con fallback 0.8.3")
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

print(f"\nRESULTADO AUDITORÍA 0.8.4: {pasadas}/{pasadas + falladas} casos pasan")
if fallos:
    print("Fallan (escena pendiente de integración):", "; ".join(fallos))
sys.exit(1 if falladas else 0)
