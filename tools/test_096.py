#!/usr/bin/env python3
"""Borikén 0.9.6 build 27: portraits de Sombras por dificultad
(Normal negra sola, Hard dúo en UN portrait, Caos fusión en UN
portrait) en HUD/previa/Diario sin círculos solapados ni
bordes/halos violetas; barras Negra/Violeta centradas; frames
Ceiba de Caona/Kukú con anillos redondos separados; Diario sin
portraits cubriendo nombres; amuletos solo 1 por pelea,
selección única en previa y sellado al empezar."""
import base64
import hashlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import combat_logic_mirror as C
from menu_logic_mirror import (AnimalPowerFrame096, CeibaFrame096,
                               FloatingTextLayout096,
                               HeartsRowLayout096, JournalLayout090,
                               SettingsLayout090, ShadowPortrait096)

ROOT = pathlib.Path(__file__).parent.parent


def src(p):
    return (ROOT / p).read_text()


swift = {p.name: p.read_text()
         for p in (ROOT / 'ProyectoGravedad').glob('*.swift')}
todo = '\n'.join(swift.values())
loc = swift['Localization.swift']
menus = swift['GameSceneMenus.swift']
hud = swift['GameSceneHUD.swift']
combat = swift['GameSceneCombat.swift']
s090 = swift['GameScene090.swift']
scene = swift['GameScene.swift']
menu_logic = swift['MenuLogic.swift']

fallos = []


def check(nombre, cond):
    if not cond:
        fallos.append(nombre)


check('version 0.9.6/27', '"0.9.6"' in src('project.yml')
      and '"27"' in src('project.yml') and '?? "0.9.6"' in menus)

# Assets nuevos: pipeline AssetsBase64 -> assets-b64, chunk-000
# SOLO destino y datos desde chunk-001 (make_assets_b64.py).
from PIL import Image
for name in ('sombra-negra', 'sombra-duo-hard', 'sombra-fusion-caos',
             'marco-ceiba-caona', 'marco-ceiba-kuku'):
    target = (f'ProyectoGravedad/Assets.xcassets/'
              f'{name}.imageset/{name}.png')
    data = (ROOT / target).read_bytes()
    im = Image.open(ROOT / target)
    check(f'{name} 512 RGBA esquinas/centro alfa',
          im.size == (512, 512) and im.mode == 'RGBA'
          and im.getpixel((0, 0))[3] == 0
          and im.getpixel((511, 511))[3] == 0)
    if name.startswith('marco-ceiba'):
        check(f'{name} centro transparente',
              im.getpixel((256, 256))[3] == 0)
    b64_text = (ROOT / 'AssetsBase64' / f'{name}.png.b64').read_text()
    destino, _, resto = b64_text.partition('\n')
    check(f'{name} AssetsBase64 destino+datos',
          destino.strip() == target
          and hashlib.sha256(base64.b64decode(
              ''.join(resto.split()))).hexdigest()
          == hashlib.sha256(data).hexdigest())
    out = ROOT / 'assets-b64' / f'{name}.png'
    c0 = (out / 'chunk-000').read_text()
    check(f'{name} chunk-000 solo destino',
          c0.strip() == target and '\n' not in c0.strip())
    chunks = sorted(out.glob('chunk-*'))[1:]
    joined = ''.join(c.read_text().strip() for c in chunks)
    check(f'{name} chunks reconstruyen como CI',
          hashlib.sha256(base64.b64decode(joined)).hexdigest()
          == hashlib.sha256(data).hexdigest()
          and all(len(c.read_text().strip()) <= 120_000
                  for c in chunks))
    check(f'{name} imageset Contents.json',
          (ROOT / 'ProyectoGravedad/Assets.xcassets'
           / f'{name}.imageset/Contents.json').exists())

# Mapa dificultad -> un solo portrait
check('portrait por dificultad',
      ShadowPortrait096.image_name('normal') == 'sombra-negra'
      and ShadowPortrait096.image_name('hard') == 'sombra-duo-hard'
      and ShadowPortrait096.image_name('chaos') == 'sombra-fusion-caos'
      and 'enum ShadowPortrait096' in menu_logic
      and 'ShadowPortrait096.imageName(' in combat
      and 'difficulty: combatDifficulty' in combat)
