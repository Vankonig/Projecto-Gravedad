#!/usr/bin/env python3
"""Borikén 0.9.4 build 25: Diario con título dentro del recuadro y
centrado, sin contador #/#, categorías en botones de piedra
monumental. Auditoría geométrica de las 21 páginas ES/EN."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import combat_logic_mirror as C
from menu_logic_mirror import JournalLayout090 as J, LevelIntroLayout088 as L, AmuletLayout090 as A

ROOT = pathlib.Path(__file__).parent.parent
def src(p): return (ROOT / p).read_text()
s090 = src('ProyectoGravedad/GameScene090.swift')
menus = src('ProyectoGravedad/GameSceneMenus.swift')
menulogic = src('ProyectoGravedad/MenuLogic.swift')
loc = src('ProyectoGravedad/Localization.swift')
journal = s090[s090.index('func showJournal()'):s090.index('// MARK: - Tutorial')]

fallos = []
def check(nombre, cond):
    if not cond: fallos.append(nombre)

check('version 0.9.4/25', '"0.9.4"' in src('project.yml')
      and '"25"' in src('project.yml') and '?? "0.9.4"' in menus)

# Título dentro del recuadro y centrado (foto William 2026-12-13)
check('titulo dentro', J.TITLE_Y + 14 <= 205 and J.TITLE_Y == 186.0)
check('titulo centrado x=0', 'title.position = CGPoint(x: 0' in journal
      and 'tx(.journalTitle)' in journal)
check('titulo ES/EN', '.journalTitle: ("DIARIO", "JOURNAL")' in loc)
check('swift titulo 186', 'static let titleY = 186.0' in menulogic)

# Sin contador #/# en todo el Journal
check('sin contador pagina', 'enSeccion' not in journal
      and 'totalSeccion' not in journal and 'pageY' not in journal
      and 'pageY' not in menulogic[menulogic.index('enum JournalLayout090'):menulogic.index('enum AmuletLayout090')]
      and not hasattr(J, 'PAGE_Y'))
check('sin formato #/#', '/ \\(total' not in journal)

# Categorías: botones de piedra monumental, no losa dibujada
check('tabs piedra textura forzada', 'forceTexture: true, smallText: true' in journal
      and 'forceDrawnSlab' not in journal)
check('tabs 4 categorias ES/EN', all(x in journal for x in
      ('.journalHeroes', '.journalAnimals', '.journalGems', '.journalStory'))
      and all(x in loc for x in ('"Héroes"', '"Heroes"', '"Animales"',
      '"Animals"', '"Gemas"', '"Gems"', '"Historia"', '"Story"')))
check('seleccionada evidente, demas legibles',
      'active: i == seccion' in journal
      and 'tab.alpha = i == seccion ? 1 : 0.62' in journal)
check('hit box completo tabs', 'btnJournalSection' in journal
      and 'registerHit(node, width: width, height: height)'
      in src('ProyectoGravedad/GameScene.swift'))

# Geometría 21 páginas: nada solapado, todo dentro del marco
check('21 paginas 4 secciones', C.JOURNAL_PAGE_COUNT == 21
      and C.JOURNAL_SECTION_STARTS == (0, 4, 9, 16))
check('tabs dentro marco', abs(J.tab_x(0)) + J.TAB_WIDTH / 2 <= 124
      and abs(J.tab_x(3)) + J.TAB_WIDTH / 2 <= 124)
check('titulo no pisa tabs', J.TITLE_Y - 14 > J.TAB_Y + J.TAB_HEIGHT / 2)
check('tabs no pisan portrait/gema',
      J.TAB_Y - J.TAB_HEIGHT / 2 > J.PORTRAIT_Y + J.GEM_ART_SIZE / 2)
check('portrait no pisa nombre', J.PORTRAIT_Y - J.PORTRAIT_D / 2 > J.NAME_Y + 12)
check('animales dentro marco',
      J.ANIMAL_PORTRAIT_CENTER_X + 54 <= 124)
check('nav dentro marco', J.NAV_ROW_Y - 32 >= -231
      and J.ARROW_CENTER_X + 28 <= 124)
check('textos centrados x=0', 'l.position = CGPoint(x: 0' in journal
      and 'wrapWidth: MenuStyle.contentWidth' in journal)

# Previa enemigo/animales (foto William 15:34): nombre dentro y
# centrado, sin texto inferior de amuletos, amuletos sin solape
menus_src = src('ProyectoGravedad/GameSceneMenus.swift')
check('previa nombre dentro', L.NAME_Y + 13 <= 205 and L.NAME_Y == 184.0
      and L.NAME_CENTER_X == 0.0)
check('previa nombre no pisa portrait', L.NAME_Y - 13 > L.PORTRAIT_Y + 69)
check('sin texto amuletos bloqueados', 'amuletLocked' not in s090
      and 'amuletLocked' not in loc
      and 'Libera animales para desbloquear' not in loc
      and 'Free animals to unlock' not in loc)
check('amuletos sin solape botones', A.CHIP_Y - A.CHIP_HEIGHT / 2 > -152 + 27)
check('amuletos dentro marco', abs(A.chip_x(0)) + A.CHIP_WIDTH / 2 <= 124
      and abs(A.chip_x(2)) + A.CHIP_WIDTH / 2 <= 124)
check('previa todo x=0', 'name.position' in menus_src
      and 'LevelIntroLayout088.nameCenterX' in menus_src)

# HUD combate: Caona sin borde dorado, Kukú circular en piedra,
# barra y pausa sin chocar (4 gravedades = vertical + lateral)
scene_src = src('ProyectoGravedad/GameScene.swift')
combat_src = src('ProyectoGravedad/GameSceneCombat.swift')
check('caona sin borde dorado', 'sin borde dorado (William)' in scene_src
      and 'tableta.strokeColor = gold' not in scene_src)
check('kuku portrait circular piedra', 'setKukuPortraitSize' in s090
      and 'kukuCrop.maskNode' in s090 and 'kukuMarcoNode' in s090
      and 'setKukuPortraitSize(32)' in combat_src
      and 'setKukuPortraitSize(36)' in combat_src)
check('pausa centrada fila corazones', 'y: fila1),\n                animated: animated)' in combat_src
      and 'propiaY + propiaH / 4' not in combat_src)
check('barra supers sin chocar pausa', 'y: propiaY - 4' in combat_src)
check('corazones centrados zona', 'layoutHeartsRow(centerX: zonaX0 + zonaW / 2' in combat_src
      and 'layoutHeartsRow(centerX: propiaX' in combat_src)

# Rayos/luces de match más visibles
fx = src('ProyectoGravedad/GameSceneEffects.swift')
check('orbes grandes con halo y nucleo', 'tamano = golpe ? 38 : 34' in fx
      and '"halo"' in fx and '"nucleo"' in fx
      and 'colorBlendFactor = 1.0' in fx)
check('rayo lane grueso con halo', 'CGFloat(34), color, CGFloat(0.35)' in fx
      and 'CGFloat(22), color, CGFloat(0.95)' in fx
      and 'CGFloat(9), UIColor.white' in fx)
check('impacto claro', 'destello de impacto' in fx
      and 'count: aplicado.packet.source == .gems ? 14 : 24' in fx)
check('pool con tope performance', 'orbesVivas < 40' in fx)

# Corazón 6 -> 10 cargas
logic_src = src('ProyectoGravedad/CombatLogic.swift')
check('corazon coste 10', 'static let heartCost = 10' in logic_src
      and C.HEART_COST == 10)
check('textos 10 cargas ES/EN', 'Con 10 cargas se dispara solo' in loc
      and 'At 10 charges it fires' in loc
      and '10 cargas doradas' in loc and '10 gold charges' in loc)
check('hud puntos desde coste', 'cost: CombatBalance.heartCost' in combat_src
      and '10 cuentas' in src('ProyectoGravedad/GameSceneHUD.swift'))

check('sin linea amarilla gravedad', 'gravityEdge' not in scene_src
      and 'gravityEdge' not in menus_src
      and 'updateGravityEdge' not in scene_src)
check('barra linea intacta', 'linePill' in scene_src)

check('categoria seleccionada brillo dorado', 'brillo dorado claro' in s090
      and 'tab.alpha = i == seccion ? 1 : 0.62' in s090)
check('shards 10 centrados sin salirse',
      'circleOfRadius: 4.2' in src('ProyectoGravedad/GameSceneHUD.swift'))

# Enemigos mas rapidos + aviso sin anillo rojo
check('ataques boss normal -1s', [C.spec(i).attack_interval for i in range(1,6)] == [9.0,8.0,8.0,7.0,7.0])
check('ataques hard/caos', [C.hard_spec(i).attack_interval for i in range(1,6)] == [7.5,6.5,6.5,5.5,5.5]
      and [C.chaos_spec(i).attack_interval for i in range(1,6)] == [6.5,5.5,5.5,4.5,4.5])
check('habilidades mas rapido', C.spec(4).trick.interval == 20.0 and C.hard_spec(4).trick.interval == 15.0
      and C.chaos_spec(4).trick.interval == 8.0 and C.spec(5).trick.interval == 16.0
      and C.hard_spec(5).trick.interval == 11.0 and C.chaos_spec(5).trick.interval == 8.0
      and C.spec(3).boss_turn_interval == 16.0 and C.hard_spec(3).boss_turn_interval == 12.0
      and C.chaos_spec(3).boss_turn_interval == 10.0)
check('trucos sombras mas rapido', C.shadow_trick_interval('normal') == 15.0
      and C.shadow_trick_interval('hard') == 12.0 and C.shadow_trick_interval('chaos') == 10.0)
check('sombras atacan mas rapido', C.ShadowFight.for_node_difficulty(2,'normal',2).attack_interval == 9.0
      and C.ShadowFight.for_node_difficulty(2,'hard',2).attack_interval == 7.5
      and C.ShadowFight.for_node_difficulty(2,'chaos',2).attack_interval == 6.0)
check('aviso sin anillo rojo', 'sin anillo rojo tapando' in combat_src
      and '¡AHÍ VIENE!' in loc and 'HERE IT COMES!' in loc)
check('hp sin compensar', [C.spec(i).enemy_hp for i in range(1,6)] == [225,300,390,375,300])

# Auditoria final centrado: labels centrados, sin alineaciones laterales
vivos = scene_src + menus_src + s090 + combat_src
check('auditoria centrado todo', 'horizontalAlignmentMode = .center' in scene_src
      and 'horizontalAlignmentMode = .left' not in vivos
      and 'horizontalAlignmentMode = .right' not in vivos)

if fallos:
    print('FALLA test_094:', fallos); sys.exit(1)
print('OK test_094')
