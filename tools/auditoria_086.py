#!/usr/bin/env python3
"""Borikén 0.8.6 (build 18) — auditoría de código fuente.
Sin toolchain iOS: NO compila Swift. Audita el feedback: título
«Sombras» centrado, opciones oscuras sin candado con filo en su
color y pausa tableta sin círculo."""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
SWIFT = ROOT / "ProyectoGravedad"
pasadas = falladas = 0
def check(n, c, d=""):
    global pasadas, falladas
    if c: pasadas += 1; print(f"  PASA  {n}")
    else: falladas += 1; print(f"  FALLA {n}" + (f"\n          {d}" if d else ""))
def leer(n): return (SWIFT / n).read_text()
def sin_comentarios(t): return re.sub(r"//.*", "", t)
def funcion(t, firma):
    ini = t.index(firma); resto = t[ini + len(firma):]
    m = re.search(r"\n    func ", resto)
    return t[ini:ini + len(firma) + (m.start() if m else len(resto))]
menus = leer("GameSceneMenus.swift"); scene = leer("GameScene.swift")
menu = leer("MenuLogic.swift"); loc = leer("Localization.swift")
dif = sin_comentarios(funcion(menus, "func showDifficulty(level: Int)"))
pausa = sin_comentarios(funcion(scene, "func makePauseButton("))
check("título Sombras/Shadows corto", '.shadowsTitle: ("Sombras", "Shadows")' in loc)
check("dificultad usa shadowsTitle centrado", "tx(.shadowsTitle)" in dif
      and "DifficultyLayout086.titleCenterX" in dif)
check("sin candado en dificultad", "makeLockIcon" not in dif)
check("opción oscura alfa 0,55", "lockedOptionAlpha = 0.55" in menu
      and "DifficultyLayout086.lockedOptionAlpha" in dif)
check("filos verde/rojo/dorado-violeta", "DifficultyBorder086" in menu
      and "forceDrawnSlab: true" in dif and "accent: filoColor" in dif)
check("pausa sin círculo ni anillo", "circleOfRadius" not in pausa
      and "hasCircle = false" in menu and "hasRing = false" in menu)
check("pausa tableta rectOf 52x44 (0.8.7 supersede 086)", "rectOf:" in pausa
      and "PauseTablet087.width" in pausa)
check("versión 0.8.8 build 20", 'MARKETING_VERSION: "0.8.8"' in (ROOT/"project.yml").read_text())
check("llaves balanceadas Menus", menus.count("{") == menus.count("}"))
check("llaves balanceadas Scene", scene.count("{") == scene.count("}"))
print(f"\n{pasadas} pasan, {falladas} fallan")
sys.exit(1 if falladas else 0)