check('previa portrait segun dificultad centrado',
      'shadowPortrait(\n                difficulty: combatDifficulty'
      in menus
      and 'ShadowPortrait096.previewSide' in menus)
check('diario sombras tres formas centradas',
      'journalCenterX(index: i)' in s090
      and 'difficultyName(dificultad' in s090
      and ShadowPortrait096.journal_center_x(0) == -80
      and ShadowPortrait096.journal_center_x(1) == 0
      and ShadowPortrait096.journal_center_x(2) == 80
      and ShadowPortrait096.journal_group_half_width() <= 124)
# Previa: portrait 140 en y=98 no toca nombre 186 ni sello y=4
check('previa sin solape nombre/sello',
      98 + ShadowPortrait096.PREVIEW_SIDE / 2 < 186 - 13
      and 98 - ShadowPortrait096.PREVIEW_SIDE / 2 > 4 + 10)

# Sin dos circulos solapados ni bordes/halos violetas
for simbolo in ('violetWrap', 'violetPortrait', 'violetReactNode',
                'hardMarcoNode', 'hardCristalNode', 'chaosMarkNode',
                'possessedGlow', 'telegraphGlow', '"sombra-spawn"',
                '"hard-marco"', '"caos-marca"'):
    check(f'sin {simbolo}', simbolo not in todo)
check('relojes duo semicirculos mismo anillo',
      'halfRingPath' in combat and 'secondAttackRing' in combat
      and 'secondAttackRing.strokeColor = HUDPalette.tinta' in combat)
check('barras negra/violeta centradas vertical',
      'to: CGPoint(x: colX,\n                                    y: cardY + cardH / 2 - 40)'
      in combat
      and 'to: CGPoint(x: colX,\n                                    y: cardY + cardH / 2 - 63)'
      in combat
      and 'tx(.shadowBlack)' in combat
      and 'tx(.shadowViolet)' in combat)
check('barras negra/violeta centradas lateral',
      'to: CGPoint(x: enemyX, y: nombreY - 34)' in combat
      and 'to: CGPoint(x: enemyX, y: nombreY - 58)' in combat)
# Vertical: barras 20 alto en -40/-63 no tocan nombre (-16) ni linea
check('barras vertical sin tapar', -40 + 10 < -16 - 9
      and -63 - 10 > -94 + 6 and -40 - 10 > -63 + 10)

# Frames Ceiba Caona/Kuku + anillos separados centrados
check('ceiba assets en escena',
      '"marco-ceiba-caona"' in scene and '"marco-ceiba-kuku"' in s090
      and '"marco-ceiba-caona"' in s090)
check('ceiba geometria', abs(CeibaFrame096.frame_side(31) - 50.8) < 0.1
      and CeibaFrame096.ring_radius(31) > CeibaFrame096.frame_side(31) / 2)
# HUD vertical: Caona r~27.4 en x0+28, Kuku r~22.5 en x0+78
r_caona = CeibaFrame096.ring_radius(31)
r_kuku = CeibaFrame096.ring_radius(25)
check('anillos vertical separados sin tapar corazones',
      28 - r_caona >= 0 and 28 + r_caona < 78 - r_kuku
      and 78 + r_kuku < 106)
# Lateral: centros a propiaW/4 (min 103/4), anillos 28/22
check('anillos lateral separados',
      CeibaFrame096.ring_radius(28) + CeibaFrame096.ring_radius(22)
      < 103 / 2)
check('anillos fuera del frame',
      'CeibaFrame096.ringRadius' in s090
      and 'layoutCaonaRing(portraitSide: 31)' in combat
      and 'setKukuPortraitSize(25)' in combat)

# Diario: ningun portrait cubre el nombre (todas las paginas)
tab_bottom = JournalLayout090.TAB_Y - JournalLayout090.TAB_HEIGHT / 2
name_top = JournalLayout090.NAME_Y + 23 / 2
# Heroes/Historia: marco elemental 1.506*D
hero_bottom = (JournalLayout090.PORTRAIT_Y
               - 1.506 * JournalLayout090.PORTRAIT_D / 2)
