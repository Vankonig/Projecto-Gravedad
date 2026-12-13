#!/usr/bin/env python3
"""Borikén 0.8.0 (build 12) — auditoría de integración de escenas.

    python3 tools/auditoria_080.py

Sin toolchain iOS en esta máquina: esto NO compila Swift. Audita lo
que sí se puede auditar en Linux: assets instalados con decode SHA
como CI, referencias de la escena a assets/claves que existen,
cero textos visibles a mano fuera de L10n, flujo reseteo->idioma->
selector->título, splash con SplashHeart, sonido de piedra en
botones de menú, menú A sin coquí/retrato en menús, checks verdes,
marcos/Caona enganchados, bundle/versión y balance de llaves.
La compilación real y el smoke test son de CI/simulador.
"""
import base64
import hashlib
import json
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


scene = leer("GameScene.swift")
menus = leer("GameSceneMenus.swift")
combat = leer("GameSceneCombat.swift")
effects = leer("GameSceneEffects.swift")
style = leer("MenuStyle.swift")
loc = leer("Localization.swift")
logic = leer("CombatLogic.swift")
escena = scene + menus + combat + effects

print("Assets 0.8.0 instalados (xcassets + AssetsBase64 + chunks, SHA)")
nuevos = ["marco-juey", "marco-guaba", "marco-culebron", "marco-mucaro",
          "marco-sapo", "caona-normal", "caona-dolor", "caona-celebra",
          "check-verde", "check-caos", "check-vacio", "panel-piedra",
          "boton-piedra", "boton-piedra-activo"]
for nombre in nuevos:
    png = SWIFT / "Assets.xcassets" / f"{nombre}.imageset" / f"{nombre}.png"
    cont = SWIFT / "Assets.xcassets" / f"{nombre}.imageset" / "Contents.json"
    b64f = ROOT / "AssetsBase64" / f"{nombre}.png.b64"
    chunks = ROOT / "assets-b64" / f"{nombre}.png"
    ok = png.exists() and cont.exists() and b64f.exists() and chunks.is_dir()
    if ok:
        datos = png.read_bytes()
        destino, _, resto = b64f.read_text().partition("\n")
        dec = base64.b64decode("".join(resto.split()))
        trozos = sorted(chunks.glob("chunk-*"))
        dec2 = base64.b64decode("".join(
            c.read_text().strip() for c in trozos[1:]))
        ok = (dec == datos and dec2 == datos
              and destino.strip().endswith(f"{nombre}.imageset/{nombre}.png")
              and trozos[0].read_text().strip() == destino.strip()
              and json.loads(cont.read_text())["images"][0]["filename"]
              == f"{nombre}.png")
    check(f"{nombre}: xcassets=b64=chunks (SHA {hashlib.sha256(png.read_bytes()).hexdigest()[:8] if png.exists() else '-'})", ok)

# Decode completo como CI: ningún chunk roto en todo el proyecto.
rotos = []
for enc in sorted((ROOT / "assets-b64").rglob("chunk-000")):
    try:
        lineas = [enc.read_text().strip()]
        base64.b64decode("".join(lineas[1:]) + "".join(
            c.read_text().strip()
            for c in sorted(enc.parent.glob("chunk-*"))[1:]),
            validate=True)
    except Exception as e:  # noqa: BLE001
        rotos.append(f"{enc.parent.name}: {e}")
check("decode CI de todos los assets-b64 sin errores", not rotos, str(rotos))
check("button-stone.wav en Sounds + b64 + chunks",
      (SWIFT / "Sounds" / "button-stone.wav").exists()
      and (ROOT / "AssetsBase64" / "button-stone.wav.b64").exists()
      and (ROOT / "assets-b64" / "button-stone.wav").is_dir())
check("icono intacto (AppIcon + icon-1024 en b64)",
      (ROOT / "AssetsBase64" / "icon-1024.png.b64").exists())

print("Menú A en todas las pantallas, sin coquí/retrato en menús")
check("panel-piedra 9-slice en makeContainedMenu",
      "MenuStyle.panelTexture" in menus and "panelCenterRect" in menus
      and "panelWidthFraction" in menus and "panelHeightFraction" in menus)
check("boton-piedra/-activo 9-slice en makeButton",
      "buttonTexture" in scene and "buttonActiveTexture" in scene
      and "buttonCenterRect" in scene)
check("fuente monumental en títulos/botones",
      'fontDisplay = "Georgia-Bold"' in style
      and "display ? MenuStyle.fontDisplay" in scene)
for prohibido in ["caona-retrato", "kukuSprite", "check-dorado",
                  "check-violeta"]:
    check(f"cero '{prohibido}' en la escena", prohibido not in escena)
check("Caona fuera de menús: makeContainedMenu la esconde",
      "setCaonaHUDVisible(false)" in menus)
check("panel lateral derecho del aparato (no se sale en pausa de lado)",
      "let lateral = !gravity.isVertical" in menus)

print("Idioma y reseteo")
didmove = scene[scene.index("override func didMove"):]
check("Reset080 antes de cargar progreso en didMove",
      didmove.index("Reset080.applyIfNeeded()")
      < didmove.index("progress = GameProgress("))
check("idioma leído tras el reseteo",
      scene.index("Reset080.applyIfNeeded()")
      < scene.index("language = LanguageStore.current()"))
check("splash -> selector si toca idioma, si no título",
      menus.count("LanguageStore.needsChoice()") >= 1
      and "showLanguage()" in menus and "btnLangES" in menus
      and "btnLangEN" in menus)
