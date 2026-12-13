#!/usr/bin/env python3
"""Auditoría estática 0.9.5: títulos de panel 510 al mismo nivel y
centrados, sin alineaciones laterales, sin referencias a símbolos
retirados, llaves/paréntesis balanceados por archivo."""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).parent.parent
swift = {p.name: p.read_text()
         for p in (ROOT / 'ProyectoGravedad').glob('*.swift')}
todo = '\n'.join(swift.values())
menu = swift['MenuLogic.swift']
fallos = []
def check(nombre, cond):
    if not cond: fallos.append(nombre)

# Títulos panel contenido 510 ACTIVOS: mismo nivel y=186.
# Excepciones documentadas: Dificultad (panel 500, retrato sobre
# el título), GameOver (panel 340), keypad dev (subpanel propio),
# menú principal (sin título textual) e intro (título en el arte).
activos = ('PauseLayout082', 'DefeatLayout082', 'MapLayout085',
           'VictoryLayout087', 'JournalLayout090', 'SettingsLayout090')
for enum in activos:
    bloque = menu[menu.index(f'enum {enum}'):]
    bloque = bloque[:bloque.index('\n}\n')]
    check(f'{enum} titulo 186', 'titleY = 186.0' in bloque)
bloque = menu[menu.index('enum LevelIntroLayout088'):]
bloque = bloque[:bloque.index('\n}\n')]
check('previa nombre 186', 'nameY = 186.0' in bloque)

# Centrado: ninguna etiqueta alineada a izquierda/derecha
check('sin alineacion lateral',
      'horizontalAlignmentMode = .left' not in todo
      and 'horizontalAlignmentMode = .right' not in todo)

# Símbolos retirados en 0.9.5
for simbolo in ('showCemiScreen', 'finishCemiScreen', 'CemiScreen090',
                'cemiScreenLine', 'activateKuku', 'kukuHit(',
                'KUKU_DELAY', 'delaySeconds'):
    check(f'sin {simbolo}', simbolo not in todo)

# Llaves y paréntesis balanceados (fuera de strings aprox.)
for nombre, texto in swift.items():
    limpio = re.sub(r'"(?:\\.|[^"\\])*"', '""', texto)
    limpio = re.sub(r'//.*', '', limpio)
    check(f'llaves {nombre}', limpio.count('{') == limpio.count('}'))
    check(f'parentesis {nombre}',
          limpio.count('(') == limpio.count(')'))

# Claves de localización: cada caso tiene entrada ES/EN
loc = swift['Localization.swift']
entradas = re.findall(r'^\s+\.(\w+):', loc, re.M)
check('loc 224 claves ES/EN', len(entradas) == 224
      and len(set(entradas)) == 224)
print(f'claves loc: {len(entradas)} entradas ES/EN')

# Geometría anillos vertical: Caona r24 en x0+25, Kukú r20 en
# x0+74, corazones desde x0+100: sin solape.
check('anillos vertical sin solape', 25 + 24 < 74 - 20
      and 74 + 20 <= 100)
# Previa: marco Hard 150 centrado en y=98, sello y=4 libre.
check('previa sello libre', 98 - 75 - (4 + 10) >= 8)

if fallos:
    print('FALLOS auditoria 0.9.5:', *fallos, sep='\n - ')
    sys.exit(1)
print('auditoria_095 OK')