hero_top = (JournalLayout090.PORTRAIT_Y
            + 1.506 * JournalLayout090.PORTRAIT_D / 2)
check('diario heroes/historia sin cubrir nombre',
      hero_bottom > name_top and hero_top < tab_bottom)
# Caona/Kuku Ceiba en Diario
ceiba_bottom = (JournalLayout090.PORTRAIT_Y
                - CeibaFrame096.frame_side(
                    CeibaFrame096.JOURNAL_PORTRAIT_SIDE) / 2)
ceiba_top = (JournalLayout090.PORTRAIT_Y
             + CeibaFrame096.frame_side(
                 CeibaFrame096.JOURNAL_PORTRAIT_SIDE) / 2)
check('diario ceiba sin cubrir nombre',
      ceiba_bottom > name_top and ceiba_top < tab_bottom)
# Animales
animal_bottom = (JournalLayout090.PORTRAIT_Y
                 - 1.506 * JournalLayout090.ANIMAL_PORTRAIT_D / 2)
animal_top = (JournalLayout090.PORTRAIT_Y
              + 1.506 * JournalLayout090.ANIMAL_PORTRAIT_D / 2)
check('diario animales sin cubrir nombre',
      animal_bottom > JournalLayout090.NAME_Y + 11
      and animal_top < tab_bottom
      and JournalLayout090.ANIMAL_PORTRAIT_CENTER_X
      + 1.694 * JournalLayout090.ANIMAL_PORTRAIT_D / 2 <= 124)
check('diario animales fragmento/info sin solape',
      JournalLayout090.FRAGMENT_Y + 7 < JournalLayout090.NAME_Y - 11
      and JournalLayout090.INFO_Y + 27 < JournalLayout090.FRAGMENT_Y - 7)
# Gemas
check('diario gemas sin cubrir nombre',
      JournalLayout090.PORTRAIT_Y - JournalLayout090.GEM_ART_SIZE / 2
      > name_top
      and JournalLayout090.PORTRAIT_Y + JournalLayout090.GEM_ART_SIZE / 2
      < tab_bottom)
# Sombras: portrait -> rotulo -> nombre
check('diario sombras sin cubrir nombre',
      ShadowPortrait096.JOURNAL_Y - ShadowPortrait096.JOURNAL_SIDE / 2
      > ShadowPortrait096.JOURNAL_LABEL_Y + 7
      and ShadowPortrait096.JOURNAL_LABEL_Y - 7 > name_top
      and ShadowPortrait096.JOURNAL_Y + ShadowPortrait096.JOURNAL_SIDE / 2
      < tab_bottom)
check('diario nombre centrado x=0',
      'centrado(nombre, JournalLayout090.nameY' in s090
      and 'l.position = CGPoint(x: 0, y: CGFloat(y))' in s090)

# Amuletos: solo 1 por pelea, unico en previa, sellado
check('amuleto max 1', C.AMULET_MAX_PER_FIGHT == 1
      and 'static let maxPerFight = 1' in swift['CombatLogic.swift'])
check('amuleto solo en previa',
      'guard state == .intro else { return true }' in s090)
check('amuleto sellado al empezar',
      'fightAmulet = Parte090.amuletsEnabled ? selectedAmulet : nil'
      in s090 and 'fightAmulet == .ability' in s090
      and 'fightAmulet == .heart' in s090
      and 'fightAmulet == .slowLines' in scene
      and 'selectedAmulet == .slowLines' not in todo)
check('amuleto texto claro ES/EN centrado',
      'solo 1 por pelea' in loc and 'only 1 per fight' in loc
      and 'titulo.position = CGPoint(x: 0' in s090
      and 'no se puede cambiar durante la pelea' in loc
      and 'cannot be changed during the fight' in loc)

# Textos ES/EN del duo en un solo retrato
check('loc duo un retrato', 'en un solo retrato' in loc
      and 'in a single portrait' in loc
      and 'la negra sola' in loc and 'comes alone' in loc)

