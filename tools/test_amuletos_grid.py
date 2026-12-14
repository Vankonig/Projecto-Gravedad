#!/usr/bin/env python3
"""1.0.0 b30: grid de 5 amuletos en la previa, sin solapes.

Audita el espejo Y el Swift real (lección 0.7.1: el espejo solo
no basta). Geometría: filas 3+2 centradas en x=0, chips 78x40
con hueco, dentro del marco interior (±124 x, -231 y), sin
pisar título, misterio, Empezar ni Atrás. ES/EN legibles.
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from menu_logic_mirror import AmuletLayout090 as A

root = pathlib.Path(__file__).parent.parent
swift = (root / "ProyectoGravedad/MenuLogic.swift").read_text()
scene = (root / "ProyectoGravedad/GameScene090.swift").read_text()
menus = (root / "ProyectoGravedad/GameSceneMenus.swift").read_text()
loc = (root / "ProyectoGravedad/Localization.swift").read_text()
fails = []
def check(name, ok):
    print(("OK  " if ok else "FAIL"), name)
    if not ok: fails.append(name)

pos = [A.chip_position(i) for i in range(5)]
check("posiciones 3+2", pos == [(-83,-70),(0,-70),(83,-70),(-41.5,-114),(41.5,-114)])
# sin solape entre chips (hueco real en x o en y)
for i in range(5):
    for j in range(i+1,5):
        dx, dy = abs(pos[i][0]-pos[j][0]), abs(pos[i][1]-pos[j][1])
        check(f"sin solape {i}-{j}", dx >= A.CHIP_WIDTH + A.CHIP_GAP - 0.01 or dy >= A.CHIP_HEIGHT + A.ROW_GAP - 0.01)
# centrado: cada fila simétrica en x=0, conjunto centrado
check("fila1 centrada", pos[0][0] == -pos[2][0] and pos[1][0] == 0)
check("fila2 centrada", pos[3][0] == -pos[4][0])
# dentro del marco interior ±124 / -231
check("dentro marco x", all(abs(x) + A.CHIP_WIDTH/2 <= 124 for x,_ in pos))
check("dentro marco y", all(y - A.CHIP_HEIGHT/2 >= -231 for _,y in pos))
# vertical: misterio -24 (1 línea ~±8), título -44 (±7.5),
# fila1 top -50, fila2 bottom -134, Empezar -160±23, Atrás -206±21
check("titulo no pisa fila1", A.TITLE_Y - 7.5 >= -50 - 2)
check("fila2 no pisa Empezar", -114 - 20 > -160 + 23)
check("Empezar no pisa Atras", -160 - 23 > -206 + 21)
check("Atras dentro marco", -206 - 21 >= -231)
# solo seleccionado alumbra
check("alphas", A.UNSELECTED_ALPHA == 0.65 and A.LOCKED_ALPHA == 0.40 and not A.HAS_LOCK)
# Swift real coincide (constantes y fórmula, no el paso 52 viejo)
for frag in ["static let titleY = -44.0", "static let chipHeight = 40.0",
             "static let firstRowY = -70.0", "static let firstRowCount = 3",
             "static let unselectedAlpha = 0.65", "static let lockedAlpha = 0.40",
             "(chipWidth + chipGap)", "(chipHeight + rowGap)",
             "static let startY = -160.0", "static let mapY = -206.0"]:
    check(f"swift {frag}", frag in swift)
check("paso 52 viejo fuera", "Double(index - 2) * 52" not in swift)
check("escena usa grid", "chipPosition(index: i)" in scene and "unselectedAlpha" in scene)
check("menus usa constantes", "LevelIntroLayout088.startY" in menus and "LevelIntroLayout088.mapY" in menus)
# etiquetas ES/EN cortas y correctas
for frag in ['"+1 corazón"', '"Anillo +25%"', '"Líneas ×1.12"',
             '"Kukú listo"', '"Corazón +5"', '"+1 heart"', '"Ring +25%"',
             '"Lines ×1.12"', '"Kukú ready"', '"Heart +5"',
             '"Amuleto: solo 1 por pelea"', '"Amulet: only 1 per fight"']:
    check(f"label {frag}", frag in loc or frag in scene)
check("hard duo corto ES/EN", "Dúo negra y violeta: el daño va primero a la negra." in loc
      and "Black and violet duo: damage hits the black one first." in loc)
print("FALLOS:", fails if fails else "ninguno")
sys.exit(1 if fails else 0)
