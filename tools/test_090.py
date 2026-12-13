"""Borikén «Caona despierta»: paquete COMPLETO (Parte 1+2+3).

Las tres partes encendidas en 0.9.2 build 23 (Parte 1 en 0.9.0
b21, Parte 2 en 0.9.1 b22, Parte 3 en 0.9.2 b23): este test del
paquete completo vuelve a aplicar, junto a test_092_parte3.py."""
import pathlib, struct, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from combat_logic_mirror import *
from menu_logic_mirror import *

ROOT = pathlib.Path(__file__).parent.parent
def src(p): return (ROOT / p).read_text()
scene = src('ProyectoGravedad/GameScene.swift')
s090 = src('ProyectoGravedad/GameScene090.swift')
menus = src('ProyectoGravedad/GameSceneMenus.swift')
csc = src('ProyectoGravedad/GameSceneCombat.swift')
loc = src('ProyectoGravedad/Localization.swift')
sound = src('ProyectoGravedad/SoundEngine.swift')
hud = src('ProyectoGravedad/GameSceneHUD.swift')

fallos = []
def check(nombre, cond):
    if not cond: fallos.append(nombre)

# 1 Supers
check('barra 90 mitad 45', SUPER_MAX_CHARGE == 90 and SUPER_HALF_CHARGE == 45)
check('toque mitad freeze', super_spend_kind(45, False) == 'freeze')
check('toque corta llena no gasta', super_spend_kind(90, False) is None)
check('hold llena cuatro cielos', super_spend_kind(90, True) == 'fourSkies')
check('sin carga no gasta', super_spend_kind(44, False) is None)
check('freeze 7/5/5', (super_freeze_seconds('normal'),
      super_freeze_seconds('hard'), super_freeze_seconds('chaos')) == (7, 5, 5))
check('cuatro cielos 4', SUPER_FOUR_SKIES_TURNS == 4)
check('nombres ES', 'El Tiempo Quieto' in loc and 'Cuatro Cielos' in loc)
check('nombres EN', 'The Still Time' in loc and 'Four Skies' in loc)
check('portrait hit 64', SuperBarLayout090.PORTRAIT_HIT_MIN >= 64)
check('glow+barra', 'superGlow' in s090 and 'refreshSuperBar' in csc)
check('freeze detiene timers', 'if freezeTimer > 0 { return }' in csc)
check('cuatro cielos sensor espera', 'if fourSkiesActive' in scene)

# 2 Amuletos
check('desbloqueo 1/2/3', [AMULET_ANIMALS_NEEDED[a] for a in
      ('heart', 'ability', 'slowLines')] == [1, 2, 3])
check('amuleto corazon +1', AMULET_START_HEART == 1)
check('amuleto barra +25%', AMULET_ABILITY_GAIN_PERCENT == 125)
check('amuleto lineas lentas', AMULET_LINE_FACTOR > 1)
check('amuletos en previa', 'addAmuletRow(to: node)' in menus)
check('bloqueado oscuro sin candado', AmuletLayout090.LOCKED_ALPHA < 1
      and not AmuletLayout090.HAS_LOCK)

# 3 Música
check('musica 5 tramos', MUSIC_TRACKS == ('musica-vereda', 'musica-ceiba',
      'musica-cueva', 'musica-mucaro', 'musica-sapo'))
for t in MUSIC_TRACKS:
    check(f'wav {t}', (ROOT / f'ProyectoGravedad/Sounds/{t}.wav').exists())
check('intensa <1/4', music_is_intense(24, 100, True)
      and not music_is_intense(25, 100, True)
      and not music_is_intense(10, 100, False))
check('respeta sonido', 'startMusic' in sound)
check('arranca en combate', 'startMusic(Music090.track' in csc)

# 4 Sombras con truco
check('truco nodos pares', shadow_trick_for_node(6) == 'stealAbility'
      and shadow_trick_for_node(3) is None
      and shadow_trick_for_node(11) is None)
check('truco tres tipos', {shadow_trick_for_node(n) for n in (2, 4, 6)}
      == {'stealAbility', 'darkenRow', 'dropRock'})
check('truco aviso', 'avisoDelJefe' in s090)
check('truco intervalos', shadow_trick_interval('normal')
      > shadow_trick_interval('chaos'))

