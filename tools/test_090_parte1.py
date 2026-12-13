"""Borikén Parte 1 (0.9.0) actualizada a Parte 3 (0.9.2 b23).

Lo de Parte 1 (balance/gemas/líneas/HP/icono/Caos dorado) sigue
mandando; supers + amuletos (Parte 2) y Diario/tutorial/música/
trucos/cemí (Parte 3) están ENCENDIDOS. Detalle en
test_091_parte2.py, test_092_parte3.py y test_090.py (completo).
"""
import pathlib, re, struct, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from combat_logic_mirror import *
import combat_logic_mirror as C
from menu_logic_mirror import *
import menu_logic_mirror as M

ROOT = pathlib.Path(__file__).parent.parent
def src(p): return (ROOT / p).read_text()
scene = src('ProyectoGravedad/GameScene.swift')
s090 = src('ProyectoGravedad/GameScene090.swift')
menus = src('ProyectoGravedad/GameSceneMenus.swift')
csc = src('ProyectoGravedad/GameSceneCombat.swift')
effects = src('ProyectoGravedad/GameSceneEffects.swift')
loc = src('ProyectoGravedad/Localization.swift')
sound = src('ProyectoGravedad/SoundEngine.swift')
hud = src('ProyectoGravedad/GameSceneHUD.swift')
logic = src('ProyectoGravedad/CombatLogic.swift')
menulogic = src('ProyectoGravedad/MenuLogic.swift')
balance = src('tools/balance_090.py')
vivos = scene + menus + csc + effects  # fuera del archivo dormido

fallos = []
def check(nombre, cond):
    if not cond: fallos.append(nombre)

# 0 Banderas: las tres partes encendidas, en Swift y espejo
for flag in ('supersEnabled', 'amuletsEnabled', 'journalEnabled',
             'tutorialEnabled', 'musicEnabled', 'shadowTricksEnabled',
             'cemiScreenEnabled'):
    check(f'Parte090.{flag} true',
          f'static var {flag}: Bool {{ true }}' in logic)
check('espejo flags todo on', all([
    C.PARTE090_SUPERS, C.PARTE090_AMULETS, C.PARTE090_JOURNAL,
    C.PARTE090_TUTORIAL, C.PARTE090_MUSIC, C.PARTE090_SHADOW_TRICKS,
    C.PARTE090_CEMI_SCREEN]))
# Una declaración por struct: MatchEffects y CombatState (CI 0.9.0).
check('abilityCharge una vez por struct',
      len(re.findall(r'var abilityCharge =', logic)) == 2
      and 'var abilityGainPercent = 100' in logic)

# 1 Parte 1: 5 vidas, escudo máx 5 solo Piedra del Sol
check('5 vidas', PLAYER_MAX_HP == 5 and 'playerMaxHP = 5' in logic)
check('escudo max 5', SHIELD_MAX == 5 and 'shieldMax = 5' in logic)
check('verde sin escudo',
      MatchEffects.compute([2, 2, 2], 0, 0, 1, False).shield == 0)
check('azul sin escudo',
      MatchEffects.compute([1, 1, 1], 0, 0, 1, False).shield == 0)
check('sol +1 escudo',
      MatchEffects.compute([1, 1, 1], 0, 0, 1, False,
                           sun_count=1).shield == 1)
st = CombatState(LEVELS[0]); st.shield = 5
st.apply(MatchEffects.compute([0, 0, 0], 0, 0, 1, False, sun_count=1))
check('escudo tope 5', st.shield == 5)

# 2 Enemigos un poco más rápidos que 0.8.8 + HP de las notas
check('ataques boss', [l.attack_interval for l in LEVELS]
      == [10.0, 9.0, 9.0, 8.0, 8.0])
check('hp normal', [l.enemy_hp for l in LEVELS] == [75, 100, 130, 125, 100])
check('hp hard', [HARD_HP[i] for i in range(1, 6)]
      == [220, 185, 230, 175, 160])
check('hp caos', [CHAOS_HP[i] for i in range(1, 6)]
      == [170, 160, 190, 170, 145])

# 3 Gemas exactas (azul pega 3 Y llena la barra, Parte 2)
check('dano exacto', DAMAGE_PER_GEM == {0: 5, 1: 3, 2: 3, 3: 3, 4: 3}
      and 'damagePerGem = [5, 3, 3, 3, 3]' in logic)
azul = MatchEffects.compute([1, 1, 1], 0, 0, 1, False)
check('azul pega 9 y carga barra (extra azul)',
      azul.raw_damage == 9 and azul.ability_charge == 12
      and azul.ability_charge > MatchEffects.compute(
          [0, 0, 0], 0, 0, 1, False).ability_charge)
check('match carga barra con cadena/gravedad',
      MatchEffects.compute([0, 0, 0, 1, 1, 1, 3, 3, 3], 1, 1, 2,
                           True).ability_charge > 0)
