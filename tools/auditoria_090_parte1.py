#!/usr/bin/env python3
"""Auditoría Parte 1 actualizada a Parte 3 (0.9.2 build 23).

Supers + amuletos (Parte 2) y Diario/tutorial/música/trucos/cemí
(Parte 3) viven; detalle en auditoria_091_parte2.py,
auditoria_092_parte3.py y auditoria_090.py (paquete completo).
"""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
SW = ROOT / "ProyectoGravedad"
def leer(n): return (SW / n).read_text()
menus, escena = leer("GameSceneMenus.swift"), leer("GameScene.swift")
combate, efectos = leer("GameSceneCombat.swift"), leer("GameSceneEffects.swift")
s090, loc, logic = leer("GameScene090.swift"), leer("Localization.swift"), leer("CombatLogic.swift")
sound, hud = leer("SoundEngine.swift"), leer("GameSceneHUD.swift")
vivos = escena + menus + combate + efectos
fallos = []
def check(n, c):
    print(("  PASA  " if c else "  FALLA ") + n)
    if not c: fallos.append(n)

check("banderas: las tres partes encendidas",
      logic.count("Bool { true }") == 7
      and "Bool { false }" not in logic)
check("5 vidas, sin escudos, Sol cura (0.9.3)",
      "playerMaxHP = 5" in logic and "shieldMax" not in logic
      and "fx.sunHeal = sunCount * CombatBalance.sunHeal" in logic)
check("gemas roja 5 azul 3 verde/dorada/violeta 3",
      "damagePerGem = [5, 3, 3, 3, 3]" in logic)
check("azul pega 3 y llena barra (fx gated + texto ES/EN)",
      "fx.abilityCharge = Parte090.supersEnabled" in logic
      and "Azul: pega 3, llena la barra de habilidades y a Kukú." in loc
      and "Blue: hits for 3 and fills the ability bar and Kukú." in loc)
check("Sol=Cemí 18%, no primera línea",
      "chanceEach = 0.18" in logic and "fightLines >= 2" in escena)
check("líneas rápidas + anti-vacío + aviso dorado 1 s",
      "LinePacing090" in escena and "aviso dorado" in escena)
check("HP enemigo geometría al rotar (cuartos 25/50/75)",
      "EnemyHPBarGeometry090" in hud)
check("icono sol dorado + bundle igual",
      (SW / "Assets.xcassets/AppIcon.appiconset/icon-1024.png").exists()
      and "com.vankonig.proyectogravedad" in (ROOT / "project.yml").read_text())
check("Caos solo dorado, fuera checks esquina y sombra verde",
      "filoVioleta" not in menus
      and "check.position = CGPoint(x: 96" not in menus
      and "bossGlowColor" not in menus)
check("menú principal 6 botones con Diario",
      "btnJournal" in menus and "showJournal()" in vivos)
check("Ajustes con Tutorial: repetir (7 botones Parte 3)",
      "btnTutorialReplay" in vivos
      and "SettingsLayout090.buttonY(index: i)" in menus)
check("tutorial arranca y escucha",
      "startTutorialIfEligible" in vivos and "tutorialEvent" in vivos)
check("barra super y gasto por portrait vivos (Parte 2)",
      "buildSuperBar()" in combate and "refreshSuperBar()" in combate
      and "portraitTouchBegan()" in escena and "caonaPortraitHit(point)" in escena)
check("amuletos se escogen en previa y se aplican (Parte 2)",
      "addAmuletRow(to: node)" in menus
      and "applyAmuletAtFightStart()" in combate
      and "loadAmulet()" in combate)
check("música por tramo viva + ambiente",
      "startMusic" in vivos and "Music090" in vivos
      and "startAmbience()" in combate
      and "Parte090.musicEnabled" in sound)
check("sombras con truco", "updateShadowTrick" in vivos)
check("liberar animal nuevo con pantalla cemí",
      "showCemiScreen" in vivos and "if isBoss && isNew {" in combate)
check("código Parte 2/3 gated en GameScene090",
      all(g in s090 for g in (
          "guard Parte090.supersEnabled", "guard Parte090.amuletsEnabled",
          "guard Parte090.journalEnabled", "guard Parte090.tutorialEnabled",
          "guard Parte090.shadowTricksEnabled",
          "guard Parte090.cemiScreenEnabled")))
check("abilityCharge una vez por struct (MatchEffects+CombatState)",
      logic.count("var abilityCharge =") == 2)
check("progreso conservado, sin reseteo 090",
      "Reset090" not in logic + escena)
check("versión 0.9.3 (24)",
      '"0.9.4"' in (ROOT / "project.yml").read_text()
      and '"25"' in (ROOT / "project.yml").read_text())
print(f"\n{21 - len(fallos)}/21 auditoria 090 parte1 (actualizada Parte 3)")
sys.exit(1 if fallos else 0)
