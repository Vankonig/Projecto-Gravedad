#!/usr/bin/env python3
"""Auditoría 0.9.2 build 23 Parte 3: Diario + tutorial + música +
trucos + cemí vivos, assets intactos.

Assets: cada assets-b64/<asset>/chunk-000 lleva SOLO la ruta destino
en una línea (el workflow CI hace read_text().strip() del archivo
entero) y el decode de chunk-001+ coincide por SHA-256 con
AssetsBase64/<asset>.b64. Parte 3 no toca arte: 137/137.
"""
import base64, hashlib, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
SW = ROOT / "ProyectoGravedad"
def leer(n): return (SW / n).read_text()
menus, escena = leer("GameSceneMenus.swift"), leer("GameScene.swift")
combate, efectos = leer("GameSceneCombat.swift"), leer("GameSceneEffects.swift")
s090, loc, logic = leer("GameScene090.swift"), leer("Localization.swift"), leer("CombatLogic.swift")
sound, menulogic = leer("SoundEngine.swift"), leer("MenuLogic.swift")
vivos = escena + menus + combate + efectos
fallos = []
def check(n, c):
    print(("  PASA  " if c else "  FALLA ") + n)
    if not c: fallos.append(n)

check("banderas: las 7 Parte090 en true",
      logic.count("Bool { true }") == 7
      and "Bool { false }" not in logic)
check("menu principal 6 botones con Diario sin iconos, re-centrado",
      '"btnJournal", "btnDaily", "btnSettings"' in menulogic
      and '("btnJournal", .journal, false)' in menus
      and "recordY = -196.0" in menulogic)
check("diario piedra+oro centrado, Back/Atras, ES/EN",
      "showJournal()" in menus and "makeContainedMenu(" in s090
      and 'name: "btnMenu", text: tx(.back)' in s090
      and '("DIARIO", "JOURNAL")' in loc)
check("diario Caona/Kuku/Quebrantador/Sombras, kuku co-qui",
      all(x in s090 for x in ('"caona-normal"', '"kuku"',
          '"quebrantador-sombra"', '"sombra-spawn"'))
      and "co-quí" in loc and "croa" not in loc.lower())
check("historia por animal, oscura sin candado, espacio 1.0.0",
      "mysteryLine(in: language)" in s090
      and "alpha: oscuro ? 0.30 : 1" in s090
      and "makeLockIcon" not in s090
      and "Espacio preparado para la historia de 1.0.0" in logic)
check("tutorial 3 nodos Normal, todos los mecanismos",
      "static let nodes = [1, 2, 3]" in logic
      and "startTutorialIfEligible(node: currentNode())" in combate
      and all(f'tutorialEvent("{e}")' in vivos for e in (
          "swap", "rotate", "matchDamage", "lineWarning", "pause",
          "gemRed", "gemBlue", "gemGreen", "gemGold", "gemViolet",
          "heartAuto", "multiplier", "cemiSun", "livesShield"))
      and 'tutorialEvent("amulet")' in s090
      and 'tutorialEvent("superHalf")' in s090
      and 'tutorialEvent("superFull")' in s090)
check("ayudita piedra saltable, persistente por paso",
      '"btnTutorialSkip"' in s090 and '"btnTutorialSkip"' in escena
      and "GameKeys.tutorialSeen" in s090
      and "autoAdvanceSeconds = 9.0" in menulogic)
check("ajustes 7 botones con Tutorial:repetir, re-centrado",
      '"btnTutorialReplay", "btnMenu"' in menulogic
      and '("btnTutorialReplay", tx(.tutorialReplay), fuente)' in menus
      and "firstButtonY = 128.0" in menulogic
      and 'case "btnTutorialReplay":' in menus)
check("musica por tramo vereda/ceiba/cueva/mucaro/sapo",
      all((SW / f"Sounds/musica-{t}.wav").exists()
          for t in ("vereda", "ceiba", "cueva", "mucaro", "sapo"))
      and "startMusic(Music090.track(" in combate)
check("musica aprieta boss <1/4 y respeta sonido",
      "setMusicIntense(Music090.isIntense(" in combate
      and "intensityThreshold = 0.25" in logic
      and "guard Parte090.musicEnabled, enabled" in sound
      and "stopMusic()" in menus)
check("sombras con truco nodos pares, aviso 2.5s",
      "updateShadowTrick(dt)" in combate
      and "shadowTrickWarning" in s090
      and "warningSeconds = 2.5" in logic
      and "node % 2 == 0" in logic)
check("truco robar escudo / oscurecer fila / roca",
      "c.shield -= 1" in s090 and "darkenOneRow()" in s090
      and "throwRocks(1)" in s090)
check("pantalla cemi 2.8s saltable, linea por animal, victoria",
      "static let seconds = 2.8" in logic
      and "if isBoss && isNew {" in combate
      and "showCemiScreen(spec: spec, newFragment: isNew)" in combate
      and "litLines(animalsFreed: progress.liberated.count)" in s090
      and "finishCemiScreen()" in escena)
check("supers+amuletos siguen vivos (Parte 2)",
      "buildSuperBar()" in combate and "addAmuletRow(to: node)" in menus
      and "El Tiempo Quieto" in loc and "Cuatro Cielos" in loc)
check("abilityCharge una vez por struct",
      logic.count("var abilityCharge =") == 2)
check("progreso conservado, sin reseteo",
      "Reset090" not in logic + escena)
check("version 0.9.2 (23)",
      '"0.9.2"' in (ROOT / "project.yml").read_text()
      and '"23"' in (ROOT / "project.yml").read_text()
      and '?? "0.9.2"' in menus)

# Assets: chunk-000 solo ruta, una línea; decode == AssetsBase64.
chunk000 = sorted((ROOT / "assets-b64").rglob("chunk-000"))
mal_ruta, mal_decode = [], []
for enc in chunk000:
    texto = enc.read_text()
    lineas = [l for l in texto.splitlines() if l.strip()]
    ruta = lineas[0].strip() if lineas else ""
    if len(lineas) != 1 or not ruta.startswith("ProyectoGravedad/") \
            or " " in ruta:
        mal_ruta.append(enc.parent.name)
        continue
    fuente = ROOT / "AssetsBase64" / f"{enc.parent.name}.b64"
    if not fuente.exists():
        mal_decode.append(f"{enc.parent.name}: sin AssetsBase64")
        continue
    cab, _, resto = fuente.read_text().partition("\n")
    if cab.strip() != ruta:
        mal_decode.append(f"{enc.parent.name}: ruta != AssetsBase64")
        continue
    try:
        datos_chunks = base64.b64decode("".join(
            c.read_text().strip()
            for c in sorted(enc.parent.glob("chunk-*"))[1:]),
            validate=True)
        datos_fuente = base64.b64decode(
            "".join(resto.split()), validate=True)
    except Exception as e:  # noqa: BLE001
        mal_decode.append(f"{enc.parent.name}: {e}")
        continue
    if hashlib.sha256(datos_chunks).digest() \
            != hashlib.sha256(datos_fuente).digest():
        mal_decode.append(f"{enc.parent.name}: SHA distinto")
check(f"assets-b64 chunk-000 solo ruta una linea ({len(chunk000)} assets)",
      len(chunk000) == 137 and not mal_ruta)
if mal_ruta: print("    mal ruta:", mal_ruta[:10])
check("assets-b64 decode == AssetsBase64 (SHA-256, 137/137)",
      not mal_decode)
if mal_decode: print("    mal decode:", mal_decode[:10])

total = 19
print(f"\n{total - len(fallos)}/{total} auditoria 092 parte3")
sys.exit(1 if fallos else 0)
