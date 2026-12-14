#!/usr/bin/env python3
"""Borikén 0.9.7 build 28: Cuatro Cielos hold funciona y texto
centrado legible; portrait enemigo sin vibración constante;
anillo ataque un lado un color salvo Hard dúo."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import combat_logic_mirror as C
from menu_logic_mirror import FloatingTextLayout097
ROOT = pathlib.Path(__file__).parent.parent
def src(p): return (ROOT/p).read_text()
swift = {p.name: p.read_text() for p in (ROOT/'ProyectoGravedad').glob('*.swift')}
todo = '\n'.join(swift.values()); loc = swift['Localization.swift']
combat = swift['GameSceneCombat.swift']; s090 = swift['GameScene090.swift']
scene = swift['GameScene.swift']; logic = swift['CombatLogic.swift']
menu = swift['MenuLogic.swift']
fallos=[]
def check(n,c):
    if not c: fallos.append(n)
check('version 0.9.7/28', '"0.9.7"' in src('project.yml') and '"28"' in src('project.yml'))
check('hold 0.35 swift+mirror', 'holdSeconds = 0.35' in logic and C.SUPER_HOLD_SECONDS == 0.35)
check('hit frame completo min88', 'portraitHitMin = 88.0' in menu and 'caonaMarcoNode.size.width + 36' in s090)
check('respaldo al soltar', s090.index('checkPortraitHold()', s090.index('func portraitTouchEnded')) < s090.index('portraitTouchActive = false', s090.index('func portraitTouchEnded')))
check('mover dedo no cancela', 'if portraitTouchActive { checkPortraitHold(); return }' in scene)
check('texto corto ES/EN', 'Mantén: Cuatro Cielos' in loc and 'Hold: Four Skies' in loc and 'Mantén apretado el retrato' not in loc)
check('texto centrado pantalla', 'punto.x = boardCenter.x' in s090 and 'punto.y = boardCenter.y' in s090)
# clamp: hint centrado en portrait izquierda ya no se corta
cx, cy = FloatingTextLayout097.clamped(-150, -300, 190, 20, 390, 844, False)
check('clamp no corta izquierda', cx - 190/2 >= -195 + 10)
check('clamp lateral', abs(FloatingTextLayout097.clamped(0,0,60,30,390,844,True)[0]) == 0)
check('sin tiembla ni respiracion enemigo', 'tiembla088' not in todo and 'enemyPortrait.run(SKAction.repeatForever' not in todo)
check('pulso breve 2', 'for _ in 0..<2' in combat and '0.11' in combat)
check('fusion un anillo un color', 'key: "fusion"' in combat and 'max(fracciones[0], fracciones[1])' in combat)
check('segundo anillo solo hard', combat.count('secondAttackRing.isHidden = !hardDuoActive') >= 3 and 'secondAttackRing.isHidden = false' in combat)
check('duo dos colores', 'halfRingPath' in combat and 'secondAttackRing.strokeColor = HUDPalette.tinta' in combat)
check('estado caos corto', 'Negra: {0} · Violeta: {1}' in loc and 'Caos: fusión negra+violeta' not in loc)
check('diario fusion anillo', 'key: "fusion"' in combat)
menus = swift['GameSceneMenus.swift']
check('derrota sin animo ni linea', 'caonaNoGiveUp' not in menus and 'defeatBossLine' not in menus and 'defeatShadowLine' not in menus)
check('nombre criatura victoria derrota', menus.count('creatureEndName(spec)') >= 2 and 'shadowsTitle' in menus)
check('layouts nombre centrado', 'nameY = -16.0' in menu and 'nameY = -68.0' in menu)
check('historia 4 paginas', 'storyPages = 4' in swift['CombatLogic.swift'])
check('historia titulos sin capitulos', all(x in loc for x in ['La Isla del Encanto','La llegada del Quebrantador','La última esperanza','El gran corazón']) and 'Capítulo' not in loc)
check('historia diario y adventure', 'historia-' in s090 and 'showStoryIntro' in menus and 'btnStorySkip' in menus and 'storySeen' in menus)
check('diario recortes historia', all(x in s090 for x in ['diario-caona','diario-kuku','diario-quebrantador','diario-sombras']))
check('ver otra vez piedra', 'btnStoryReplay' in s090 and 'forceTexture: true' in s090 and 'Ver otra vez' in loc)
check('combate igual historia', 'diario-caona' in scene and 'diario-kuku' in s090)
check('diario esencial sombras nombre', 'Criaturas de la oscuridad' in loc and 'width: 88, height: 88' in s090 and 'y: 84' in s090)
if fallos:
    print('FALLOS:', fallos); sys.exit(1)
print('test_097 OK')