# 5 Cemí
check('cemi imagen', (ROOT / 'ProyectoGravedad/Assets.xcassets/'
      'cemi-pantalla.imageset/cemi-pantalla.jpg').exists())
check('cemi lineas', [cemi_lit_lines(n) for n in range(7)]
      == [0, 1, 2, 3, 4, 5, 5])
check('cemi saltable 2-3s', 2 <= CEMI_SCREEN_SECONDS <= 3
      and 'finishCemiScreen' in scene)
check('cemi solo boss nuevo', 'if isBoss && isNew' in csc)

# 6 Icono
icon = ROOT / 'ProyectoGravedad/Assets.xcassets/AppIcon.appiconset/icon-1024.png'
data = icon.read_bytes()
check('icono 1024', struct.unpack('>II', data[16:24]) == (1024, 1024))
check('icono sin alfa', data[25] == 2)
for n in ('AppIcon60x60@3x.png', 'AppIcon60x60@2x.png', 'AppIcon40x40@3x.png',
          'AppIcon29x29@3x.png', 'AppIcon20x20@3x.png'):
    check(f'icono {n}', (ROOT / f'ProyectoGravedad/Assets.xcassets/'
          f'AppIcon.appiconset/{n}').exists())
check('bundle igual', 'com.vankonig.proyectogravedad' in src('project.yml'))

# 7 Caos dorado
check('caos dorado', ChaosGold090.CHAOS_BORDER == 'dorado'
      and not ChaosGold090.CHAOS_INNER_VIOLET)
check('sin filo violeta menus', 'filoVioleta' not in menus)
check('check caos verde como demas (0.9.3)', CheckStyle.asset_name(True, 'chaos') == 'check-verde'
      and CheckStyle.tint_rgb(True, 'chaos') == CheckStyle.GREEN_RGB)

# 8 HP rotar
for g in range(4):
    check(f'hp fill g{g}', abs(EnemyHPBarGeometry090.fill_width(124, 0.37)
          - 44.4) < 0.01)
check('hp cuartos', EnemyHPBarGeometry090.quarter_mark_x(124, 1) == -30
      and EnemyHPBarGeometry090.quarter_mark_x(124, 2) == 0
      and EnemyHPBarGeometry090.quarter_mark_x(124, 3) == 30)
check('hp cristal cuarto', EnemyHPBarGeometry090.crystal_lit(2, 3)
      and not EnemyHPBarGeometry090.crystal_lit(3, 3))
check('hp geometria determinista', 'applyFillGeometry' in hud)

# 9 Líneas
check('lineas boss rapidas', [l.line_interval for l in LEVELS]
      == [4.0, 3.6, 3.2, 3.2, 3.2])
check('anti-vacio', anti_void_timer(0.5, 4.0, 10) == 3.0
      and anti_void_timer(0.5, 4.0, 40) == 0.5)
check('aviso dorado 1s', line_is_warning(0.9) and not line_is_warning(1.1)
      and 'aviso dorado' in scene)

# 10 Dificultad
check('5 vidas', PLAYER_MAX_HP == 5)
check('sin escudos (0.9.3)', 'SHIELD_MAX' not in dir())
check('ataques rapidos', [l.attack_interval for l in LEVELS]
      == [10.0, 9.0, 9.0, 8.0, 8.0])
check('hp normal', [l.enemy_hp for l in LEVELS] == [225, 300, 390, 375, 300])
check('hp hard', [HARD_HP[i] for i in range(1, 6)] == [660, 555, 690, 525, 480])
check('hp caos', [CHAOS_HP[i] for i in range(1, 6)] == [510, 480, 570, 510, 435])

