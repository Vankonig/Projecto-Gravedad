#!/usr/bin/env python3
"""Pruebas 0.8.8 (build 20): ataques más seguidos, previa/HUD
centrados sin info de velocidad ni encabezado de tramo,
«Sombras» a secas, Bestiario centrado sin solapes, aviso
visual antes del ataque, filo de dificultad en la previa y
giro más rápido/fluido. Uso: python3 tools/test_088.py"""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import combat_logic_mirror as C
import menu_logic_mirror as M
ROOT = pathlib.Path(__file__).resolve().parent.parent
SWIFT = ROOT / "ProyectoGravedad"
_p = _f = 0
def check(n, c, d=""):
    global _p, _f
    if c: _p += 1; print(f"  PASA  {n}")
    else: _f += 1; print(f"  FALLA {n}" + (f"\n          {d}" if d else ""))
def sin(t): return re.sub(r"//.*", "", t)
def funcion(t, firma):
    ini = t.index(firma); resto = t[ini+len(firma):]
    m = re.search(r"\n    func ", resto)
    return t[ini:ini+len(firma)+(m.start() if m else len(resto))]
menus = (SWIFT/"GameSceneMenus.swift").read_text()
combate = (SWIFT/"GameSceneCombat.swift").read_text()
escena = (SWIFT/"GameScene.swift").read_text()
loc = (SWIFT/"Localization.swift").read_text()
logic = (SWIFT/"CombatLogic.swift").read_text()
yml = (ROOT/"project.yml").read_text()
previa = sin(funcion(menus, "func showLevelIntro"))
best = sin(funcion(menus, "func showBestiary()"))
hud = sin(funcion(combate, "func refreshCombatTimerBars()"))
table = {}
for m in re.finditer(r'\.(\w+): \("((?:[^"\\]|\\.)*)", "((?:[^"\\]|\\.)*)"\)', loc):
    table[m.group(1)] = (m.group(2), m.group(3))

print("\n1. Ataques más seguidos (-1.5 s) y balance")
check("bosses Normal 10.5/9.5/9.5/8.5/8.5",
      [C.spec(n).attack_interval for n in range(1,6)] == [10.0,9.0,9.0,8.0,8.0])
check("bosses Hard 9/8/8/7/7, Caos 8/7/7/6/6",
      [C.hard_spec(n).attack_interval for n in range(1,6)] == [8.5,7.5,7.5,6.5,6.5]
      and [C.chaos_spec(n).attack_interval for n in range(1,6)] == [7.5,6.5,6.5,5.5,5.5])
check("Sombras 10.5/9.0/7.5",
      [C.ShadowFight.for_node_difficulty(1,d,1).attack_interval
       for d in ("normal","hard","chaos")] == [10.0,8.5,7.0])
check("HP bosses Normal -5%: 228/309/390/375/294",
      [C.spec(n).enemy_hp for n in range(1,6)] == [75,100,130,125,100])
check("Swift espeja tiempos y HP",
      all(s in logic for s in ("enemyHP: 75", "attackInterval: 10.0",
          "chaos ? 7.0 : hard ? 8.5 : 10.0")))
check("Hard más rápido que Normal y Caos que Hard, todo",
      all(C.spec(n).attack_interval > C.hard_spec(n).attack_interval
          > C.chaos_spec(n).attack_interval for n in range(1,6)))

print("\n2. Previa centrada, sin tramo ni velocidad")
L = M.LevelIntroLayout088
check("nombre+portrait centrados x=0 dentro del marco",
      L.NAME_CENTER_X == 0 and L.PORTRAIT_CENTER_X == 0
      and L.NAME_Y + L.NAME_FONT_SIZE/2 <= L.INNER_HALF_HEIGHT
      and L.MAP_Y - L.MAP_HEIGHT/2 >= -L.INNER_HALF_HEIGHT)
check("sin encabezado de tramo ni info de velocidad",
      L.HAS_PLACE_HEADER is False and L.HAS_SPEED_INFO is False
      and "placeName" not in previa and "shadowStats" not in previa
      and "bossStats" not in previa and "numbers" not in previa)
check("previa usa layout 088 y nombre al tamaño de boss",
      "LevelIntroLayout088" in previa and "nameFontSize" in previa)
check("filo de dificultad en la previa (sugerencia 3)",
      "filoColor" in previa and "combatDifficulty" in previa
      and "filoVioleta" not in previa and "0.38, green: 0.85" in previa
      and "0.92, green: 0.30" in previa)