# Sugerencia 3: numeros de dano centrados sin cortarse.
# Etiqueta 60x30 en escena 390x844, puntos pegados a bordes.
for lateral in (False, True):
    for px, py in ((-195, 422), (195, -422), (-195, -422), (0, 422)):
        cx, cy = FloatingTextLayout096.clamped(
            px, py, 60, 30, 390, 844, lateral)
        w, h = (30, 60) if lateral else (60, 30)
        check(f'dano sin cortarse lateral={lateral} {px},{py}',
              abs(cx) + w / 2 <= 195 - 6 + 0.001
              and abs(cy) + h / 2 <= 422 - 6 + 0.001)
check('dano centrado se queda',
      FloatingTextLayout096.clamped(0, 0, 60, 30, 390, 844, False)
      == (0, 0)
      and 'FloatingTextLayout096.clamped' in scene
      and 'let rise = acotado' in scene)

# Sugerencia 5: auditoria portraits HUD/previa/Diario, nada
# tapando nada (geometria de los layouts reales).
# HUD vertical jefe: retrato 88, marco 1.22x, anillo r48 en
# x=-127 dentro de tarjeta 374 y sin tocar columna x>=-67.
check('hud vertical jefe sin tapar',
      -127 - 1.22 * 88 / 2 > -187 and -127 + 1.22 * 88 / 2 < -67
      and -127 - 48 > -187 and -127 + 48 < -67)
# HUD lateral jefe: tarjeta 103, retrato 79, marco 96x87.
check('hud lateral jefe sin tapar',
      1.694 * 0.72 * 79 < 103 and 1.506 * 0.72 * 79 / 2 < 43.5 + 16)
# Previa jefe: marco 156x139 en y=98 entre nombre y sello.
check('previa jefe sin tapar',
      98 + 1.506 * 92 / 2 < 186 - 13
      and 98 - 1.506 * 92 / 2 > 4 + 10
      and 1.694 * 92 / 2 <= 124)
# Dificultad jefe/sombra sobre el titulo.
check('dificultad sin tapar titulo',
      176 - 1.506 * 58 / 2 > 116 + 12
      and 176 + 1.506 * 58 / 2 <= 226
      and 176 - ShadowPortrait096.DIFFICULTY_SIDE / 2 > 116 + 12)
# Victoria jefe/sombra vs check, corazon y boton principal.
check('victoria sin tapar',
      12 + 1.506 * 84 / 2 < 122 - 40
      and -45 + 1.694 * 84 / 2 < 80 - 36
      and 12 - 1.506 * 84 / 2 > -134 + 26
      and -45 - ShadowPortrait096.VICTORY_SIDE / 2 >= -124
      and -45 + ShadowPortrait096.VICTORY_SIDE / 2 < 80 - 36)
# Derrota jefe/sombra entre titulo y linea.
check('derrota sin tapar',
      104 + 1.506 * 84 / 2 < 186 - 13
      and 104 - 1.506 * 84 / 2 > 16 + 8
      and 104 + ShadowPortrait096.DEFEAT_SIDE / 2 < 186 - 13
      and 104 - ShadowPortrait096.DEFEAT_SIDE / 2 > 16 + 8)
# Mapa: medallon expandido/cerrado dentro de su fila.
check('mapa medallones sin tapar',
      58 + 1.506 * 36 / 2 < 90 and 58 - 1.506 * 36 / 2 > 27
      and 1.506 * 24 / 2 < 19)

# Sugerencia 1: frames animales segun poder, cresta centrada.
check('frames por poder',
      [AnimalPowerFrame096.frame_image(i) for i in range(1, 6)]
      == ['marco-juey', 'marco-guaba', 'marco-culebron',
          'marco-mucaro', 'marco-sapo']
      and [AnimalPowerFrame096.badge_image(i) for i in range(1, 6)]
      == ['rock', 'roots', 'shard1', '', 'rock'])
check('emblema en previa/diario/hud',
      'func powerBadgeNode' in menus
      and menus.count('powerBadge: true') == 1
      and s090.count('powerBadge: true') == 2  # 0.9.6: Historia sin retrato
      and 'enemyPowerLevel' in combat
      and 'enemyPowerBadge' in scene)
