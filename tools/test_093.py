#!/usr/bin/env python3
"""Borikén 0.9.3 build 24: HP x3 literal, sin escudos, sin Bestiario
(Diario Héroes/Animales/Gemas/Historia), Kukú A+1, textos centrados
ES/EN, check Caos verde, sin círculo en previa ni nota de Caos."""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import combat_logic_mirror as C
from menu_logic_mirror import MainMenuLayout090, JournalLayout090

ROOT = pathlib.Path(__file__).parent.parent
def src(p): return (ROOT / p).read_text()
scene = src('ProyectoGravedad/GameScene.swift')
s090 = src('ProyectoGravedad/GameScene090.swift')
menus = src('ProyectoGravedad/GameSceneMenus.swift')
csc = src('ProyectoGravedad/GameSceneCombat.swift')
effects = src('ProyectoGravedad/GameSceneEffects.swift')
loc = src('ProyectoGravedad/Localization.swift')
logic = src('ProyectoGravedad/CombatLogic.swift')
menulogic = src('ProyectoGravedad/MenuLogic.swift')
vivos = scene + s090 + menus + csc + effects

fallos = []
def check(nombre, cond):
    if not cond: fallos.append(nombre)

# Versión y progreso/idioma conservados (sin reseteo nuevo)
check('version 0.9.3/24', '"0.9.4"' in src('project.yml')
      and '"25"' in src('project.yml') and '?? "0.9.4"' in menus)
check('sin reseteo nuevo', 'Reset093' not in logic and 'borikenReseteo093' not in vivos)

# 1. Sin círculo de color en la previa
intro = menus[menus.index('func showLevelIntro'):menus.index('// MARK: - Pausa')]
check('previa sin circulo filo', 'filoR' not in intro and 'circleOfRadius: filoR' not in intro
      and 'sin círculo de color' in intro)

# 2. HP x3 literal, todas las dificultades, bosses y sombras/grupos
check('boss normal x3', [C.spec(i).enemy_hp for i in range(1, 6)]
      == [225, 300, 390, 375, 300])
check('boss hard x3', [C.hard_spec(i).enemy_hp for i in range(1, 6)]
      == [660, 555, 690, 525, 480])
check('boss caos x3', [C.chaos_spec(i).enemy_hp for i in range(1, 6)]
      == [510, 480, 570, 510, 435])
check('sombras x3', C.ShadowFight.HP_BY_SEGMENT == (195, 255, 315, 315, 315)
      and C.ShadowFight.HP_HARD_BY_SEGMENT == (330, 435, 540, 540, 540)
      and C.ShadowFight.HP_CHAOS_BY_SEGMENT == (360, 465, 555, 555, 555))
for node, diff, size in [(1, 'normal', 2), (12, 'hard', 3), (23, 'chaos', 4)]:
    f = C.ShadowFight.for_node_difficulty(node, diff, size)
    check(f'grupo {diff} suma x3', sum(f.hp_per_shadow) == f.total_hp
          and f.total_hp in (195, 435, 555))
check('swift HP x3', all(x in logic for x in (
    'enemyHP: 225', 'enemyHP: 390', '[1: 660, 2: 555, 3: 690, 4: 525, 5: 480]',
    '[1: 510, 2: 480, 3: 570, 4: 510, 5: 435]',
    '[195, 255, 315, 315, 315]', '[330, 435, 540, 540, 540]',
    '[360, 465, 555, 555, 555]')))

# 4-7. Sin escudos del jugador; Sol cura/carga; amuleto corazón;
# truco roba barra
check('sin shield en logica viva', 'shieldMax' not in logic
      and 'sunShield' not in logic and 'shieldGained' not in logic
      and 'var shield' not in logic)
check('sin pill/contador escudo', 'shieldPill' not in vivos
      and 'shownShield' not in vivos and '🛡' not in vivos)
check('sin textos escudo ES/EN', 'escudo' not in loc.lower().split('tabla completa')[1]
      and 'shield' not in loc.lower().split('tabla completa')[1])
