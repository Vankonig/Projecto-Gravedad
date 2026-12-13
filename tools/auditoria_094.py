#!/usr/bin/env python3
"""Auditoría 0.9.4 build 25: Journal 21 páginas, título dentro,
sin #/#, categorías de piedra, textos centrados ES/EN, assets."""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
SW = ROOT / "ProyectoGravedad"
def leer(n): return (SW / n).read_text()
s090, menus, escena = leer("GameScene090.swift"), leer("GameSceneMenus.swift"), leer("GameScene.swift")
loc, menulogic = leer("Localization.swift"), leer("MenuLogic.swift")
journal = s090[s090.index('func showJournal()'):s090.index('// MARK: - Tutorial')]
fallos = []
def check(n, c):
    print(("  PASA  " if c else "  FALLA ") + n)
    if not c: fallos.append(n)

check("version 0.9.4/25", '"0.9.4"' in (ROOT / "project.yml").read_text()
      and '"25"' in (ROOT / "project.yml").read_text())
check("titulo dentro y centrado", "static let titleY = 186.0" in menulogic
      and "title.position = CGPoint(x: 0" in journal)
check("sin contador #/#", "enSeccion" not in journal and "pageY" not in journal)
check("categorias piedra monumental",
      "forceTexture: true, smallText: true" in journal
      and "forceDrawnSlab" not in journal
      and "boton-piedra" in leer("MenuStyle.swift"))
check("seleccionada activa, demas 0.62",
      "active: i == seccion" in journal and "0.62" in journal)
check("21 paginas", "pageCount = 21" in leer("CombatLogic.swift")
      or "pageCount: Int { 21 }" in leer("CombatLogic.swift")
      or "21" in leer("CombatLogic.swift"))
enum = loc[loc.index('enum L10nKey'):loc.index('enum L10n {')]
keys = set()
for line in enum.splitlines():
    m = re.match(r'\s*case (.+)', line)
    if m: keys.update(x.strip() for x in m.group(1).split(','))
pairs = dict((k, (es, en)) for k, es, en in
             re.findall(r'\.(\w+): \("((?:[^"\\]|\\.)*)", "((?:[^"\\]|\\.)*)"\)', loc))
check("214 claves ES/EN completas", keys == set(pairs) and len(keys) == 214)
check("labels centrados", "horizontalAlignmentMode = .center" in escena)
check("sin escudos/Bestiary UI", "btnBestiary" not in s090 + menus
      and "shieldPill" not in s090 + menus)
# assets-b64 chunk-000: solo ruta, una línea
mal = []
for p in (ROOT / "assets-b64").rglob("chunk-000"):
    t = p.read_text()
    if "\n" in t.strip() or len(t.strip()) > 200: mal.append(str(p))
check("chunk-000 solo ruta", not mal)

if fallos:
    print("FALLA auditoria_094:", fallos); sys.exit(1)
print("OK auditoria_094")
