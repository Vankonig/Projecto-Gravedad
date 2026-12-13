"""Borikén Parte 2 (0.9.1 b22) actualizada a Parte 3 (0.9.2 b23).

Supers + amuletos siguen ENCENDIDOS y Parte 3 (Diario/Journal,
tutorial, música por tramo, sombras con truco, pantalla del cemí)
también: menú de 6 botones con Diario, Ajustes de 7 con «Tutorial:
repetir». Detalle Parte 3 en test_092_parte3.py. Balance con
supers en tools/balance_091_parte2_resultados.txt (HP sin ajuste).
"""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from combat_logic_mirror import *
import combat_logic_mirror as C
from menu_logic_mirror import *

ROOT = pathlib.Path(__file__).parent.parent
def src(p): return (ROOT / p).read_text()
scene = src('ProyectoGravedad/GameScene.swift')
s090 = src('ProyectoGravedad/GameScene090.swift')
menus = src('ProyectoGravedad/GameSceneMenus.swift')
csc = src('ProyectoGravedad/GameSceneCombat.swift')
effects = src('ProyectoGravedad/GameSceneEffects.swift')
loc = src('ProyectoGravedad/Localization.swift')
sound = src('ProyectoGravedad/SoundEngine.swift')
logic = src('ProyectoGravedad/CombatLogic.swift')
vivos = scene + menus + csc + effects  # fuera del archivo 090

fallos = []
def check(nombre, cond):
    if not cond: fallos.append(nombre)

# 0 Banderas: las tres partes encendidas
for flag in ('supersEnabled', 'amuletsEnabled', 'journalEnabled',
             'tutorialEnabled', 'musicEnabled', 'shadowTricksEnabled',
             'cemiScreenEnabled'):
    check(f'Parte090.{flag} true',
          f'static var {flag}: Bool {{ true }}' in logic)
check('espejo flags', all([
    C.PARTE090_SUPERS, C.PARTE090_AMULETS, C.PARTE090_JOURNAL,
    C.PARTE090_TUTORIAL, C.PARTE090_MUSIC, C.PARTE090_SHADOW_TRICKS,
    C.PARTE090_CEMI_SCREEN]))
check('abilityCharge una vez por struct',
      len(re.findall(r'var abilityCharge =', logic)) == 2
      and 'var abilityGainPercent = 100' in logic)
check('version 0.9.2 (23)', '"0.9.2"' in src('project.yml')
      and '"23"' in src('project.yml')
      and '?? "0.9.2"' in menus)

# 1 Supers: barra 90, mitad 45, gastos exactos
check('barra 90 mitad 45', SUPER_MAX_CHARGE == 90
      and SUPER_HALF_CHARGE == 45
      and 'static let maxCharge = 90' in logic
      and 'static let halfCharge = 45' in logic)
check('toque mitad freeze', super_spend_kind(45, False) == 'freeze'
      and super_spend_kind(89, False) == 'freeze')
check('toque corto llena no gasta', super_spend_kind(90, False) is None)
check('mantener llena cuatro cielos',
      super_spend_kind(90, True) == 'fourSkies')
check('sin carga no gasta', super_spend_kind(44, False) is None
      and super_spend_kind(44, True) is None
      and super_spend_kind(89, True) is None)
check('freeze 7 normal 5 hard/caos',
      (super_freeze_seconds('normal'), super_freeze_seconds('hard'),
       super_freeze_seconds('chaos')) == (7.0, 5.0, 5.0)
      and 'difficulty == .normal ? 7.0 : 5.0' in logic)
check('cuatro cielos 4 giros', SUPER_FOUR_SKIES_TURNS == 4
      and 'fourSkiesTurnsLeft = SuperBalance.fourSkiesTurns' in s090)
check('gasto resta mitad/llena en Swift',
      'abilityCharge -= SuperBalance.halfCharge' in logic
      and 'abilityCharge -= SuperBalance.maxCharge' in logic
      and 'func spendFreeze()' in logic
      and 'func spendFourSkies()' in logic)