st = C.CombatState(C.spec(1)); st.player_hp = 3
fx = C.MatchEffects.compute([0, 0, 0], 0, 0, 1, False, sun_count=1)
done = st.apply(fx)
check('sol cura 1', st.player_hp == 4 and done.sun_healed == 1)
st.player_hp = 5
done = st.apply(C.MatchEffects.compute([0, 0, 0], 0, 0, 1, False, sun_count=1))
check('sol lleno carga barra +15', done.sun_healed == 0
      and done.sun_ability_gained == 15 and st.ability_charge == 27)
check('hurt sin absorcion', st.hurt_player(2) == 2 and st.player_hp == 3)
check('amulet corazon', C.AMULET_ANIMALS_NEEDED.get('heart') == 1
      and C.AMULET_START_HEART == 1 and 'case heart, ability, slowLines' in logic
      and 'playerMaxHP = CombatBalance.playerMaxHP + Amulet.startHeart' in s090
      and 'corazon-rojo' in s090 and '"+1 corazón"' in loc)
check('amulet legado shield->heart', 'raw == "shield" ? .heart' in s090)
check('truco roba barra 15', C.shadow_trick_for_node(6) == 'stealAbility'
      and 'stealAbilityAmount = 15' in logic and 'stealAbility' in s090)

# 5. Gemas
fx = C.MatchEffects.compute([0, 0, 0], 0, 0, 1, False)
check('roja 5/gema', fx.packets[0].raw == 15)
fx = C.MatchEffects.compute([1, 1, 1], 0, 0, 1, False)
check('azul 3+barra+kuku', fx.packets[0].raw == 9 and fx.ability_charge == 12
      and fx.kuku_charge == 9)
st = C.CombatState(C.spec(1)); st.player_hp = 5
fx = C.MatchEffects.compute([2, 2, 2, 2], 0, 0, 1, False, green_heal_runs=1)
done = st.apply(fx)
check('verde 4+ lleno pega 3/gema', done.damage_dealt == 12 and done.healed == 0)
st.player_hp = 4; done = st.apply(fx)
check('verde 4+ cura 1', st.player_hp == 5 and done.healed == 1)
fx = C.MatchEffects.compute([2, 2, 2], 0, 0, 1, False)
check('verde 3 pega 3', fx.packets[0].raw == 9)
fx = C.MatchEffects.compute([3, 3, 3], 0, 0, 1, False)
check('dorada 3+Corazon', fx.packets[0].raw == 9 and fx.heart_charge == 3)
fx = C.MatchEffects.compute([4, 4, 4], 0, 0, 1, False)
check('violeta 3+multiplicador', fx.packets[0].raw == 9 and fx.gravity_charge == 3)
fx = C.MatchEffects.compute([0], 0, 0, 1, False, cemi_count=1)
check('cemi 40', any(p.raw == 40 and p.kind == 'piercing' for p in fx.packets))
fx = C.MatchEffects.compute([0], 0, 0, 1, False, sun_count=1)
check('sol 25 perforante', any(p.raw == 25 and p.kind == 'piercing' for p in fx.packets))
check('sol=cemi 18% max1 nunca juntas primera linea',
      C.SPECIAL_CHANCE_EACH == 0.18 and 'chanceEach = 0.18' in logic)

# 3. Textos: misterio sombras ES/EN, chips sin rombos que encogen,
# todo label centrado, claves completas
check('misterio sombras localizado',
      '.shadowsMystery: ("Sombras en la oscuridad.", "Shadows in the darkness.")' in loc
      and 'L10n.t(.shadowsMystery, language)' in logic)
check('chips smallText sin rombos', 'smallText: true' in s090
      and 'sinRombos: forceTexture || smallText' in scene
      and 'max(0.55, disponible / anchoTexto)' in scene)
check('labels centrados', 'l.horizontalAlignmentMode = .center' in scene
      and 'horizontalAlignmentMode = .left' not in vivos
      and 'horizontalAlignmentMode = .right' not in vivos)
enum = loc[loc.index('enum L10nKey'):loc.index('enum L10n {')]
keys = set()
for line in enum.splitlines():
    m = re.match(r'\s*case (.+)', line)
    if m: keys.update(x.strip() for x in m.group(1).split(','))
table = set(re.findall(r'\n        \.(\w+): \(', loc))
check('claves ES/EN completas', keys == table and len(keys) == 214)

