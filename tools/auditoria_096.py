#!/usr/bin/env python3
"""Auditoría estática 0.9.6: sin símbolos de halos/bordes
violetas ni segundo portrait de Sombra, títulos centrados,
llaves/paréntesis balanceados, claves ES/EN y pipeline de
assets (chunk-000 solo destino en los 142 assets)."""
import base64
import hashlib
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).parent.parent
swift = {p.name: p.read_text()
         for p in (ROOT / 'ProyectoGravedad').glob('*.swift')}
todo = '\n'.join(swift.values())
fallos = []


def check(nombre, cond):
    if not cond:
        fallos.append(nombre)


# Símbolos retirados en 0.9.6 (halos/bordes violetas, segundo
# círculo de Sombra y arte viejo de Sombras en la escena).
for simbolo in ('violetWrap', 'violetPortrait', 'violetReactNode',
                'violetRing', 'hardMarcoNode', 'hardCristalNode',
                'chaosMarkNode', 'possessedGlow', 'telegraphGlow',
                '"sombra-spawn"', '"hard-marco"', '"caos-marca"',
                'selectedAmulet == .slowLines', 'brilloEspecial',
                'storyLocked', 'storyUnlocked',
                'devUnlockAll && devLock.unlocked'):
    check(f'sin {simbolo}', simbolo not in todo)

# Sin alineaciones laterales (todo centrado).
check('sin alineacion lateral',
      'horizontalAlignmentMode = .left' not in todo
      and 'horizontalAlignmentMode = .right' not in todo)

# Llaves y paréntesis balanceados por archivo.
for nombre, texto in swift.items():
    limpio = re.sub(r'"(?:\\.|[^"\\])*"', '""', texto)
    limpio = re.sub(r'//.*', '', limpio)
    check(f'llaves {nombre}', limpio.count('{') == limpio.count('}'))
    check(f'parentesis {nombre}',
          limpio.count('(') == limpio.count(')'))

# Claves de localización: cada caso tiene entrada ES/EN.
loc = swift['Localization.swift']
entradas = re.findall(r'^\s+\.(\w+):', loc, re.M)
check('loc 228 claves ES/EN', len(entradas) == 228
      and len(set(entradas)) == 228)
print(f'claves loc: {len(entradas)} entradas ES/EN')

# Pipeline completo: AssetsBase64 <-> assets-b64, chunk-000
# solo con la ruta destino (auditoría pedida en 0.9.6).
fuentes = sorted((ROOT / 'AssetsBase64').glob('*.b64'))
check('142 assets en pipeline', len(fuentes) == 142)
for f in fuentes:
    texto = f.read_text()
    destino, _, resto = texto.partition('\n')
    destino = destino.strip()
    b64 = ''.join(resto.split())
    nombre = f.name[:-len('.b64')]
    out = ROOT / 'assets-b64' / nombre
    if not out.exists():
        check(f'{nombre} chunks existen', False)
        continue
    c0 = (out / 'chunk-000').read_text()
    check(f'{nombre} chunk-000 solo destino',
          c0.strip() == destino and '\n' not in c0.strip())
    datos = ''.join(c.read_text().strip()
                    for c in sorted(out.glob('chunk-*'))[1:])
    check(f'{nombre} datos == AssetsBase64', datos == b64)
    try:
        hashlib.sha256(base64.b64decode(datos, validate=True))
    except Exception:
        check(f'{nombre} base64 valido', False)
print(f'assets auditados: {len(fuentes)}')

if fallos:
    print('FALLOS auditoria 0.9.6:', *fallos, sep='\n - ')
    sys.exit(1)
print('auditoria_096 OK')