check('nombres ES/EN', 'El Tiempo Quieto' in loc
      and 'Cuatro Cielos' in loc and 'The Still Time' in loc
      and 'Four Skies' in loc
      and 'Mantén apretado el retrato: Cuatro Cielos' in loc
      and 'Hold the portrait: Four Skies' in loc)
# Timers enemigos detenidos + líneas detenidas durante el Quieto
check('freeze detiene timers enemigos',
      'if freezeTimer > 0 { return }' in csc
      and 'freezeTimer = SuperBalance.freezeSeconds' in s090)
check('freeze detiene lineas', 'if freezeTimer <= 0 {\n                lineTimer += dt' in scene
      and 'freezeTimer <= 0\n                && lineTimer >= lineInterval' in scene)
# Sensor espera durante Cuatro Cielos y se sincroniza al acabar
check('cuatro cielos sensor espera', 'if fourSkiesActive {' in scene
      and 'syncGravityWithSensor(atStart: false)' in s090
      and 'afterFinishAction090()' in scene)
# Portrait: hit >=64, pulsa (glow) con gasto listo, cableado tacto
check('portrait hit >=64', SuperBarLayout090.PORTRAIT_HIT_MIN >= 64
      and 'SuperBarLayout090.portraitHitMin' in s090)
check('portrait pulsa con gasto listo',
      'superGlow' in s090 and '"superPulsa"' in s090
      and 'let ready = c.superReady' in s090)
check('tacto portrait cableado',
      'if caonaPortraitHit(point)' in scene
      and 'portraitTouchBegan()' in scene
      and 'if portraitTouchActive { portraitTouchEnded() }' in scene
      and 'checkPortraitHold()' in scene)
# HUD barra vertical y lateral, marca de mitad
check('barra HUD construida y refrescada',
      'buildSuperBar()' in csc and 'refreshSuperBar()' in csc
      and 'setHalfMark(true)' in s090)
check('barra vertical', 'superBar.resize(width: 64' in csc
      and 'y: fila1 - 34' in csc)
check('barra lateral', 'superBar.resize(width: max(56, propiaW - 24)' in csc
      and 'y: cardH / 2 - 198' in csc)
# Daño normal/Corazón automático intacto (no lo gasta el portrait)
check('corazon automatico intacto', 'takeAutoHeart()' in effects
      and 'dispararCorazones' in effects)

# 2 Azul pega 3 y llena la barra; textos ES/EN
azul = MatchEffects.compute([1, 1, 1], 0, 0, 1, False)
roja = MatchEffects.compute([0, 0, 0], 0, 0, 1, False)
check('azul pega 9 carga 12', azul.raw_damage == 9
      and azul.ability_charge == 12 and roja.ability_charge == 6)
check('azul texto ES/EN',
      'Azul: pega 3 y llena la barra de habilidades.' in loc
      and 'Blue: hits for 3 and fills the ability bar.' in loc)
st = CombatState(LEVELS[0]); st.ability_charge = 85
st.apply(azul)
check('barra tope 90', st.ability_charge == 90)

# 3 Amuletos: desbloqueo 1/2/3, efectos, previa, default ninguno
check('desbloqueo 1/2/3', [AMULET_ANIMALS_NEEDED[a] for a in
      ('shield', 'ability', 'slowLines')] == [1, 2, 3]
      and 'case .shield: return 1' in logic
      and 'case .ability: return 2' in logic
      and 'case .slowLines: return 3' in logic)
check('amuleto +1 escudo', AMULET_START_SHIELD == 1
      and 'c.shield + Amulet.startShield' in s090
      and 'min(CombatBalance.shieldMax' in s090)
check('amuleto barra +25%', AMULET_ABILITY_GAIN_PERCENT == 125
      and MatchEffects.compute([1, 1, 1], 0, 0, 1, False,
                               ability_gain_percent=125).ability_charge == 15)
check('amuleto lineas x1.12', AMULET_LINE_FACTOR == 1.12
      and 'Amulet.lineIntervalFactor' in scene
      and 'static let lineIntervalFactor = 1.12' in logic)