# 8. Sin Bestiary en menú; Diario 4 secciones / 21 páginas
check('menu 5 sin bestiary', MainMenuLayout090.BUTTON_NAMES
      == ('btnPlay', 'btnFree', 'btnJournal', 'btnDaily', 'btnSettings')
      and [MainMenuLayout090.button_y(i) for i in range(5)]
      == [116.0, 58.0, 0.0, -58.0, -116.0]
      and 'btnBestiary' not in menus and 'showBestiary' not in vivos)
check('journal secciones', C.JOURNAL_SECTION_STARTS == (0, 4, 9, 16)
      and C.JOURNAL_PAGE_COUNT == 21 and C.journal_animal_page(1) == 4
      and C.journal_animal_page(5) == 8
      and all(x in s090 for x in ('.journalHeroes', '.journalAnimals',
                                  '.journalGems', '.journalStory',
                                  'btnJournalSection')))
check('journal animales corrupta/sana+dato+misterio',
      'imgs.corrupt' in s090 and 'imgs.healthy' in s090
      and 'entry?.infoLine' in s090 and 'mysteryLine(in: language)' in s090)
check('journal gemas arte+info', all(x in s090 for x in (
    '"gem0"', '"gema-cemi-grande"', '"gema-sol-grande"',
    '.gemCemiInfo', '.gemSunInfo', '.gemRedName')))
check('victoria a Diario/Animales', 'btnVictoryJournal' in menus
      and 'Journal090.animalPage(level: level)' in menus
      and C.GameProgress().victory_destination(11) == ('journalAnimal', 1))
check('tabs dentro del marco', abs(JournalLayout090.tab_x(0)) + 29 <= 124
      and abs(JournalLayout090.tab_x(3)) + 29 <= 124)

# 9. Check Caos verde; sin explicación Chaos
check('check caos verde', C.CheckStyle.asset_name(True, 'chaos') == 'check-verde'
      and C.CheckStyle.tint_rgb(True, 'chaos') == C.CheckStyle.GREEN_RGB
      and C.GameProgress.check_color_name('chaos') == 'verde')
check('sin nota caos', 'chaosBossNote' not in loc and 'chaosShadowNote' not in loc
      and 'more health, super-fast' not in loc
      and 'más vida, líneas rapidísimas' not in loc)

# 10-11. Tutorial/Diario sin escudos + Kukú
check('tutorial kuku y vidas', C.TUTORIAL_STEPS[3]
      == ('amulet', 'lives', 'superHalf', 'superFull', 'kuku')
      and 'tutKuku' in loc and 'tutorialEvent("kuku")' in s090)
check('kuku carga/duracion', C.KUKU_MAX_CHARGE == 30
      and C.KUKU_CHARGE_PER_GEM == 3 and C.KUKU_DELAY_SECONDS == 4.0
      and 'maxCharge = 30' in logic and 'delaySeconds = 4.0' in logic)
st = C.CombatState(C.spec(1))
for _ in range(4):
    st.apply(C.MatchEffects.compute([1, 1, 1], 0, 0, 1, False))
check('kuku llena con azules, nada por tiempo', st.kuku_ready
      and st.spend_kuku() and st.kuku_charge == 0)
check('kuku escena co-qui retrasa ataque y linea',
      'activateKuku()' in s090 and '"coqui"' in s090
      and 'attackTimer = max(0, attackTimer - KukuBalance.delaySeconds)' in s090
      and 'lineTimer = max(0, lineTimer - KukuBalance.delaySeconds)' in s090
      and 'kukuHit(point)' in scene and '"kuku"' in s090)
check('kuku journal habilidad', 'barrita se llena con matches verdes y azules' in loc
      and 'little bar fills with green and blue matches' in loc
      and 'croa' not in loc.lower() and 'croak' not in loc.lower())
check('hud corazones grandes barra ancha',
      'size: 29, porFila: 6' in csc and 'superBar.resize(width: cardW - 24' in csc
      and 'kukuWrap' in csc)

if fallos:
    print('FALLA test_093:', *fallos, sep='\n  ')
    sys.exit(1)
print('OK test_093')