check('fx ability gated en Swift',
      'fx.abilityCharge = Parte090.supersEnabled' in logic)
st = CombatState(LEVELS[0]); st.player_hp = 3
fx = MatchEffects.compute([2, 2, 2, 2], 0, 0, 1, False, green_heal_runs=1)
check('verde 4+ corazon', fx.heal == 1)
st.apply(fx); check('cura aplicada', st.player_hp == 4)
hp0 = st.enemy_hp; st.player_hp = 5
st.apply(MatchEffects.compute([2, 2, 2, 2], 0, 0, 1, False,
                              green_heal_runs=1))
check('verde lleno pega 3/gema', hp0 - st.enemy_hp == 12)
fx3 = MatchEffects.compute([2, 2, 2], 0, 0, 1, False)
check('verde 3 pega 9 sin corazon',
      fx3.raw_damage == 9 and fx3.heal == 0 and fx3.heart_charge == 0)
fx5 = MatchEffects.compute([3, 3, 3, 4, 4, 4], 0, 0, 1, False)
check('dorada corazon violeta mult',
      fx5.heart_charge > 0 and fx5.gravity_charge > 0)
check('textos azul ES/EN con barra',
      'Azul: pega 3 y llena la barra de habilidades.' in loc
      and 'Blue: hits for 3 and fills the ability bar.' in loc)
check('textos gemas ES/EN',
      'Roja: pega 5.' in loc and 'Red: hits for 5.' in loc
      and 'match de 4+ da 1 corazón' in loc
      and 'a match of 4+ gives 1 heart' in loc
      and 'Dorada: pega 3 y carga el Corazón.' in loc
      and 'Violeta: pega 3 y carga el multiplicador' in loc)

# 4 Sol = Cemí 18%, máx 1, nunca coinciden ni primera línea
check('sol=cemi 18%', SPECIAL_CHANCE_EACH == 0.18
      and 'chanceEach = 0.18' in logic)
check('roll especial', special_roll(0.05) == 'cemi'
      and special_roll(0.25) == 'sun' and special_roll(0.9) is None)
check('no primera linea', 'fightLines >= 2' in scene
      and 'firstLine: false' in scene)
board = src('ProyectoGravedad/BoardLogic.swift')
check('max 1 y nunca coinciden',
      'maxCemiOnBoard = 1' in board and 'maxSunOnBoard = 1' in board
      and 'sunCount == 0' in board and 'cemiCount == 0' in board)

# 5 Líneas más rápidas + anti-vacío <=15 + aviso dorado 1 s
check('lineas boss', [l.line_interval for l in LEVELS]
      == [4.0, 3.6, 3.2, 3.2, 3.2])
check('anti-vacio', anti_void_timer(0.5, 4.0, 10) == 3.0
      and anti_void_timer(0.5, 4.0, 15) == 3.0
      and anti_void_timer(0.5, 4.0, 16) == 0.5
      and anti_void_timer(0.5, 4.0, 40) == 0.5)
check('aviso dorado 1s', line_is_warning(0.9) and not line_is_warning(1.1)
      and 'aviso dorado' in scene and 'LinePacing090' in scene)

# 6 HP enemigo: geometría al rotar, cristales 25/50/75
check('hp fill determinista',
      abs(EnemyHPBarGeometry090.fill_width(124, 0.37) - 44.4) < 0.01)
check('hp cuartos', EnemyHPBarGeometry090.quarter_mark_x(124, 1) == -30
      and EnemyHPBarGeometry090.quarter_mark_x(124, 2) == 0
      and EnemyHPBarGeometry090.quarter_mark_x(124, 3) == 30)
check('hp cristal cuarto', EnemyHPBarGeometry090.crystal_lit(2, 3)
      and not EnemyHPBarGeometry090.crystal_lit(3, 3))
check('hp geometria en HUD', 'applyFillGeometry' in hud
      and 'EnemyHPBarGeometry090' in hud)

# 7 Icono sol dorado, Caos solo dorado, fuera checks/sombra verde
icon = ROOT / 'ProyectoGravedad/Assets.xcassets/AppIcon.appiconset/icon-1024.png'
data = icon.read_bytes()
check('icono 1024 sin alfa',
      struct.unpack('>II', data[16:24]) == (1024, 1024) and data[25] == 2)
check('bundle igual', 'com.vankonig.proyectogravedad' in src('project.yml'))
check('caos dorado', ChaosGold090.CHAOS_BORDER == 'dorado'
      and not ChaosGold090.CHAOS_INNER_VIOLET
      and 'filoVioleta' not in menus)
check('sin checks esquina', not ChaosGold090.CORNER_CHECKS
      and ChaosGold090.CHECKS_ROW_ABOVE
      and 'check.position = CGPoint(x: 96' not in menus)
check('sin sombra verde', not ChaosGold090.LIBERATED_GREEN_SHADOW
      and 'bossGlowColor' not in menus)