check('amuletos en previa centrados piedra+oro',
      'addAmuletRow(to: node)' in menus
      and 'forceDrawnSlab: true' in s090
      and AmuletLayout090.chip_x(0) == -86
      and AmuletLayout090.chip_x(1) == 0
      and AmuletLayout090.chip_x(2) == 86)
check('bloqueado oscuro sin candado', AmuletLayout090.LOCKED_ALPHA < 1
      and not AmuletLayout090.HAS_LOCK
      and 'chip.alpha = abierto ? 1' in s090)
check('etiquetas amuleto ES/EN',
      '+1 escudo' in loc and '+1 shield' in loc
      and 'Barra +25%' in loc and 'Bar +25%' in loc
      and 'Líneas ×1.12' in loc and 'Lines ×1.12' in loc
      and 'Sin amuleto' in loc and 'No amulet' in loc)
check('default ninguno y persistencia al escoger',
      'selectedAmulet = raw.flatMap' in s090
      and 'UserDefaults.standard.set(a.rawValue, forKey: GameKeys.amulet)' in s090
      and 'removeObject(forKey: GameKeys.amulet)' in s090
      and 'loadAmulet()' in csc and 'loadAmulet()' in menus
      and 'applyAmuletAtFightStart()' in csc
      and 'handleAmuletButton(name)' in menus)
check('amuleto bloqueado no se escoge',
      'amulet.unlocked(animalsFreed: progress.liberated.count)' in s090
      and 'tx(.amuletLocked)' in s090)

# 4 Parte 3 viva junto a Parte 2
check('menu 6 botones con Diario',
      MainMenuLayout090.BUTTON_NAMES ==
      ('btnPlay', 'btnFree', 'btnBestiary', 'btnJournal',
       'btnDaily', 'btnSettings')
      and 'btnJournal' in menus and 'showJournal()' in vivos)
check('ajustes 7 con tutorial repetir',
      'btnTutorialReplay' in vivos
      and 'SettingsLayout090.buttonY(index: i)' in menus)
check('tutorial arranca y escucha',
      'startTutorialIfEligible' in vivos
      and 'tutorialEvent' in vivos
      and 'updateTutorial' in vivos
      and 'btnTutorialSkip' in vivos)
check('musica tramo viva, ambiente si',
      'startMusic' in vivos and 'setMusicIntense' in vivos
      and 'Music090' in vivos
      and 'SoundEngine.shared.startAmbience()' in csc
      and 'guard Parte090.musicEnabled, enabled else { return }' in sound)
check('sombras con truco', 'updateShadowTrick' in vivos
      and 'guard Parte090.shadowTricksEnabled,' in s090)
check('pantalla cemi al liberar animal nuevo',
      'showCemiScreen' in vivos
      and 'if isBoss && isNew {' in csc
      and 'guard Parte090.cemiScreenEnabled else' in s090)
check('journal/tutorial gated por bandera',
      'guard Parte090.journalEnabled else { return }' in s090
      and 'guard Parte090.tutorialEnabled else' in s090)

# 5 Balance/HP sin ajuste tras el modelo con supers
check('hp normal sin ajuste', [l.enemy_hp for l in LEVELS]
      == [75, 100, 130, 125, 100])
check('hp hard sin ajuste', [HARD_HP[i] for i in range(1, 6)]
      == [220, 185, 230, 175, 160])
check('hp caos sin ajuste', [CHAOS_HP[i] for i in range(1, 6)]
      == [170, 160, 190, 170, 145])
res = src('tools/balance_091_parte2_resultados.txt')
check('resultados balance parte2 guardados',
      'boss normal medio: 216/400 (54%)' in res
      and 'boss hard bueno: 198/400 (50%)' in res
      and 'boss chaos bueno: 153/400 (38%)' in res
      and 'HP SIN ajuste' in res)

if fallos:
    print('FALLOS 091 PARTE2:', fallos); sys.exit(1)
print('test_091_parte2 (actualizado Parte 3) OK')