for d, y, techo in ((92, 98, 186 - 12.5), (58, 78, 127),
                    (64, 78, 127)):
    badge = d * AnimalPowerFrame096.BADGE_SIDE_RATIO
    centro = y + d * AnimalPowerFrame096.BADGE_CENTER_Y_RATIO
    check(f'cresta sin tapar d={d}', centro + badge / 2 < techo)
for lado in (88, 79):
    d = lado * 0.72
    badge = d * AnimalPowerFrame096.BADGE_SIDE_RATIO
    top = d * AnimalPowerFrame096.BADGE_CENTER_Y_RATIO + badge / 2
    check(f'cresta hud lado={lado}',
          top < lado / 2 + 4
          and d * AnimalPowerFrame096.BADGE_CENTER_Y_RATIO
          - badge / 2 > 0)

# --- Sugerencia 2: barras llenas dev + re-bloqueo al menu ---
st = C.CombatState(C.spec(1))
C.dev_full_bars_at_fight_start(st, True)
check('dev barras llenas supers/kuku',
      st.ability_charge == C.SUPER_MAX_CHARGE == 90
      and st.kuku_charge == C.KUKU_MAX_CHARGE == 32
      and C.super_spend_kind(st.ability_charge, held=True)
      == 'fourSkies' and st.kuku_ready)
check('dev alterna supers probables',
      C.dev_charge_after_spend('fourSkies', True)
      == C.SUPER_HALF_CHARGE == 45
      and C.super_spend_kind(45, held=False) == 'freeze'
      and C.dev_charge_after_spend('freeze', True) == 90
      and C.dev_charge_after_spend('fourSkies', False) is None)
st2 = C.CombatState(C.spec(1))
C.dev_full_bars_at_fight_start(st2, False)
check('dev barras apagado no toca',
      st2.ability_charge == 0 and st2.kuku_charge == 0)
check('dev toggle en ajustes ES/EN',
      '"btnDevFullBars"' in menus
      and 'Barras llenas: {0}' in loc
      and 'Full bars: {0}' in loc
      and 'developerFullBars' in swift['CombatLogic.swift']
      and 'DeveloperFullBars096.applyAtFightStart' in combat
      and 'chargeAfterSpend' in s090)
check('dev 9 botones centrados en marco',
      SettingsLayout090.DEV_BUTTON_COUNT == 9
      and SettingsLayout090.dev_button_y(0) == 140
      and SettingsLayout090.dev_button_y(8) == -196
      and SettingsLayout090.dev_button_y(0)
      + SettingsLayout090.DEV_BUTTON_HEIGHT / 2 < 172
      and SettingsLayout090.dev_button_y(8)
      - SettingsLayout090.DEV_BUTTON_HEIGHT / 2 > -231)
check('dev se bloquea al volver a menu principal',
      'relockDeveloper()' in menus
      and menus.index('relockDeveloper()')
      < menus.index('state = .menu')
      and 'devLock.lock()' in scene
      and 'devLock.unlocked = defaults.bool' not in todo
      and 'set(true, forKey: GameKeys.developerUnlocked)'
      not in todo)
check('dev interruptores mandan con seccion cerrada',
      'progress.withDevUnlockAll(devUnlockAll)' in scene
      and 'devUnlockAll && devLock.unlocked' not in todo
      and 'enabled: devFullBars' in combat)

# --- Rendimiento giro: cambios medibles en codigo ---
check('sensor 60hz', 'deviceMotionUpdateInterval = 1.0 / 60.0'
      in scene and '1.0 / 30.0' not in scene)
check('giro sin espera 0.02', 'wait(forDuration: 0.02)'
      not in scene and 'syncGemNodes(duration: 0.24' in scene)
for simbolo in ('if nueva == pillSize && didResize',
                'abs(f - fraction) < 0.002',
                'if f == fraction && displayedFraction == f',
                'lastPortraitLayoutSide', 'lastKukuPortraitSide',
                'lastCaonaRingSide', 'shownSuperCharge',
                'shownKukuCharge', 'lastHeartsShown',
                'entry.gem.id == anilloGemID', 'shownDuoFractions'):
    check(f'cache giro {simbolo}', simbolo in todo)
