#!/usr/bin/env python3
"""Borikén 0.9.5 build 26: previa HARD/CAOS bajo la imagen, Kukú
automático por la mejor fila (8 gemas), anillos Caona/Kukú, Sol y
Cemí persistentes/coexistentes 18%+18%, expulsadas 1 corazón con
tope 2/línea, dev sin candado + toggle no destructivo + keypad
estático, ataques -0,5 s, dúo Hard, fusión Caos, animales Hard x2
y Caos x3, sin página de liberación con cemí."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import combat_logic_mirror as C
import board_logic_mirror as B
from board_logic_mirror import Board, Gem, Gravity
DOWN = Gravity.DOWN
from menu_logic_mirror import LevelIntroLayout088 as L

ROOT = pathlib.Path(__file__).parent.parent
def src(p): return (ROOT / p).read_text()
swift = {p.name: p.read_text()
         for p in (ROOT / 'ProyectoGravedad').glob('*.swift')}
todo = '\n'.join(swift.values())
loc = swift['Localization.swift']
menus = swift['GameSceneMenus.swift']
combat = swift['GameSceneCombat.swift']
s090 = swift['GameScene090.swift']
scene = swift['GameScene.swift']

fallos = []
def check(nombre, cond):
    if not cond: fallos.append(nombre)

check('version 0.9.5/26', '"0.9.5"' in src('project.yml')
      and '"26"' in src('project.yml') and '?? "0.9.5"' in menus)

# 1. Previa: sello bajo imagen/marco, centrado, misterio debajo
check('sello bajo marco hard', L.SEAL_Y == 4.0
      and L.PORTRAIT_Y - 75 > L.SEAL_Y + 10)
check('sello centrado', 'sello.position = CGPoint(x: 0' in menus)
check('misterio bajo sello', L.MYSTERY_Y == -26.0 < L.SEAL_Y - 14)
check('nombre previa nivel comun', L.NAME_Y == 186.0)

# 3. Kukú: 10 -> 8 gemas, automatico, mejor fila ponderada
check('kuku 8 gemas', C.KUKU_GEMS_NEEDED == 8
      and C.KUKU_MAX_CHARGE == 32 and C.KUKU_CHARGE_PER_GEM == 4)
check('kuku sin tap', 'activateKuku()' not in scene
      and 'kukuHit(point)' not in scene)
check('kuku automatico bucle', 'dispararAutomaticos' in s090
      and 'volarKuku' in s090 and 'co-quí' in loc.lower())
b = Board()
for x in range(6):
    b.set_gem((x, 0), Gem(id=10 + x, type=0))          # fila 6 gemas
for x in range(5):
    b.set_gem((x, 1), Gem(id=20 + x, type=2))
b.set_gem((5, 1), Gem(id=25, type=B.SUN_TYPE))         # 5 + Sol gana
row, step = b.kuku_row_step(DOWN)
check('kuku mejor fila con Sol', row == 1 and step.sun_cleared == 1
      and len(step.cleared) == 6)
b2 = Board()
for x in range(6):
    b2.set_gem((x, 3), Gem(id=30 + x, type=1))
row2, step2 = b2.kuku_row_step(DOWN)
fx = C.MatchEffects.compute_step(step2, 1, False)
check('kuku fila cobra como match', row2 == 3
      and len(step2.cleared) == 6 and fx.kuku_charge > 0)

# Anillos y brillos Caona
check('anillo caona azul/violeta', 'caonaRingArc' in s090
      and 'superGlow' in s090 and 'canFourSkies' in s090)
check('sin borde dorado permanente caona',
      'innerRing' not in s090 or 'piedra' in scene)
check('anillo kuku redondo', 'kukuRingArc' in s090
      and 'kukuBar.isHidden = true' in todo)
check('hit caona intacto', 'caonaPortraitHit' in s090
      and 'portraitHitMin' in todo)
check('efectos supers', 'tiempoQuieto' in s090
      and 'cuatroCielos' in s090 and 'boardFramePath' in s090)

# 4. Sol/Cemi: 18% independiente, coexisten, persisten
check('tiradas independientes', C.special_rolls(0.1, 0.1) == (True, True)
      and C.special_rolls(0.5, 0.1) == (False, True)
      and C.SPECIAL_CHANCE_EACH == 0.18)
b = Board(); b.begin_fight(is_boss=False)
check('coexisten', b.spawn_cemi(DOWN, 0, False, 1) is not None
      and b.spawn_sun(DOWN, 1, False, 2) is not None
      and b.cemi_count() == 1 and b.sun_count() == 1)
check('max 1 cada', b.spawn_cemi(DOWN, 2, False, 3) is None
      and b.spawn_sun(DOWN, 3, False, 4) is None)
r = b.insert_line(DOWN, [0, 1, 2, 3, 4, 0], next_id=100)
check('persisten con linea nueva', b.cemi_count() == 1
      and b.sun_count() == 1 and r.cemi_removed == []
      and r.sun_removed == [])
check('brillo suave especiales', 'brilloEspecial' in scene)

# 5. Expulsadas: 1 corazon/gema, tope 2 por linea, roca 0
check('expulsada 1 corazon', C.EXPELLED_DAMAGE == 1)
check('tope 2 por linea', C.expelled_hearts(1) == 1
      and C.expelled_hearts(2) == 2 and C.expelled_hearts(6) == 2
      and C.expelled_hearts(0) == 0)
check('escena usa tope', 'expelledHearts(gemsOut:' in scene)

# 6. Ajustes/dev/keypad
check('ajustes titulo 186', 'static let titleY = 186.0'
      in swift['MenuLogic.swift'])
check('sin candado visual dev',
      'if item.0 == "btnDevLock"' not in menus)
check('toggle dev unlock', 'btnDevUnlockAll' in menus
      and 'developerUnlockAll' in loc)
p0 = C.GameProgress()
p1 = p0.with_dev_unlock_all(True)
check('dev unlock no destructivo', p1 is not p0
      and len(getattr(p1, 'completed_normal', p1.__dict__.get(
          'completed_normal', []))) >= 0
      and p0.with_dev_unlock_all(False).__dict__ == p0.__dict__)
check('keypad estatico', 'refreshDevDots()' in menus
      and 'devDotNodes' in menus)
digit = menus[menus.index('hasPrefix("btnDevDigit")'):]
handler = digit[:digit.index('switch name')]
check('digito no recrea pantalla',
      'refreshDevDots()' in handler
      and handler.count('showSettings()') == 1)  # solo al acertar

# Ataques -0,5 s todas dificultades
check('ataques jefes normal', [C.LEVELS[i].attack_interval
      for i in range(5)] == [8.5, 7.5, 7.5, 6.5, 6.5])
check('ataques jefes hard', [C.hard_spec(n).attack_interval
      for n in range(1, 6)] == [7.0, 6.0, 6.0, 5.0, 5.0])
check('ataques jefes caos', [C.chaos_spec(n).attack_interval
      for n in range(1, 6)] == [6.0, 5.0, 5.0, 4.0, 4.0])

# Animales Hard x2 / Caos x3
check('hp hard x2', [C.hard_spec(n).enemy_hp for n in range(1, 6)]
      == [450, 600, 780, 750, 600])
check('hp caos x3', [C.chaos_spec(n).enemy_hp for n in range(1, 6)]
      == [675, 900, 1170, 1125, 900])
check('progresion dificultad hp/ataque/linea', all(
      C.LEVELS[n-1].enemy_hp < C.hard_spec(n).enemy_hp
      < C.chaos_spec(n).enemy_hp
      and C.LEVELS[n-1].attack_interval
      > C.hard_spec(n).attack_interval
      > C.chaos_spec(n).attack_interval
      and C.LEVELS[n-1].line_interval
      > C.hard_spec(n).line_interval
      > C.chaos_spec(n).line_interval for n in range(1, 6)))

# Duo Hard Sombras
for node, total, reparto in ((1, 330, [165, 165]), (12, 435, [218, 217]),
                             (23, 540, [270, 270]), (34, 540, [270, 270]),
                             (45, 540, [270, 270])):
    f = C.ShadowFight.for_node_difficulty(node, 'hard', 1)
    check(f'duo hard nodo {node}', f.group_size == 2
          and f.total_hp == total and list(f.hp_per_shadow) == reparto
          and f.attack_interval_for(0) == 9.0
          and f.attack_interval_for(1) == 11.0)
check('barras duo compactas apiladas', 'violetHPPill' in combat
      and 'shadowBlack' in combat and 'shadowViolet' in combat)

# Fusion Caos Sombras: tabla por tramo, HP total intacto
tabla = [('rocks', 'stealCharge'), ('roots', 'darkness'),
         ('rocks', 'turnGravity'), ('darkness', 'stealCharge'),
         ('mud', 'roots')]
for seg, node in enumerate((1, 12, 23, 34, 45)):
    f = C.ShadowFight.for_node_difficulty(node, 'chaos', 4)
    check(f'fusion caos tramo {seg+1}', f.group_size == 1
          and f.chaos_attacks() == tabla[seg]
          and f.attack_interval_for(0) == 5.5
          and f.attack_interval_for(1) == 8.5)
check('hp caos sombras intacto',
      [C.ShadowFight.for_node_difficulty(n, 'chaos', 1).total_hp
       for n in (1, 12, 23, 34, 45)] == [360, 465, 555, 555, 555])
check('fusion mitad negra mitad violeta',
      'chaosFusionActive ? 0.70' in combat
      and 'shadowFusion' in combat and 'chaosFusionInfo' in menus)

# Sin pagina de liberacion con cemi: victoria directa
check('sin pantalla cemi', 'showCemiScreen' not in todo
      and 'CemiScreen090' not in todo
      and 'cemiScreenLine' not in todo
      and not (ROOT / 'ProyectoGravedad/Assets.xcassets'
               / 'cemi-pantalla.imageset').exists())
check('victoria directa', 'showCombatVictory(spec, newFragment: isNew)'
      in combat)

# Textos ES/EN nuevos
for clave in ('developerUnlockAll', 'shadowBlack', 'shadowViolet',
              'hardDuoInfo', 'shadowFusion', 'chaosFusionInfo',
              'atkRocks', 'atkRoots', 'atkDarkness', 'atkMud',
              'atkTurn', 'atkSteal'):
    check(f'loc {clave}', f'.{clave}:' in loc)

if fallos:
    print('FALLOS 0.9.5:', *fallos, sep='\n - ')
    sys.exit(1)
print('test_095 OK')
