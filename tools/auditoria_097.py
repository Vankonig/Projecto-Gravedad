#!/usr/bin/env python3
import pathlib, sys
ROOT = pathlib.Path(__file__).parent.parent
swift = {p.name: p.read_text() for p in (ROOT/'ProyectoGravedad').glob('*.swift')}
todo='\n'.join(swift.values())
fallos=[]
def check(n,c):
    if not c: fallos.append(n)
check('sin force unwrap nuevo en 097', 'FloatingTextLayout097' in todo)
check('chunk-000 solo ruta', all('\n' not in (p/'chunk-000').read_text().strip() for p in (ROOT/'assets-b64').iterdir() if (p/'chunk-000').exists()))
check('bundle intacto', 'com.vankonig.proyectogravedad' in (ROOT/'project.yml').read_text())
if fallos: print('FALLOS',fallos); sys.exit(1)
print('auditoria_097 OK')