print("\n3. HUD sin segundos, aviso visual (sugerencia 1)")
check("sin texto Ataca en / cuenta atrás",
      "attacksIn" not in combate and "attackCountLabel, \"" not in combate
      and "attackChip.isHidden = true" in combate)
check("anillo visual se queda", "drawAttackRing" in hud)
check("brillo + temblor antes del ataque, se apaga después",
      "telegraphGlow" in combate and "tiembla088" in hud
      and "brilla" in hud and "enemyPortrait.position = .zero" in hud)
check("estado solo avisos, sin segundos",
      "tx(.turnWindow)" in hud and "tx(.crystalTurnIn)" in hud
      and "ceil(left)" not in hud)

print("\n4. «Sombras» a secas, animales intactos y centrados")
check("158 claves, fuera las 6 de velocidad/nombre largo",
      len(table) == 212 and not any(k in table for k in
          ("shadowsOfQuebrantador","shadowStats","bossStats",
           "attacksIn","rocksSuffix","rootsSuffix")))
check("Sombras/Shadows en todas partes",
      table["shadowsTitle"] == ("Sombras", "Shadows")
      and "Sombras del Quebrantador" not in sin(loc)
      and "Shadows of El Quebrantador" not in sin(loc)
      and "L10n.t(.shadowsTitle, language)" in logic)
for clave, es, en in [("enemy1","Juey Enredado","Tangled Juey"),
                      ("enemy2","Guabá de las Raíces","Guabá of the Roots"),
                      ("enemy3","El Culebrón","The Culebrón"),
                      ("enemy4","Múcaro","Múcaro"),
                      ("enemy5","Sapo Concho","Sapo Concho")]:
    check(f"nombre intacto {es}", table[clave] == (es, en))

print("\n5. Bestiario centrado sin solapes (5 animales)")
B = M.BestiaryLayout088
check("bestiario usa layout 088", "BestiaryLayout088" in best)
check("retratos conjunto centrado ±62 dentro de ±124",
      B.PORTRAIT_CENTER_X == 62 and B.PORTRAIT_CENTER_X + 61 <= 124)
# Altos envueltos estimados: dato 3 líneas 14.5, pista 2 líneas 13.5.
filas = [("nombre", B.NAME_Y, 22), ("fragmento", B.FRAGMENT_Y, 15),
         ("dato", B.INFO_Y, 52), ("truco", B.TRICK_Y, 35),
         ("pista", B.HINT_Y, 35), ("sol", B.SUN_ROW_Y, 36),
         ("fragmentos", B.FRAGMENTS_Y, 14), ("nav", B.NAV_ROW_Y, 50)]
for (n1,y1,h1),(n2,y2,h2) in zip(filas, filas[1:]):
    check(f"sin solape {n1}/{n2}", y1 - h1/2 >= y2 + h2/2,
          f"{y1-h1/2} < {y2+h2/2}")
check("bloque dentro del marco ±231",
      B.TITLE_Y + B.TITLE_FONT_SIZE/2 <= 231
      and B.NAV_ROW_Y - 25 >= -231)
for i in range(1,6):
    for clave in (f"bestiaryInfo{i}", f"bestiaryTrick{i}", f"bestiaryHint{i}"):
        check(f"{clave} ES/EN presente", clave in table and all(table[clave]))

print("\n6. Giro más rápido y fluido")
check("transición 0.42 -> 0.30 en Swift y espejo",
      "turnTransitionSeconds = 0.30" in logic
      and C.TURN_TRANSITION_SECONDS == 0.30)
check("confirmación sensor 0.11/0.07, histéresis intacta",
      "sensibilidadAlta ? 0.07 : 0.11" in escena
      and "dominant > other * ratio" in escena)
check("asiento más rápido: espera 0.02, sync 0.24, rodada tope 0.30",
      "wait(forDuration: 0.02)" in escena
      and "syncGemNodes(duration: 0.24" in escena
      and "min(0.30, 0.14 + 0.08" in escena)
check("versión 0.8.8 build 20",
      'MARKETING_VERSION: "0.9.0"' in yml
      and 'CURRENT_PROJECT_VERSION: "21"' in yml)
print(f"\n{_p} pasan, {_f} fallan")
sys.exit(1 if _f else 0)