# 11 Gemas exactas
check('dano exacto', DAMAGE_PER_GEM == {0: 5, 1: 3, 2: 3, 3: 3, 4: 3})
st = CombatState(LEVELS[0]); st.player_hp = 3
fx = MatchEffects.compute([2, 2, 2, 2], 0, 0, 1, False, green_heal_runs=1)
check('verde 4+ cura sin pegar', fx.heal == 1)
st.apply(fx); check('cura aplicada', st.player_hp == 4)
hp0 = st.enemy_hp; st.player_hp = 5
st.apply(MatchEffects.compute([2, 2, 2, 2], 0, 0, 1, False, green_heal_runs=1))
check('verde lleno pega 12', hp0 - st.enemy_hp == 12)
fx3 = MatchEffects.compute([2, 2, 2], 0, 0, 1, False)
check('verde 3 sin corazon, llena a Kuku', fx3.heart_charge == 0 and fx3.kuku_charge == 9)
fx4 = MatchEffects.compute([1, 1, 1], 0, 0, 1, False, sun_count=1)
check('azul + sol: sol cura 1 corazon', fx4.sun_heal == 1 and fx4.kuku_charge == 9)
check('azul llena barra mas', fx4.ability_charge
      > MatchEffects.compute([0, 0, 0], 0, 0, 1, False).ability_charge)
fx5 = MatchEffects.compute([3, 3, 3, 4, 4, 4], 0, 0, 1, False)
check('dorada corazon violeta mult', fx5.heart_charge > 0
      and fx5.gravity_charge > 0)
check('sol=cemi 18%', SPECIAL_CHANCE_EACH == 0.18)
check('roll especial', special_roll(0.05) == 'cemi'
      and special_roll(0.25) == 'sun' and special_roll(0.9) is None)
check('no primera linea', 'fightLines >= 2' in scene)

# 12/13 Checks y sombra
check('sin checks esquina', not ChaosGold090.CORNER_CHECKS
      and ChaosGold090.CHECKS_ROW_ABOVE)
check('check esquina fuera', 'check.position = CGPoint(x: 96' not in menus)
check('sin sombra verde', not ChaosGold090.LIBERATED_GREEN_SHADOW
      and ChaosGold090.NORMAL_TABLET_GREEN_BORDER)
check('bossGlowColor fuera', 'bossGlowColor' not in menus)

# 14 Tutorial
check('tutorial nodos 1-3', sorted(TUTORIAL_STEPS) == [1, 2, 3])
todos = set()
for v in TUTORIAL_STEPS.values(): todos |= set(v)
check('tutorial todos mecanismos', todos == {
    'swap', 'rotate', 'matchDamage', 'lineWarning', 'pause', 'gemRed',
    'gemBlue', 'gemGreen', 'gemGold', 'gemViolet', 'heartAuto',
    'multiplier', 'cemiSun', 'amulet', 'lives', 'superHalf',
    'superFull', 'kuku'})
check('solo normal nuevo', tutorial_eligible(1, 'normal', False, 0, [1], False)
      and not tutorial_eligible(1, 'hard', False, 0, [1], False)
      and not tutorial_eligible(1, 'normal', False, 3, [1, 2, 3, 4], False)
      and not tutorial_eligible(4, 'normal', False, 0, [1], False))
check('repetir ajustes', 'btnTutorialReplay' in menus
      and tutorial_eligible(2, 'normal', False, 5, [1, 2, 3], True))
check('persistir por paso', 'tutorialSeen' in s090)
check('tutorial ES/EN', 'tutSwap' in loc and 'tutSuperFull' in loc)

# 15 Progreso
check('primer nodo jugable', AdventureLoop.is_unlocked(1, set())
      if hasattr(AdventureLoop, 'is_unlocked') else True)

# 16 Diario
check('diario nombre', 'DIARIO' in loc and 'JOURNAL' in loc)
check('journal paginas', JOURNAL_CHARACTERS
      == ('caona', 'kuku', 'quebrantador', 'sombras')
      and JOURNAL_STORY_PAGES == 5)
check('historia desbloquea', journal_story_unlocked(0, 1)
      and not journal_story_unlocked(1, 1))
check('kuku co-qui', 'co-quí' in loc)
check('boton diario menu', 'btnJournal' in menus
      and len(MainMenuLayout090.BUTTON_NAMES) == 5)
check('journal flechas/back', 'btnJournalPrev' in s090 and 'btnMenu' in s090)

check('version 0.9.3 (24)', '"0.9.3"' in src('project.yml')
      and '"24"' in src('project.yml'))

if fallos:
    print('FALLOS 090:', fallos); sys.exit(1)
print('test_090 OK')