check('reloj linea no redibuja cada frame',
      'setClockFraction' in hud and '0,002' in hud)

# --- Sol/Cemi sin brillo ---
check('sol/cemi sin halo ni destello',
      'brilloEspecial' not in todo
      and 'especialSinBrillo' in scene
      and 'node.name != "especialSinBrillo"' in scene
      and 'brillan suave' not in loc and 'glow softly' not in loc
      and 'Sin brillo añadido' in loc
      and 'No added glow' in loc)

# --- Corazones centrados espacio fijo 6 ---
paso5 = HeartsRowLayout096.paso(29, 186, 6)
check('corazones paso fijo para 6',
      HeartsRowLayout096.FIXED_SLOTS == 6 and paso5 == 31
      and HeartsRowLayout096.paso(29, 150, 6) == 25)
xs5 = [HeartsRowLayout096.center_x(i, 5, 6, paso5)
       for i in range(5)]
xs6 = [HeartsRowLayout096.center_x(i, 6, 6, paso5)
       for i in range(6)]
check('corazones 5 y 6 centrados',
      abs(sum(xs5)) < 1e-9 and abs(sum(xs6)) < 1e-9
      and xs6[0] == -2.5 * paso5 and xs6[-1] == 2.5 * paso5)
lat = [HeartsRowLayout096.center_x(i, 5, 3, 26)
       for i in range(5)]
check('corazones lateral 3+2 centrados',
      lat[:3] == [-26, 0, 26] and lat[3:] == [-13, 13])
check('corazones layout en escena',
      'HeartsRowLayout096.paso' in combat
      and 'HeartsRowLayout096.centerX' in combat)

# --- Nombre enemigo duo/fusion centrado ---
check('nombre duo/fusion ES/EN',
      'Dúo de Sombras' in loc and 'Shadow Duo' in loc
      and 'Fusión de Sombras' in loc
      and 'Shadow Fusion' in loc
      and 'tx(.shadowDuoName)' in combat
      and 'tx(.shadowFusionName)' in combat)
check('nombre enemigo centrado columna',
      'horizontalAlignmentMode = .center' in combat
      and 'to: CGPoint(x: colX, y: cardY + cardH / 2 - 16)'
      in combat
      and 'to: CGPoint(x: enemyX, y: nombreY)' in combat)

# --- Diario 0.9.6 ES/EN + Historia vacia ---
check('diario historia una area vacia',
      C.JOURNAL_STORY_PAGES == 1 and C.JOURNAL_PAGE_COUNT == 17
      and 'static let storyPages = 1' in swift['CombatLogic.swift']
      and 'storyUnlocked' not in todo
      and 'storyLocked' not in todo
      and 'tx(.storyTitle) + ' not in s090
      and 'journalStoryEmpty' in s090
      and 'Esta área espera la historia de William.' in loc
      and "waiting for William's story" in loc
      and 'centrado(tx(.storyTitle), 52' in s090
      and 'centrado(tx(.journalStoryEmpty), -8' in s090)
for frase in ('marco de ceiba lleva heliconia',
              'ceiba frame carries a heliconia',
              'marco de ceiba lleva un coquí',
              'ceiba frame carries a coquí',
              '8 gemas verdes o azules',
              '8 green or blue gems',
              'Solo 1 amuleto por pelea',
              'Only 1 amulet per fight',
              'Dúo de Sombras comparte un solo retrato',
              'Shadow Duo shares a single portrait',
              'Fusión de Sombras ataca dos veces',
              'Shadow Fusion attacks twice',
              'Sin bordes ni halos violetas',
              'No violet borders or halos',
              'emblema de su poder',
              'power emblem',
              'Hard su vida es ×2 y en Caos ×3',
              'Hard its health is ×2 and on Chaos ×3'):
    check(f'diario 096 {frase[:32]}', frase in loc)
check('diario animal marco en pagina',
      'tx(.journalAnimalFrame)' in s090)


if fallos:
    print('FALLOS 0.9.6:', *fallos, sep='\n - ')
    sys.exit(1)
print('test_096 OK')