check("selector sin botón de volver (solo ES/EN)",
      "btnLangES" in menus and "btnMenu" not in
      menus[menus.index("func showLanguage"):menus.index("func showTitle")])
check("Ajustes con fila de idioma que alterna y guarda",
      "btnLanguage" in menus and "language.other" in menus
      and "LanguageStore.save(language)" in menus)
check("PRESS START localizado y losa ensanchada",
      "tx(.pressStart)" in menus and "width: 300" in menus)
check("versión desde el bundle, no a mano",
      "CFBundleShortVersionString" in menus and '"0.7.2"' not in menus)
# Claves L10n usadas en la escena existen en el enum.
enum = loc[loc.index("enum L10nKey"):loc.index("enum L10n {")]
claves = set()
for linea in enum.splitlines():
    linea = linea.strip()
    if linea.startswith("case "):
        claves |= {k.strip() for k in linea[5:].split(",")}
usadas = set(re.findall(r"tx\(\.(\w+)", escena)) | \
    set(re.findall(r"L10n\.t\(\.(\w+)", escena)) | \
    set(g for par in re.findall(r"tx\([^)]*\? \.(\w+) : \.(\w+)\)", escena)
        for g in par)
check(f"claves L10n usadas en escena existen ({len(usadas)} usadas)",
      usadas <= claves, f"faltan: {sorted(usadas - claves)}")
# Textos visibles a mano: makeLabel/makeButton con literal con letras
# (fuera VANKONIG y BORIKÉN, nombres propios sin traducir;
# dígitos, símbolos y nombres de asset/botón).
literales = re.findall(r'make(?:Label|Button)\([^)]*?text: "([^"]*)"', escena) + \
    re.findall(r'makeLabel\("([^"]*)"', escena)
sospechosos = [t for t in literales
               if re.search(r"[A-Za-zÁÉÍÓÚáéíóúñ]{3,}", t)
               and t not in ("VANKONIG", "BORIKÉN")]
check("cero textos visibles a mano en makeLabel/makeButton",
      not sospechosos, str(sospechosos))
check("cero flotantes con texto a mano (solo números/símbolos)",
      not [t for t in re.findall(r'floatingText\("([^"]*)"', escena)
           if re.search(r"[A-Za-zÁÉÍÓÚáéíóúñ]{3,}",
                        re.sub(r"\\\([^)]*\)", "", t))])

print("Checks, splash, marcos, Caona, sonido")
check("CheckStyle: verde / caos verde-filo-violeta / vacío",
      '"check-caos"' in logic and '"check-verde"' in logic
      and "CheckStyle.assetName" in menus)
check("splash 0.8.2 sol dorado con SplashSol (brillo que cruza, sin Kukú)",
      "SplashSol.layout" in menus and "shineStartSeconds" in menus
      and "SplashKuku" not in menus and "splash-sol" in menus,
      "escena pendiente: showSplash sigue con SplashKuku (INTEGRACION-082)")
check("marcos elementales x5 enganchados (mapa/Bestiario/combate/victoria)",
      all(m in menus for m in ["marco-juey", "marco-guaba",
                               "marco-culebron", "marco-mucaro", "marco-sapo"])
      and "framedPortrait" in menus and "enemyFrameNode" in combat)
check("composición marco 1,694D x 1,506D",
      "1.694" in menus and "1.506" in menus and "1.694" in combat)
check("Caona normal/dolor/celebra en HUD, vuelve a normal sola",
      all(c in escena for c in ["caona-normal", "caona-dolor",
                                "caona-celebra"])
      and "setCaonaMood(.normal)" in scene)
check("dolor solo con hpLost > 0 (escudo que absorbe no duele)",
      "if hit.hpLost > 0" in combat and "setCaonaMood(.dolor)" in combat)
check("celebra: cadena, cemí, Corazón, cristal, victoria",
      escena.count("setCaonaMood(.celebra)") >= 5)
check("sonido piedra en botones de menú, sin click en menús",
      "playStone()" in menus and 'play("click")' not in menus
      and "ButtonStoneSound" in scene)

print("Proyecto y balance de llaves")
yml = (ROOT / "project.yml").read_text()
check("bundle y versión 0.8.4 build 16",
      "com.vankonig.proyectogravedad" in yml
      and 'MARKETING_VERSION: "0.8.4"' in yml
      and 'CURRENT_PROJECT_VERSION: "16"' in yml)
for nombre in ["GameScene.swift", "GameSceneMenus.swift",
               "GameSceneCombat.swift", "GameSceneEffects.swift",
               "MenuStyle.swift"]:
    texto = leer(nombre)
    # Balance grosero: llaves fuera de strings/comentarios de línea.
    limpio = re.sub(r'"(?:[^"\\]|\\.)*"', '""', texto)
    limpio = re.sub(r"//.*", "", limpio)
    check(f"llaves balanceadas en {nombre}",
          limpio.count("{") == limpio.count("}"),
          f"{limpio.count('{')} vs {limpio.count('}')}")
    check(f"paréntesis balanceados en {nombre}",
          limpio.count("(") == limpio.count(")"),
          f"{limpio.count('(')} vs {limpio.count(')')}")

print(f"\nRESULTADO AUDITORÍA 0.8.0: {pasadas}/{pasadas + falladas} casos pasan")
if fallos:
    print("Fallan:", "; ".join(fallos))
sys.exit(1 if falladas else 0)
