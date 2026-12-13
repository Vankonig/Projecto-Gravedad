#!/usr/bin/env python3
"""Auditoría 0.9.0 Parte 1: lo que entra y lo que NO se ve todavía.

Parte 2 = supers + amuletos. Parte 3 = Diario/Journal + tutorial +
música por tramo + sombras con truco + pantalla del cemí. Todo eso
queda dormido tras Parte090 (CombatLogic.swift); auditoria_090.py es
la del paquete completo y solo aplica con las tres partes encendidas.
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

check("banderas Parte090 apagadas (Parte 2/3 dormido)",
      logic.count("Bool { false }") >= 7)
check("5 vidas, escudo máx 5 solo Piedra del Sol",
      "playerMaxHP = 5" in logic and "shieldMax = 5" in logic
      and "fx.shield = sunCount * CombatBalance.sunShield" in logic)
check("gemas roja 5 azul 3 verde/dorada/violeta 3",
      "damagePerGem = [5, 3, 3, 3, 3]" in logic)
check("azul sin barra fantasma (fx gated + texto ES/EN)",
      "fx.abilityCharge = Parte090.supersEnabled" in logic
      and "Azul: pega 3." in loc and "llena la barra" not in loc)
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
check("menú principal 5 botones sin Diario",
      "btnJournal" not in menus and "showJournal()" not in vivos)
check("Ajustes sin Tutorial: repetir (6 botones 0.8.2)",
      "btnTutorialReplay" not in vivos
      and "SettingsLayout082.buttonY(index: i)" in menus)
check("tutorial no arranca",
      "startTutorialIfEligible" not in vivos and "tutorialEvent" not in vivos)
check("sin barra super ni gasto por portrait",
      "buildSuperBar" not in vivos and "superBar" not in combate
      and "portraitTouchBegan" not in escena and "caonaPortraitHit" not in escena)
check("amuletos no se escogen ni aplican, sin UI en previa",
      "addAmuletRow" not in vivos and "applyAmuletAtFightStart" not in vivos
      and "selectedAmulet = nil" in combate)
check("música por tramo no suena, ambiente anterior sí",
      "startMusic" not in vivos and "Music090" not in vivos
      and "startAmbience()" in combate
      and "Parte090.musicEnabled" in sound)
check("sombras sin truco", "updateShadowTrick" not in vivos)
check("liberar sin pantalla cemí (victoria 0.8.8)",
      "showCemiScreen" not in vivos
      and "showCombatVictory(spec, newFragment: isNew)" in combate)
check("código Parte 2/3 dormido y gated en GameScene090",
      all(g in s090 for g in (
          "guard Parte090.supersEnabled", "guard Parte090.amuletsEnabled",
          "guard Parte090.journalEnabled", "guard Parte090.tutorialEnabled",
          "guard Parte090.shadowTricksEnabled",
          "guard Parte090.cemiScreenEnabled")))
check("abilityCharge una vez por struct (MatchEffects+CombatState)",
      logic.count("var abilityCharge =") == 2)
check("progreso conservado, sin reseteo 090",
      "Reset090" not in logic + escena)
check("versión 0.9.0 (21)",
      '"0.9.0"' in (ROOT / "project.yml").read_text()
      and '"21"' in (ROOT / "project.yml").read_text())
print(f"\n{21 - len(fallos)}/21 auditoria 090 parte1")
sys.exit(1 if fallos else 0)
