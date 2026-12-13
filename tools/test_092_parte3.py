"""Borikén 0.9.2 build 23 Parte 3: Diario + tutorial + música +
trucos de Sombras + pantalla del cemí ENCENDIDOS.

Menú principal de 6 botones con Diario (sin iconos, re-centrado),
Ajustes de 7 con «Tutorial: repetir» (re-centrado), tutorial en
los primeros 3 nodos Normal, música por tramo que aprieta con el
boss <1/4, trucos en nodos pares con aviso y cemí 2.8 s saltable
al liberar un animal nuevo. Balance en
tools/balance_092_parte3_resultados.txt (HP sin ajuste).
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
menulogic = src('ProyectoGravedad/MenuLogic.swift')
vivos = scene + menus + csc + effects

fallos = []
def check(nombre, cond):
    if not cond: fallos.append(nombre)

# 0 Banderas: las tres partes encendidas, Swift y espejo
for flag in ('supersEnabled', 'amuletsEnabled', 'journalEnabled',
             'tutorialEnabled', 'musicEnabled', 'shadowTricksEnabled',
             'cemiScreenEnabled'):
    check(f'Parte090.{flag} true',
          f'static var {flag}: Bool {{ true }}' in logic)
check('sin banderas false', 'Bool { false }' not in logic)
check('espejo flags todo on', all([
    C.PARTE090_SUPERS, C.PARTE090_AMULETS, C.PARTE090_JOURNAL,
    C.PARTE090_TUTORIAL, C.PARTE090_MUSIC, C.PARTE090_SHADOW_TRICKS,
    C.PARTE090_CEMI_SCREEN]))
check('version 0.9.3 (24)', '"0.9.3"' in src('project.yml')
      and '"24"' in src('project.yml') and '?? "0.9.3"' in menus)
check('abilityCharge una vez por struct',
      len(re.findall(r'var abilityCharge =', logic)) == 2)

# 1 Diario/Journal: menú 6 sin iconos, piedra+oro centrado, Back
check('menu 5 botones con Diario, sin Bestiary',
      MainMenuLayout090.BUTTON_NAMES ==
      ('btnPlay', 'btnFree', 'btnJournal', 'btnDaily', 'btnSettings')
      and '("btnJournal", .journal, false)' in menus
      and 'case "btnJournal":' in menus and 'showJournal()' in menus)
check('menu centros 116..-116 re-centrado',
      [MainMenuLayout090.button_y(i) for i in range(5)]
      == [116.0, 58.0, 0.0, -58.0, -116.0]
      and MainMenuLayout090.RECORD_Y == -168.0
      and 'recordY = -168.0' in menulogic)
check('diario ES/EN', '.journal: ("DIARIO", "JOURNAL")' in loc
      and '.journalTitle: ("DIARIO", "JOURNAL")' in loc)
check('journal paginas 4+5', JOURNAL_CHARACTERS
      == ('caona', 'kuku', 'quebrantador', 'sombras')
      and JOURNAL_STORY_PAGES == 5
      and 'characterPages = ["caona", "kuku", "quebrantador", "sombras"]'
      in logic)
check('journal retratos existentes',
      'imagen = "caona-normal"' in s090 and 'imagen = "kuku"' in s090
      and 'imagen = "quebrantador-sombra"' in s090
      and 'imagen = "sombra-spawn"' in s090
      and 'framedPortrait(' in s090)
check('kuku co-qui nunca croa', 'co-quí' in loc
      and 'croa' not in loc.lower() and 'croak' not in loc.lower())
check('info solo establecido ES/EN',
      'Cose el corazón roto de Borikén' in loc
      and "She mends Borikén's broken heart" in loc
      and 'Acompaña y guía a Caona' in loc
      and 'Partió el corazón de la isla para beberse su luz' in loc
      and 'No se les mata: se les libera' in loc
      and 'They are not killed: they are freed' in loc)
check('sombras truco en diario',
      'En nodos pares preparan un truco' in loc
      and 'On even nodes they prepare a trick' in loc)
check('historia desbloquea por animal',
      journal_story_unlocked(0, 1) and not journal_story_unlocked(1, 1)
      and journal_story_unlocked(4, 5)
      and 'spec.mysteryLine(in: language)' in s090
      and 'BestiaryEntry.nextHint(after: nivel, in: language)' in s090)
check('historia bloqueada oscura sin candado',
      'alpha: abierto ? 1 : 0.30' in s090
      and 'makeLockIcon(size: 30)' in s090  # candado solo en Animales
      and 'Libera al animal para leerlo.' in loc
      and 'Free the animal to read it.' in loc)
check('journal flechas y Back/Atras centrado',
      'btnJournalPrev' in s090 and 'btnJournalNext' in s090
      and 'name: "btnMenu", text: tx(.back)' in s090
      and 'case "btnJournalPrev":' in menus
      and 'case "btnJournalNext":' in menus
      and JournalLayout090.ARROW_CENTER_X == 94.0)
check('espacio historia 1.0.0 sin construir',
      'Espacio preparado para la historia de 1.0.0' in logic)

# 2 Tutorial: 3 nodos Normal, todos los mecanismos, persistente
check('tutorial nodos 1-3', sorted(TUTORIAL_STEPS) == [1, 2, 3]
      and 'static let nodes = [1, 2, 3]' in logic)
todos = set()
for v in TUTORIAL_STEPS.values(): todos |= set(v)
check('tutorial todos mecanismos', todos == {
    'swap', 'rotate', 'matchDamage', 'lineWarning', 'pause', 'gemRed',
    'gemBlue', 'gemGreen', 'gemGold', 'gemViolet', 'heartAuto',
    'multiplier', 'cemiSun', 'amulet', 'lives', 'superHalf',
    'superFull', 'kuku'})
check('solo jugador nuevo Normal',
      tutorial_eligible(1, 'normal', False, 0, [1], False)
      and tutorial_eligible(3, 'normal', False, 0, [1, 2], False)
      and not tutorial_eligible(1, 'hard', False, 0, [1], False)
      and not tutorial_eligible(1, 'chaos', False, 0, [], False)
      and not tutorial_eligible(1, 'normal', True, 0, [], False)
      and not tutorial_eligible(1, 'normal', False, 1, [1], False)
      and not tutorial_eligible(4, 'normal', False, 0, [1], False))
check('arranca en combate', 'startTutorialIfEligible(node: currentNode())'
      in csc and 'if tutorialCurrent == nil { showTurnHintIfFirstFight() }'
      in csc)
for ev in ('swap', 'rotate', 'lineWarning', 'cemiSun', 'pause'):
    check(f'evento {ev}', f'tutorialEvent("{ev}")' in scene)
for ev in ('matchDamage', 'gemRed', 'gemBlue', 'gemGreen', 'gemGold',
           'gemViolet', 'multiplier', 'heartAuto', 'lives'):
    check(f'evento {ev}', f'tutorialEvent("{ev}")' in effects)
check('evento lives al recibir golpe',
      'tutorialEvent("lives")' in csc)
check('eventos super al gastar, no al llenar',
      'tutorialEvent("superHalf")' in s090
      and 'tutorialEvent("superFull")' in s090
      and 'tutorialEvent(c.canFourSkies' not in s090
      and 'tutorialCurrent == "superHalf"' in s090)
check('evento amuleto en previa', 'tutorialEvent("amulet")' in s090)
check('ayudita piedra saltable',
      'chip.name = "btnTutorialSkip"' in s090
      and 'drawnSlab(width: CGFloat(TutorialLayout090.chipWidth)' in s090
      and 'case "btnTutorialSkip":' in scene
      and 'completeTutorialStep()' in scene
      and 'Omitir ›' in loc and 'Skip ›' in loc)
check('persistente por paso',
      'GameKeys.tutorialSeen' in s090
      and 'seen.insert(step)' in s090
      and 'replay || !seen.contains($0)' in s090)
check('auto-avance corto', TutorialLayout090.AUTO_ADVANCE_SECONDS == 9.0
      and 'autoAdvanceSeconds = 9.0' in menulogic
      and 'updateTutorial()' in scene)
check('tutorial ES/EN', 'Desliza una gema de lado' in loc
      and 'Swipe a gem sideways' in loc
      and 'Barra llena: mantén el retrato, Cuatro Cielos.' in loc
      and 'Bar full: hold the portrait, Four Skies.' in loc
      and 'Tienes 5 corazones' in loc and 'You have 5 hearts' in loc)
# Ajustes 7 con repetir, re-centrado
check('ajustes 7 botones',
      SettingsLayout090.BUTTON_SLOTS ==
      ["btnSound", "btnHaptics", "btnSens", "btnLanguage",
       "btnDeveloper", "btnTutorialReplay", "btnMenu"]
      and '("btnTutorialReplay", tx(.tutorialReplay), fuente)' in menus
      and 'SettingsLayout090.buttonY(index: i)' in menus
      and 'SettingsLayout090.buttonHeight' in menus)
check('ajustes centros re-centrados',
      [SettingsLayout090.button_y(i) for i in range(7)]
      == [128.0, 76.0, 24.0, -28.0, -80.0, -132.0, -184.0]
      and SettingsLayout090.TITLE_Y == 196.0
      and 'firstButtonY = 128.0' in menulogic)
check('repetir en ajustes ES/EN y handler',
      'Tutorial: repetir' in loc and 'Tutorial: replay' in loc
      and 'case "btnTutorialReplay":' in menus
      and 'defaults.set(true, forKey: GameKeys.tutorialReplay)' in menus
      and 'removeObject(forKey: GameKeys.tutorialSeen)' in menus
      and tutorial_eligible(2, 'normal', False, 5, [1, 2, 3], True))
check('repeticion se apaga al completar nodo 3',
      'removeObject(\n                    forKey: GameKeys.tutorialReplay)'
      in s090)

# 3 Música por tramo, aprieta <1/4, respeta sonido
check('musica 5 tramos', MUSIC_TRACKS == ('musica-vereda', 'musica-ceiba',
      'musica-cueva', 'musica-mucaro', 'musica-sapo')
      and 'tracks = ["musica-vereda", "musica-ceiba", "musica-cueva",' in logic)
for t in MUSIC_TRACKS:
    check(f'wav {t}', (ROOT / f'ProyectoGravedad/Sounds/{t}.wav').exists())
check('musica arranca por tramo en combate',
      'startMusic(Music090.track(' in csc
      and 'segment: AdventureLoop.segmentOf(node: currentNode())' in csc)
check('intensa boss <1/4', music_is_intense(24, 100, True)
      and not music_is_intense(25, 100, True)
      and not music_is_intense(10, 100, False)
      and not music_is_intense(0, 100, True)
      and 'setMusicIntense(Music090.isIntense(' in csc
      and 'isBoss: spec.number <= 100' in csc)
check('respeta sonido apagado',
      'guard Parte090.musicEnabled, enabled else { return }' in sound
      and 'SoundEngine.shared.stopMusic()' in menus)

# 4 Sombras con truco en nodos pares, con aviso
check('truco solo pares no boss',
      shadow_trick_for_node(2) == 'dropRock'
      and shadow_trick_for_node(4) == 'darkenRow'
      and shadow_trick_for_node(6) == 'stealAbility'
      and shadow_trick_for_node(3) is None
      and shadow_trick_for_node(11) is None
      and shadow_trick_for_node(22) is None
      and shadow_trick_for_node(0) is None
      and shadow_trick_for_node(56) is None)
check('truco tres tipos', {shadow_trick_for_node(n) for n in (2, 4, 6)}
      == {'stealAbility', 'darkenRow', 'dropRock'})
check('truco intervalos 18/15/12',
      (shadow_trick_interval('normal'), shadow_trick_interval('hard'),
       shadow_trick_interval('chaos')) == (18.0, 15.0, 12.0)
      and 'case .normal: return 18.0' in logic)
check('truco cableado con aviso',
      'updateShadowTrick(dt)' in csc
      and 'avisoDelJefe(tx(.shadowTrickWarning), size: 15)' in s090
      and 'warningSeconds = 2.5' in logic
      and 'La sombra prepara un truco…' in loc
      and 'The shadow is preparing a trick…' in loc)
check('truco efectos ES/EN',
      'c.abilityCharge = max(0, c.abilityCharge' in s090
      and 'darkenOneRow()' in s090
      and 'throwRocks(1)' in s090
      and '¡Roba carga de la barra!' in loc
      and '¡La sombra oscurece una fila!' in loc
      and '¡La sombra deja una roca!' in loc
      and 'It steals bar charge!' in loc)
check('truco no en freeze', 'freezeTimer <= 0 else { return }' in s090
      and 'if freezeTimer > 0 { return }' in csc)
res = src('tools/balance_092_parte3_resultados.txt')
check('balance pares normal no se rompe',
      'pares normal medio: 340/400 (85%) -> 343/400 (86%)' in res
      and 'pares normal bueno: 374/400 (94%) -> 374/400 (94%)' in res
      and 'HP e intervalos SIN ajuste' in res)

# 5 Pantalla del cemí: 2.8 s saltable, línea por animal, victoria
check('cemi imagen', (ROOT / 'ProyectoGravedad/Assets.xcassets/'
      'cemi-pantalla.imageset/cemi-pantalla.jpg').exists()
      and 'static let image = "cemi-pantalla"' in logic)
check('cemi lineas 0-5 completo',
      [cemi_lit_lines(n) for n in range(7)] == [0, 1, 2, 3, 4, 5, 5]
      and 'litLines(animalsFreed: progress.liberated.count)' in s090
      and 'if lit == 5' in s090)
check('cemi 2.8s saltable', CEMI_SCREEN_SECONDS == 2.8
      and 'static let seconds = 2.8' in logic
      and 'case .cemi:' in scene and 'finishCemiScreen()' in scene)
check('cemi solo animal nuevo, luego victoria',
      'if isBoss && isNew {' in csc
      and 'self.showCemiScreen(spec: spec, newFragment: isNew)' in csc
      and 'showCombatVictory(spec, newFragment: cemiNewFragment)' in s090)
check('cemi textos ES/EN',
      'Un fragmento vuelve a la luz.' in loc
      and 'A fragment returns to the light.' in loc
      and 'El corazón late entero. Borikén respira.' in loc)

# 6 Progreso/idioma conservados
check('sin reseteo', 'Reset090' not in logic + scene
      and 'reset092' not in logic + scene)
check('claves progreso intactas', 'borikenTutorial090' in logic
      and 'GameKeys.tutorialSeen' in s090)

if fallos:
    print('FALLOS 092 PARTE3:', fallos); sys.exit(1)
print('test_092_parte3 OK')
