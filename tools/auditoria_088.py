#!/usr/bin/env python3
"""Auditoría 0.8.8: ataques más seguidos, previa/HUD limpios,
«Sombras», Bestiario centrado, aviso visual, filo previa, giro."""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
SWIFT = ROOT / "ProyectoGravedad"
p = f = 0
def check(n, c, d=""):
    global p, f
    if c: p += 1; print(f"  PASA  {n}")
    else: f += 1; print(f"  FALLA {n}" + (f"\n          {d}" if d else ""))
def leer(n): return (SWIFT/n).read_text()
def sin(t): return re.sub(r"//.*", "", t)
def funcion(t, firma):
    ini = t.index(firma); resto = t[ini+len(firma):]
    m = re.search(r"\n    func ", resto)
    return t[ini:ini+len(firma)+(m.start() if m else len(resto))]
menus, combate, escena = leer("GameSceneMenus.swift"), leer("GameSceneCombat.swift"), leer("GameScene.swift")
loc, logic, menu = leer("Localization.swift"), leer("CombatLogic.swift"), leer("MenuLogic.swift")
previa = sin(funcion(menus, "func showLevelIntro"))
best = sin(funcion(menus, "func showBestiary()"))
check("ataques -1.5 s en Swift (bosses y sombras)",
      all(s in logic for s in ("attackInterval: 10.5", "attackInterval: 9.5",
          "attackInterval: 8.5", "chaos ? 7.5 : hard ? 9.0 : 10.5")))
check("HP Normal bosses -5% reportado en código",
      all(f"enemyHP: {hp}" in logic for hp in (228,309,390,375,294)))
check("previa sin lugar ni números de velocidad",
      "placeName" not in previa and "shadowStats" not in previa
      and "bossStats" not in previa)
check("previa centrada layout 088 + filo dificultad",
      "LevelIntroLayout088" in previa and "filoColor" in previa
      and "hasPlaceHeader = false" in menu)
check("HUD sin segundos, anillo + brillo/temblor",
      "attacksIn" not in sin(combate) and "drawAttackRing" in combate
      and "telegraphGlow" in combate and "tiembla088" in combate)
check("«Sombras» a secas, sin nombre largo visible",
      "Sombras del Quebrantador" not in sin(loc)
      and "shadowsTitle" in logic)
check("animales intactos en localización",
      all(s in loc for s in ("Juey Enredado", "Guabá de las Raíces",
          "El Culebrón", "Múcaro", "Sapo Concho")))
check("Bestiario layout 088 centrado",
      "BestiaryLayout088" in best and "enum BestiaryLayout088" in menu)
check("giro 0.30 + confirmación corta + histéresis",
      "turnTransitionSeconds = 0.30" in logic
      and "sensibilidadAlta ? 0.07 : 0.11" in escena
      and "dominant > other * ratio" in escena)
check("sin 0.9.0: icono y Caos dorado+violeta siguen",
      "icono-sol" not in sin(menus + combate) and "filoVioleta" in previa)
print(f"\n{p} pasan, {f} fallan")
sys.exit(1 if f else 0)