# 8 Parte 3 viva sobre Parte 1
# Menú principal 6 botones centrados, con Journal
check('menu 6 botones', MainMenuLayout090.BUTTON_NAMES ==
      ('btnPlay', 'btnFree', 'btnBestiary', 'btnJournal',
       'btnDaily', 'btnSettings'))
check('menu centros 145..-145',
      [MainMenuLayout090.button_y(i) for i in range(6)]
      == [145.0, 87.0, 29.0, -29.0, -87.0, -145.0])
check('record en su hueco', MainMenuLayout090.RECORD_Y == -196.0)
check('previa con fila de amuletos (Parte 2)',
      'addAmuletRow(to: node)' in menus
      and 'start.position = CGPoint(x: 0, y: -152)' in menus
      and 'map.position = CGPoint(x: 0, y: -204)' in menus)
check('boton Journal vivo', 'btnJournal' in menus
      and 'btnJournal' in menulogic and 'showJournal()' in vivos)
check('journal gated por bandera',
      'guard Parte090.journalEnabled else { return }' in s090)
# Ajustes con Tutorial:repetir, 7 botones re-centrados
check('Tutorial repetir vivo', 'btnTutorialReplay' in vivos)
check('ajustes 7 centros Parte 3',
      [SettingsLayout090.button_y(i) for i in range(7)]
      == [128.0, 76.0, 24.0, -28.0, -80.0, -132.0, -184.0]
      and 'SettingsLayout090.buttonY(index: i)' in menus
      and 'SettingsLayout090.buttonHeight' in menus)
# Tutorial arranca y escucha eventos
check('tutorial vivo', 'startTutorialIfEligible' in vivos
      and 'tutorialEvent' in vivos and 'updateTutorial' in vivos
      and 'btnTutorialSkip' in vivos)
check('tutorial gated por bandera',
      'guard Parte090.tutorialEnabled else' in s090)
# Supers VIVOS (Parte 2): barra HUD + gasto por portrait
check('barra super viva', 'buildSuperBar()' in csc
      and 'refreshSuperBar()' in csc and 'superBar.resize' in csc)
check('gasto portrait vivo', 'portraitTouchBegan()' in scene
      and 'portraitTouchEnded()' in scene
      and 'caonaPortraitHit(point)' in scene
      and 'checkPortraitHold()' in scene
      and 'afterFinishAction090()' in scene)
check('supers gated por bandera',
      'guard Parte090.supersEnabled else' in s090
      and 'Parte090.supersEnabled' in logic)
# Amuletos VIVOS (Parte 2): se escogen en previa y se aplican;
# default ninguno (sin guardado, loadAmulet deja nil)
check('amuletos vivos', 'addAmuletRow(to: node)' in menus
      and 'handleAmuletButton(name)' in menus
      and 'applyAmuletAtFightStart()' in csc
      and 'loadAmulet()' in csc and 'loadAmulet()' in menus)
check('amuleto default ninguno',
      'selectedAmulet = raw.flatMap' in s090
      and 'removeObject(forKey: GameKeys.amulet)' in s090)
check('linea con factor amuleto', 'Amulet.lineIntervalFactor' in scene)
check('amuletos gated por bandera',
      'guard Parte090.amuletsEnabled else' in s090)
# Música por tramo viva + ambiente
check('musica tramo viva', 'startMusic' in vivos
      and 'setMusicIntense' in vivos and 'Music090' in vivos)
check('ambiente anterior', 'SoundEngine.shared.startAmbience()' in csc)
check('musica gated por bandera y sonido',
      'guard Parte090.musicEnabled, enabled else { return }' in sound)
# Sombras con truco
check('sombras con truco vivo', 'updateShadowTrick' in vivos)
check('truco gated por bandera',
      'guard Parte090.shadowTricksEnabled,' in s090)
# Liberar animal nuevo: cemí -> victoria -> Bestiario
check('pantalla cemi viva', 'showCemiScreen' in vivos
      and 'if isBoss && isNew {' in csc)
check('cemi gated con salida a victoria',
      'guard Parte090.cemiScreenEnabled else' in s090)
# Modelo de balance en modo Parte 3: con supers y trucos
check('balance con supers y trucos',
      'C.PARTE090_SUPERS and' in balance
      and 'C.PARTE090_SHADOW_TRICKS and' in balance
      and C.PARTE090_SUPERS and C.PARTE090_SHADOW_TRICKS)

# 9 Progreso conservado, versión
check('sin reseteo 090', 'Reset090' not in logic + scene
      and 'reset090' not in logic + scene)
check('version 0.9.2 (23)', '"0.9.2"' in src('project.yml')
      and '"23"' in src('project.yml'))

if fallos:
    print('FALLOS 090 PARTE1:', fallos); sys.exit(1)
print('test_090_parte1 (actualizado Parte 3) OK')
