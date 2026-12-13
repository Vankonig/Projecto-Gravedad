#!/usr/bin/env python3
"""Auditoría 0.9.3 build 24: textos centrados ES/EN sin solapes
conocidos, sin escudos/Bestiary en UI, assets intactos (137/137)."""
import base64, hashlib, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
SW = ROOT / "ProyectoGravedad"
def leer(n): return (SW / n).read_text()
menus, escena = leer("GameSceneMenus.swift"), leer("GameScene.swift")
combate, efectos = leer("GameSceneCombat.swift"), leer("GameSceneEffects.swift")
s090, loc, logic = leer("GameScene090.swift"), leer("Localization.swift"), leer("CombatLogic.swift")
vivos = escena + s090 + menus + combate + efectos
fallos = []
def check(n, c):
    print(("  PASA  " if c else "  FALLA ") + n)
    if not c: fallos.append(n)

check("version 0.9.3/24", '"0.9.4"' in (ROOT / "project.yml").read_text()
      and '"25"' in (ROOT / "project.yml").read_text())
check("previa sin circulo verde/color", "filoR" not in menus)
check("sin escudos UI/textos", "shieldPill" not in vivos and "🛡" not in vivos
      and "shieldPlus" not in vivos and "+1 escudo" not in loc
      and "+1 shield" not in loc and "stealShield" not in vivos)
check("sin Bestiary en menu/UI", "btnBestiary" not in vivos
      and "showBestiary" not in vivos and "BESTIARY" not in loc
      and "BESTIARIO" not in loc)
check("diario 4 secciones", all(x in s090 for x in
      (".journalHeroes", ".journalAnimals", ".journalGems", ".journalStory")))
check("check caos verde, sin nota caos", '"check-dorado"' not in logic
      and "chaosBossNote" not in loc and "super-fast lines" not in loc)
check("misterio sombras ES/EN", "Shadows in the darkness." in loc
      and "L10n.t(.shadowsMystery, language)" in logic)

# Textos: claves completas, sin español en EN (salvo nombres propios),
# labels centrados, chips que encogen sin rombos.
enum = loc[loc.index('enum L10nKey'):loc.index('enum L10n {')]
keys = set()
for line in enum.splitlines():
    m = re.match(r'\s*case (.+)', line)
    if m: keys.update(x.strip() for x in m.group(1).split(','))
pairs = dict((k, (es, en)) for k, es, en in
             re.findall(r'\.(\w+): \("((?:[^"\\]|\\.)*)", "((?:[^"\\]|\\.)*)"\)', loc))
check("215 claves con ES y EN", keys == set(pairs) and len(keys) == 215
      and all(es and en for es, en in pairs.values()))
es_words = (' el ', ' la ', ' los ', ' las ', ' una ', ' para ',
            ' con ', ' que ', ' del ')
mal = [k for k, (es, en) in pairs.items()
       if k != 'journalQuebrantador'
       and any(w in ' ' + en.lower() + ' ' for w in es_words)]
check("sin espanol en textos EN", not mal)
check("labels centrados", "horizontalAlignmentMode = .center" in escena
      and ".left" not in re.findall(r'horizontalAlignmentMode = (\.\w+)', vivos)
      and ".right" not in re.findall(r'horizontalAlignmentMode = (\.\w+)', vivos))
check("chips amuletos sin solape", "smallText: true" in s090
      and "sinRombos: forceTexture || smallText" in escena)
check("tutorial chip cabe", "chipHeight = 72.0" in leer("MenuLogic.swift")
      and len(pairs['tutKuku'][0]) <= 95 and len(pairs['tutKuku'][1]) <= 95)
check("kuku co-qui, nunca croa", "co-quí" in loc
      and "croa" not in loc.lower() and "croak" not in loc.lower())
check("hud sin escudo, corazones grandes, barra ancha",
      "size: 29, porFila: 6" in combate
      and "superBar.resize(width: cardW - 24" in combate)

# Assets intactos: chunk-000 solo ruta; decode SHA-256 contra AssetsBase64.
chunk000 = sorted((ROOT / "assets-b64").glob("*/chunk-000"))
mal_ruta, mal_decode = [], []
for enc in chunk000:
    lineas = [l for l in enc.read_text().splitlines() if l.strip()]
    ruta = lineas[0].strip() if lineas else ""
    if len(lineas) != 1 or not ruta.startswith("ProyectoGravedad/") or " " in ruta:
        mal_ruta.append(enc.parent.name); continue
    fuente = ROOT / "AssetsBase64" / f"{enc.parent.name}.b64"
    if not fuente.exists():
        mal_decode.append(enc.parent.name); continue
    cab, _, resto = fuente.read_text().partition("\n")
    if cab.strip() != ruta:
        mal_decode.append(enc.parent.name); continue
    try:
        datos_chunks = base64.b64decode("".join(
            c.read_text().strip()
            for c in sorted(enc.parent.glob("chunk-*"))[1:]), validate=True)
        datos_fuente = base64.b64decode("".join(resto.split()), validate=True)
    except Exception:
        mal_decode.append(enc.parent.name); continue
    if hashlib.sha256(datos_chunks).digest() != hashlib.sha256(datos_fuente).digest():
        mal_decode.append(enc.parent.name)
check(f"assets-b64 intactos {len(chunk000)-len(mal_decode)}/{len(chunk000)}",
      len(chunk000) == 137 and not mal_ruta and not mal_decode)

if fallos:
    print("FALLA auditoria_093:", fallos)
    sys.exit(1)
print("OK auditoria_093")
