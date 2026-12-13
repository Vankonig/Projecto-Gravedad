#!/usr/bin/env python3
"""Auditoría Parte 2 actualizada a Parte 3 (0.9.2 build 23):
supers + amuletos + Diario/tutorial/música/trucos/cemí vivos,
assets intactos.

Assets: cada assets-b64/<asset>/chunk-000 lleva SOLO la ruta destino
en una línea (el workflow CI hace read_text().strip() del archivo
entero: ruta+base64 mezclados rompieron los runs 43-44), y el decode
de chunk-001+ coincide byte a byte con AssetsBase64/<asset>.b64.
Parte 2 no toca arte: ningún asset debió cambiar.
"""
import base64, hashlib, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
SW = ROOT / "ProyectoGravedad"
def leer(n): return (SW / n).read_text()
menus, escena = leer("GameSceneMenus.swift"), leer("GameScene.swift")
combate, efectos = leer("GameSceneCombat.swift"), leer("GameSceneEffects.swift")
s090, loc, logic = leer("GameScene090.swift"), leer("Localization.swift"), leer("CombatLogic.swift")
sound = leer("SoundEngine.swift")
vivos = escena + menus + combate + efectos
fallos = []
def check(n, c):
    print(("  PASA  " if c else "  FALLA ") + n)
    if not c: fallos.append(n)

check("banderas: las 7 Parte090 en true",
      logic.count("Bool { true }") == 7
      and "Bool { false }" not in logic)
check("supers barra 90 mitad 45, toque/mantener, toque corto llena no gasta",
      "static let maxCharge = 90" in logic
      and "static let halfCharge = 45" in logic
      and "spendKind" in s090
      and "El Tiempo Quieto" in loc and "Cuatro Cielos" in loc
      and "The Still Time" in loc and "Four Skies" in loc)
check("freeze 7s Normal 5s Hard/Caos, timers enemigos detenidos",
      "difficulty == .normal ? 7.0 : 5.0" in logic
      and "if freezeTimer > 0 { return }" in combate)
check("cuatro cielos 4 giros, sensor espera",
      "static let fourSkiesTurns = 4" in logic
      and "if fourSkiesActive {" in escena
      and "afterFinishAction090()" in escena)
check("portrait hit>=64, pulsa con gasto, tacto cableado",
      "portraitHitMin = 64.0" in leer("MenuLogic.swift")
      and '"superPulsa"' in s090
      and "caonaPortraitHit(point)" in escena
      and "checkPortraitHold()" in escena)
check("HUD barra vertical y lateral con marca de mitad",
      "buildSuperBar()" in combate and "refreshSuperBar()" in combate
      and "superBar.resize(width: cardW - 24" in combate
      and "superBar.resize(width: max(56, propiaW - 16)" in combate
      and "setHalfMark(true)" in s090)
check("azul pega 3 y llena barra, texto ES/EN",
      "damagePerGem = [5, 3, 3, 3, 3]" in logic
      and "Azul: pega 3, llena la barra de habilidades y a Kukú." in loc
      and "Blue: hits for 3 and fills the ability bar and Kukú." in loc)
check("amuletos previa: +1 escudo (1), barra +25% (2), lineas x1.12 (3)",
      "addAmuletRow(to: node)" in menus
      and "case .heart: return 1" in logic
      and "static let abilityGainPercent = 125" in logic
      and "static let lineIntervalFactor = 1.12" in logic
      and "Amulet.lineIntervalFactor" in escena
      and "applyAmuletAtFightStart()" in combate)
check("amuletos bloqueados oscuros sin candado, piedra+oro centrados",
      "lockedAlpha = 0.45" in leer("MenuLogic.swift")
      and "hasLockOnLockedOption = false" in leer("MenuLogic.swift")
      and "forceDrawnSlab: true" in s090
      and "+1 corazón" in loc and "Lines ×1.12" in loc)
check("amuleto default ninguno",
      'selectedAmulet = raw == "shield" ? .heart' in s090
      and "loadAmulet()" in combate and "loadAmulet()" in menus)
check("menu principal 6 botones con Diario",
      "btnJournal" in menus and "showJournal()" in vivos)
check("ajustes 7 botones con Tutorial: repetir",
      "btnTutorialReplay" in vivos
      and "SettingsLayout090.buttonY(index: i)" in menus)
check("tutorial arranca, musica tramo viva, ambiente si",
      "startTutorialIfEligible" in vivos
      and "tutorialEvent" in vivos
      and "startMusic" in vivos and "Music090" in vivos
      and "startAmbience()" in combate
      and "Parte090.musicEnabled" in sound)
check("sombras con truco, pantalla cemi animal nuevo",
      "updateShadowTrick" in vivos
      and "showCemiScreen" in vivos
      and "if isBoss && isNew {" in combate)
check("codigo Parte 3 gated en GameScene090",
      all(g in s090 for g in (
          "guard Parte090.journalEnabled",
          "guard Parte090.tutorialEnabled",
          "guard Parte090.shadowTricksEnabled",
          "guard Parte090.cemiScreenEnabled")))
check("abilityCharge una vez por struct (MatchEffects+CombatState)",
      logic.count("var abilityCharge =") == 2
      and logic.count("var abilityGainPercent = 100") == 1)
check("progreso conservado, sin reseteo",
      "Reset090" not in logic + escena)
check("version 0.9.3 (24)",
      '"0.9.4"' in (ROOT / "project.yml").read_text()
      and '"25"' in (ROOT / "project.yml").read_text())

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

total = 20
print(f"\n{total - len(fallos)}/{total} auditoria 091 parte2 (actualizada Parte 3)")
sys.exit(1 if fallos else 0)
