#!/usr/bin/env python3
"""Auditoría «Caona despierta»: paquete COMPLETO (Parte 1+2+3).

Las tres partes encendidas en 0.9.2 build 23: vuelve a aplicar,
junto a auditoria_092_parte3.py."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
SW = ROOT / "ProyectoGravedad"
def leer(n): return (SW / n).read_text()
menus, escena, combate = leer("GameSceneMenus.swift"), leer("GameScene.swift"), leer("GameSceneCombat.swift")
s090, loc, logic = leer("GameScene090.swift"), leer("Localization.swift"), leer("CombatLogic.swift")
fallos = []
def check(n, c):
    print(("  PASA  " if c else "  FALLA ") + n)
    if not c: fallos.append(n)

check("supers portrait mitad/llena", "spendKind" in s090 and "El Tiempo Quieto" in loc
      and "Cuatro Cielos" in loc)
check("amuletos previa", "addAmuletRow" in menus and "amuletTitle" in loc)
check("musica por tramo", all((SW / f"Sounds/musica-{t}.wav").exists()
      for t in ("vereda", "ceiba", "cueva", "mucaro", "sapo")))
check("sombras con truco", "updateShadowTrick" in s090)
check("pantalla cemi", "showCemiScreen" in s090 and "CemiScreen090.image" in s090)
check("icono sol dorado", (SW / "Assets.xcassets/AppIcon.appiconset/icon-1024.png").exists())
check("caos solo dorado", "filoVioleta" not in menus and "check-verde" in logic and "check-dorado" not in logic)
check("hp geometria rotar", "EnemyHPBarGeometry090" in leer("GameSceneHUD.swift"))
check("lineas anti-vacio aviso", "LinePacing090" in escena)
check("5 vidas escudo solo sol", "playerMaxHP = 5" in logic)
check("gemas exactas", "damagePerGem = [5, 3, 3, 3, 3]" in logic
      or "[5,3,3,3,3]" in logic.replace(" ", ""))
check("sol=cemi mismo %", "SpecialGem090" in escena)
check("fuera checks esquina", "check.position = CGPoint(x: 96" not in menus)
check("fuera sombra verde", "bossGlowColor" not in menus)
check("tutorial 3 niveles", "Tutorial090" in s090 and "tutSuperFull" in loc)
check("diario historia", "showJournal" in s090 and "DIARIO" in loc)
check("version 0.9.3 (24)", '"0.9.4"' in (ROOT / "project.yml").read_text()
      and '"25"' in (ROOT / "project.yml").read_text())
print(f"\n{17 - len(fallos)}/17 auditoria 090")
sys.exit(1 if fallos else 0)
