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
      and 'tab.alpha = i == seccion ? 1 : 0.88' in journal)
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

if fallos:
    print('FALLA test_094:', fallos); sys.exit(1)
print('OK test_094')
