#!/usr/bin/env python3
"""Pruebas de la lógica pura de «Proyecto Gravedad» (espejo en Python).

Uso:  python3 tools/test_logic.py

Prueba ``board_logic_mirror.py``, que espeja función por función
``BoardLogic.swift`` (no hay Swift en esta máquina Linux). Cada caso usa un
tablero concreto y verifica el resultado EXACTO — posiciones, ids, tipos,
cadenas — no solo que nada reviente. Al final hay una prueba de estrés
aleatoria con semilla fija que verifica invariantes tras cada operación.

Salida: una línea PASA/FALLA por caso y un resumen. Exit code 0 si todo
pasa, 1 si falla algo. Sin dependencias externas.

Convención en los tableros de prueba: cada gema se escribe
``(x, y, id, tipo)``, con x = 0..5 (izquierda a derecha del aparato) e
y = 0..7 (abajo a arriba del aparato).
"""

import random
import sys
from collections import Counter
from statistics import mean, median

import combat_logic_mirror as C
from board_logic_mirror import (
    CLOCKWISE_ORDER,
    HEIGHT,
    WIDTH,
    Board,
    Gem,
    Gravity,
    LineResult,
    depth,
    lanes,
)

DOWN, UP, LEFT, RIGHT = Gravity.DOWN, Gravity.UP, Gravity.LEFT, Gravity.RIGHT

_passed = 0
_failed = 0
_failures: list[str] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    global _passed, _failed
    if condition:
        _passed += 1
        print(f"  PASA  {name}")
    else:
        _failed += 1
        _failures.append(name)
        print(f"  FALLA {name}" + (f"\n          {detail}" if detail else ""))


def check_eq(name: str, got, expected) -> None:
    check(name, got == expected, f"esperado: {expected!r}\n          obtenido: {got!r}")


def section(title: str) -> None:
    print(f"\n{title}")


def make_board(*gems: tuple[int, int, int, int]) -> Board:
    """Tablero a partir de gemas (x, y, id, tipo)."""
    board = Board()
    for x, y, gem_id, gem_type in gems:
        assert board.gem_at((x, y)) is None, f"celda repetida en la prueba: {(x, y)}"
        board.set_gem((x, y), Gem(id=gem_id, type=gem_type))
    return board


def contents(board: Board) -> dict:
    """{(x, y): (id, tipo)} de todas las gemas: la foto exacta del tablero."""
    return {pos: (gem.id, gem.type) for pos, gem in board.all_gems()}


def positions_by_id(board: Board) -> dict:
    return {gem.id: pos for pos, gem in board.all_gems()}


# ======================================================================
# 0. Fundamentos: gravedad, lanes, depth, alturas
# ======================================================================

def test_fundamentals() -> None:
    section("0. Gravedad, lanes y profundidades")

    check_eq("vectores de gravedad",
             [g.vector for g in (DOWN, UP, LEFT, RIGHT)],
             [(0, -1), (0, 1), (-1, 0), (1, 0)])
    check_eq("orden horario en pantalla: down, left, up, right",
             CLOCKWISE_ORDER, [DOWN, LEFT, UP, RIGHT])

    check_eq("lanes(down): 6 columnas, y=0..7 desde el borde",
             lanes(DOWN),
             [[(x, y) for y in range(8)] for x in range(6)])
    check_eq("lanes(up): 6 columnas, y=7..0 desde el borde",
             lanes(UP),
             [[(x, y) for y in range(7, -1, -1)] for x in range(6)])
    check_eq("lanes(left): 8 filas, x=0..5 desde el borde",
             lanes(LEFT),
             [[(x, y) for x in range(6)] for y in range(8)])
    check_eq("lanes(right): 8 filas, x=5..0 desde el borde",
             lanes(RIGHT),
             [[(x, y) for x in range(5, -1, -1)] for y in range(8)])
    check_eq("depth: 8 en vertical, 6 en horizontal",
             [depth(g) for g in (DOWN, UP, LEFT, RIGHT)], [8, 8, 6, 6])

    # Alturas cuentan gemas, no la posición de la más alta (hay huecos).
    board = make_board((0, 0, 1, 0), (0, 7, 2, 1), (3, 4, 3, 2))
    check_eq("lane_heights(down) con huecos", board.lane_heights(DOWN),
             [2, 0, 0, 1, 0, 0])
    check_eq("lane_heights(left) con huecos", board.lane_heights(LEFT),
             [1, 0, 0, 0, 1, 0, 0, 1])


# ======================================================================
# 1. settle en las 4 direcciones
# ======================================================================

def test_settle() -> None:
    section("1. settle en las 4 direcciones (orden e ids movidos)")

    # DOWN: columna 1 con tres gemas flotando (y=1,4,7) y columna 3 con
    # una ya en el suelo (id 13, no se mueve) y otra en y=2.
    board = make_board(
        (1, 1, 10, 0), (1, 4, 11, 1), (1, 7, 12, 2),
        (3, 0, 13, 3), (3, 2, 14, 4),
    )
    moved = board.settle(DOWN)
    check_eq("down: compacta hacia y=0 preservando el orden 10<11<12",
             contents(board),
             {(1, 0): (10, 0), (1, 1): (11, 1), (1, 2): (12, 2),
              (3, 0): (13, 3), (3, 1): (14, 4)})
    check_eq("down: ids movidos (13 ya estaba en el suelo)",
             moved, {10, 11, 12, 14})
    check_eq("down: un segundo settle no mueve nada", board.settle(DOWN), set())

    # UP: columna 2 con gemas en y=0,3,6; desde el borde superior el orden
    # es 22,21,20, así que 22 queda arriba del todo. Id 23 ya está en y=7.
    board = make_board(
        (2, 0, 20, 0), (2, 3, 21, 1), (2, 6, 22, 2),
        (0, 7, 23, 3),
    )
    moved = board.settle(UP)
    check_eq("up: compacta hacia y=7 preservando el orden desde arriba",
             contents(board),
             {(2, 7): (22, 2), (2, 6): (21, 1), (2, 5): (20, 0),
              (0, 7): (23, 3)})
    check_eq("up: ids movidos", moved, {20, 21, 22})

    # LEFT: fila 3 con gemas en x=1,4,5; fila 0 con una en el borde y otra
    # con un hueco delante.
    board = make_board(
        (1, 3, 30, 0), (4, 3, 31, 1), (5, 3, 32, 2),
        (0, 0, 33, 3), (2, 0, 34, 4),
    )
    moved = board.settle(LEFT)
    check_eq("left: compacta hacia x=0 preservando el orden 30<31<32",
             contents(board),
             {(0, 3): (30, 0), (1, 3): (31, 1), (2, 3): (32, 2),
              (0, 0): (33, 3), (1, 0): (34, 4)})
    check_eq("left: ids movidos (33 ya estaba en el borde)",
             moved, {30, 31, 32, 34})

    # RIGHT: fila 5 con gemas en x=0,2,4; desde la derecha el orden es
    # 42,41,40. Id 43 ya está en x=5.
    board = make_board(
        (0, 5, 40, 0), (2, 5, 41, 1), (4, 5, 42, 2),
        (5, 7, 43, 3),
    )
    moved = board.settle(RIGHT)
    check_eq("right: compacta hacia x=5 preservando el orden desde la derecha",
             contents(board),
             {(5, 5): (42, 2), (4, 5): (41, 1), (3, 5): (40, 0),
              (5, 7): (43, 3)})
    check_eq("right: ids movidos", moved, {40, 41, 42})


# ======================================================================
# 2. Matches
# ======================================================================

def test_matches() -> None:
    section("2. Matches: horizontal, vertical, de 4, en L y con hueco")

    # Horizontal de 3, con un tipo distinto pegado a la derecha y una gema
    # del mismo tipo encima de un extremo (racha vertical de solo 2).
    board = make_board(
        (1, 2, 1, 1), (2, 2, 2, 1), (3, 2, 3, 1),
        (4, 2, 4, 2), (1, 3, 5, 1),
    )
    check_eq("horizontal de 3: solo la racha, no los vecinos",
             board.find_matches(), {(1, 2), (2, 2), (3, 2)})

    # Vertical de 3, con otro tipo encima y una del mismo tipo al lado.
    board = make_board(
        (4, 0, 1, 2), (4, 1, 2, 2), (4, 2, 3, 2),
        (4, 3, 4, 3), (5, 0, 5, 2),
    )
    check_eq("vertical de 3: solo la racha",
             board.find_matches(), {(4, 0), (4, 1), (4, 2)})

    # Racha de 4: cuentan las 4, no 3.
    board = make_board(
        (0, 5, 1, 3), (1, 5, 2, 3), (2, 5, 3, 3), (3, 5, 4, 3),
        (4, 5, 5, 4),
    )
    check_eq("racha de 4: las 4 posiciones",
             board.find_matches(), {(0, 5), (1, 5), (2, 5), (3, 5)})

    # L: horizontal (0,0)-(2,0) + vertical (0,0)-(0,2), esquina compartida.
    # La unión son 5 gemas, no 6.
    board = make_board(
        (0, 0, 1, 4), (1, 0, 2, 4), (2, 0, 3, 4),
        (0, 1, 4, 4), (0, 2, 5, 4),
        (3, 0, 6, 0), (0, 3, 7, 1),
    )
    check_eq("L de 3+3: unión de 5, esquina una sola vez",
             board.find_matches(), {(0, 0), (1, 0), (2, 0), (0, 1), (0, 2)})

    # Sin match: dos parejas del mismo tipo separadas por un hueco en
    # horizontal, y pareja + hueco + una en vertical.
    board = make_board(
        (0, 0, 1, 0), (1, 0, 2, 0), (3, 0, 3, 0), (4, 0, 4, 0),
        (5, 0, 5, 1), (5, 1, 6, 1), (5, 3, 7, 1),
    )
    check_eq("huecos rompen la racha: ningún match",
             board.find_matches(), set())

    # Dos matches separados a la vez: se limpian en la misma cadena.
    board = make_board(
        (0, 0, 1, 0), (1, 0, 2, 0), (2, 0, 3, 0),
        (5, 5, 4, 2), (5, 6, 5, 2), (5, 7, 6, 2),
    )
    check_eq("dos rachas separadas: unión de las 6",
             board.find_matches(),
             {(0, 0), (1, 0), (2, 0), (5, 5), (5, 6), (5, 7)})


# ======================================================================
# 3. Cadena tras la caída
# ======================================================================

def test_chain() -> None:
    section("3. Cadena tras la caída")

    # Gravedad down. La columna 1 tiene una vertical de tipo 0 (y=0,1,2)
    # con una gema de tipo 1 encima (y=3, id 14). En el suelo, a ambos
    # lados, tipo 1 en x=0 y x=2 — separados por el tipo 0, así que al
    # principio NO hay match horizontal. Al limpiarse la vertical, id 14
    # cae a (1,0) y completa el 1-1-1 del suelo: cadena 2. La gema id 99
    # de la esquina es testigo de que no se toca nada más.
    board = make_board(
        (0, 0, 10, 1),
        (1, 0, 11, 0), (1, 1, 12, 0), (1, 2, 13, 0), (1, 3, 14, 1),
        (2, 0, 15, 1),
        (5, 0, 99, 3),
    )
    check_eq("al principio solo matchea la vertical de la columna 1",
             board.find_matches(), {(1, 0), (1, 1), (1, 2)})
    chains = board.resolve_chains(DOWN)
    check_eq("resolve_chains: cadena 1 limpia 3, la caída provoca cadena 2 de 3",
             chains, [(1, 3), (2, 3)])
    check_eq("tablero final: solo queda la gema testigo",
             contents(board), {(5, 0): (99, 3)})

    # Sin matches, resolve_chains no hace nada (ni settle: eso es del que llama).
    board = make_board((0, 5, 1, 0), (1, 0, 2, 1))
    check_eq("sin matches: lista vacía", board.resolve_chains(DOWN), [])
    check_eq("sin matches: el tablero no se asienta solo",
             positions_by_id(board), {1: (0, 5), 2: (1, 0)})


# ======================================================================
# 4. Match provocado por un giro
# ======================================================================

def test_rotation_match() -> None:
    section("4. Match provocado por girar el aparato")

    # Con gravedad down el tablero está asentado y sin matches: tres gemas
    # de tipo 0 en el suelo pero en columnas alternas (x=0,2,4), separadas
    # por columnas vacías, y dos gemas sueltas encima. Al girar a left, la
    # fila 0 se compacta y los tres tipo 0 quedan pegados: match.
    board = make_board(
        (0, 0, 10, 0), (2, 0, 11, 0), (4, 0, 12, 0),
        (0, 1, 13, 1), (2, 1, 14, 2),
    )
    check_eq("con down ya está asentado", board.settle(DOWN), set())
    check_eq("con down no hay ningún match", board.find_matches(), set())

    moved = board.settle(LEFT)
    check_eq("al girar a left se mueven las que tenían hueco a la izquierda",
             moved, {11, 12, 14})
    check_eq("el giro junta los tres tipo 0 en la fila 0",
             board.find_matches(), {(0, 0), (1, 0), (2, 0)})
    check_eq("y se resuelve como cadena 1 de 3",
             board.resolve_chains(LEFT), [(1, 3)])
    check_eq("tablero final: las dos sueltas compactadas a la izquierda",
             contents(board), {(0, 1): (13, 1), (1, 1): (14, 2)})


# ======================================================================
# 5. Línea nueva en las 4 orientaciones
# ======================================================================

def test_insert_line() -> None:
    section("5. Línea nueva en las 4 orientaciones")

    # DOWN: 6 gemas nuevas en y=0. La id 13 flota en (4,5) a propósito:
    # insert_line hace settle primero (cae a y=0) y luego la desplaza a y=1.
    board = make_board(
        (0, 0, 10, 0), (2, 0, 11, 1), (2, 1, 12, 2), (4, 5, 13, 3),
    )
    result = board.insert_line(DOWN, [0, 1, 2, 3, 4, 0], next_id=100)
    check_eq("down: sin lanes llenas, 0 expulsadas", result.expelled, [])
    check_eq("down: 6 ids nuevos consecutivos en orden de columnas",
             result.new_ids, [100, 101, 102, 103, 104, 105])
    check_eq("down: nuevas en y=0, viejas empujadas una celda hacia arriba",
             contents(board),
             {(0, 0): (100, 0), (1, 0): (101, 1), (2, 0): (102, 2),
              (3, 0): (103, 3), (4, 0): (104, 4), (5, 0): (105, 0),
              (0, 1): (10, 0), (2, 1): (11, 1), (2, 2): (12, 2),
              (4, 1): (13, 3)})

    # UP: 6 nuevas en y=7; las viejas bajan una celda.
    board = make_board((1, 7, 20, 0), (5, 7, 21, 1), (5, 6, 22, 2))
    result = board.insert_line(UP, [4, 3, 2, 1, 0, 4], next_id=200)
    check_eq("up: sin lanes llenas, 0 expulsadas", result.expelled, [])
    check_eq("up: 6 ids nuevos consecutivos", result.new_ids, [200, 201, 202, 203, 204, 205])
    check_eq("up: nuevas en y=7, viejas empujadas una celda hacia abajo",
             contents(board),
             {(0, 7): (200, 4), (1, 7): (201, 3), (2, 7): (202, 2),
              (3, 7): (203, 1), (4, 7): (204, 0), (5, 7): (205, 4),
              (1, 6): (20, 0), (5, 6): (21, 1), (5, 5): (22, 2)})

    # LEFT: 8 nuevas en x=0 (una por fila, y ascendente); viejas a la derecha.
    board = make_board((0, 0, 30, 0), (0, 3, 31, 1), (1, 3, 32, 2))
    result = board.insert_line(LEFT, [0, 1, 2, 3, 4, 0, 1, 2], next_id=300)
    check_eq("left: sin lanes llenas, 0 expulsadas", result.expelled, [])
    check_eq("left: 8 ids nuevos consecutivos en orden de filas",
             result.new_ids, [300, 301, 302, 303, 304, 305, 306, 307])
    check_eq("left: nuevas en x=0, viejas empujadas una celda a la derecha",
             contents(board),
             {(0, 0): (300, 0), (0, 1): (301, 1), (0, 2): (302, 2),
              (0, 3): (303, 3), (0, 4): (304, 4), (0, 5): (305, 0),
              (0, 6): (306, 1), (0, 7): (307, 2),
              (1, 0): (30, 0), (1, 3): (31, 1), (2, 3): (32, 2)})

    # RIGHT: 8 nuevas en x=5; las viejas se desplazan a la izquierda.
    board = make_board((5, 2, 40, 0), (5, 7, 41, 1), (4, 7, 42, 2))
    result = board.insert_line(RIGHT, [2, 1, 0, 4, 3, 2, 1, 0], next_id=400)
    check_eq("right: sin lanes llenas, 0 expulsadas", result.expelled, [])
    check_eq("right: 8 ids nuevos consecutivos",
             result.new_ids, [400, 401, 402, 403, 404, 405, 406, 407])
    check_eq("right: nuevas en x=5, viejas empujadas una celda a la izquierda",
             contents(board),
             {(5, 0): (400, 2), (5, 1): (401, 1), (5, 2): (402, 0),
              (5, 3): (403, 4), (5, 4): (404, 3), (5, 5): (405, 2),
              (5, 6): (406, 1), (5, 7): (407, 0),
              (4, 2): (40, 0), (4, 7): (41, 1), (3, 7): (42, 2)})

    # Justo al límite: una columna con 7 (depth-1) todavía acepta la línea
    # y queda llena sin expulsar a nadie; la siguiente ya expulsaría (caso 6).
    board = make_board(*[(0, y, 10 + y, y % 2) for y in range(7)])
    result = board.insert_line(DOWN, [0, 1, 2, 3, 4, 0], next_id=100)
    check("columna con 7/8: entra entera y no expulsa a nadie",
          len(result.new_ids) == 6 and result.expelled == [])
    check_eq("y la columna 0 queda llena hasta y=7",
             (board.lane_heights(DOWN)[0], board.gem_at((0, 7)).id), (8, 16))


# ======================================================================
# 6. Desborde: la línea siempre entra y la lane llena expulsa una gema
# ======================================================================

def test_overflow_expulsion() -> None:
    section("6. Desborde: expulsión por el borde contrario (nunca muerte)")

    # Vertical (down): columna 2 llena (8/8, ids 10..17), tablero asentado.
    # La línea entra igual y sale exactamente la de arriba del todo, la id
    # 17 en (2,7): el borde CONTRARIO a la gravedad. Ni una más.
    board = make_board(
        *[(2, y, 10 + y, y % 2) for y in range(8)],
        (0, 0, 18, 2), (5, 0, 19, 3),
    )
    result = board.insert_line(DOWN, [0, 1, 2, 3, 4, 0], next_id=100)
    check_eq("vertical: expulsa solo la gema del borde contrario (2,7)",
             result.expelled, [((2, 7), Gem(id=17, type=1))])
    check_eq("vertical: y la línea entra entera, 6 ids nuevos",
             result.new_ids, [100, 101, 102, 103, 104, 105])
    check_eq("vertical: tablero exacto (17 fuera, 10..16 en y=1..7)",
             contents(board),
             {(0, 0): (100, 0), (1, 0): (101, 1), (2, 0): (102, 2),
              (3, 0): (103, 3), (4, 0): (104, 4), (5, 0): (105, 0),
              (0, 1): (18, 2), (5, 1): (19, 3),
              (2, 1): (10, 0), (2, 2): (11, 1), (2, 3): (12, 0),
              (2, 4): (13, 1), (2, 5): (14, 0), (2, 6): (15, 1),
              (2, 7): (16, 0)})
    check_eq("vertical: contabilidad 10 + 6 entradas - 1 expulsada",
             board.gem_count(), 15)

    # Horizontal (left): fila 3 llena (6/6, ids 20..25). Ojo: 6 gemas ya
    # llenan una lane horizontal, aunque en vertical cabrían 8. Sale la
    # id 25 en (5,3) y entran las 8 de la línea.
    board = make_board(
        *[(x, 3, 20 + x, x % 2) for x in range(6)],
        (0, 0, 26, 2), (0, 7, 27, 3),
    )
    result = board.insert_line(LEFT, [0, 1, 2, 3, 4, 0, 1, 2], next_id=100)
    check_eq("horizontal: expulsa solo la gema del borde contrario (5,3)",
             result.expelled, [((5, 3), Gem(id=25, type=1))])
    check_eq("horizontal: y la línea entra entera, 8 ids nuevos",
             result.new_ids, [100, 101, 102, 103, 104, 105, 106, 107])
    check_eq("horizontal: tablero exacto (25 fuera, 20..24 en x=1..5)",
             contents(board),
             {(0, 0): (100, 0), (0, 1): (101, 1), (0, 2): (102, 2),
              (0, 3): (103, 3), (0, 4): (104, 4), (0, 5): (105, 0),
              (0, 6): (106, 1), (0, 7): (107, 2),
              (1, 0): (26, 2), (1, 7): (27, 3),
              (1, 3): (20, 0), (2, 3): (21, 1), (3, 3): (22, 0),
              (4, 3): (23, 1), (5, 3): (24, 0)})
    check_eq("horizontal: contabilidad 8 + 8 entradas - 1 expulsada",
             board.gem_count(), 15)

    # Los otros dos bordes contrarios, para que ninguna dirección quede
    # dada por supuesta. Con up la lane se lee y=7..0, así que la expulsada
    # de una columna llena es la de ABAJO (id 10 en (5,0)), no la de arriba.
    board = make_board(*[(5, y, 10 + y, y % 3) for y in range(8)])
    result = board.insert_line(UP, [0, 1, 2, 3, 4, 0], next_id=100)
    check_eq("up: la expulsada es la de abajo, (5,0), y solo esa",
             result.expelled, [((5, 0), Gem(id=10, type=0))])
    check_eq("up: columna 5 exacta (nueva en y=7, 17..11 empujadas a y=6..0)",
             {pos: v for pos, v in contents(board).items() if pos[0] == 5},
             {(5, 7): (105, 0), (5, 6): (17, 1), (5, 5): (16, 0),
              (5, 4): (15, 2), (5, 3): (14, 1), (5, 2): (13, 0),
              (5, 1): (12, 2), (5, 0): (11, 1)})

    # Con right la lane se lee x=5..0: la expulsada de una fila llena es la
    # de la IZQUIERDA (id 20 en (0,2)).
    board = make_board(
        *[(x, 2, 20 + x, x % 2) for x in range(6)],
        (5, 5, 26, 3),
    )
    result = board.insert_line(RIGHT, [0, 1, 2, 3, 4, 0, 1, 2], next_id=100)
    check_eq("right: la expulsada es la de la izquierda, (0,2), y solo esa",
             result.expelled, [((0, 2), Gem(id=20, type=0))])
    check_eq("right: fila 2 exacta y la testigo empujada a (4,5)",
             ({pos: v for pos, v in contents(board).items() if pos[1] == 2},
              positions_by_id(board)[26]),
             ({(5, 2): (102, 2), (4, 2): (25, 1), (3, 2): (24, 0),
               (2, 2): (23, 1), (1, 2): (22, 0), (0, 2): (21, 1)},
              (4, 5)))

    # El settle va primero también cuando hay expulsión: la columna 2 está
    # llena y la id 30 flota en (4,6); cae a (4,0) y la línea la empuja a
    # (4,1). La expulsión se juzga sobre el tablero ya compactado.
    board = make_board(
        *[(2, y, 10 + y, y % 2) for y in range(8)],
        (4, 6, 30, 4),
    )
    result = board.insert_line(DOWN, [0, 1, 2, 3, 4, 0], next_id=100)
    check_eq("con gema flotando: expulsa la misma id 17, nada más",
             result.expelled, [((2, 7), Gem(id=17, type=1))])
    check_eq("y la flotante cayó y fue empujada a (4,1)",
             positions_by_id(board)[30], (4, 1))
    check_eq("contabilidad: 9 + 6 - 1 = 14 gemas", board.gem_count(), 14)

    # Sin ninguna lane llena no sale nadie, aunque una esté a una de
    # llenarse (la columna 0 con 7/8 queda llena, pero no expulsa).
    board = make_board(
        *[(0, y, 10 + y, y % 2) for y in range(7)],
        (3, 0, 20, 2),
    )
    result = board.insert_line(DOWN, [0, 1, 2, 3, 4, 0], next_id=100)
    check_eq("sin lanes llenas (7/8 lo más alto): 0 expulsadas",
             result.expelled, [])
    check_eq("y la columna 0 queda llena sin perder su gema de arriba",
             (board.lane_heights(DOWN)[0], board.gem_at((0, 7)).id), (8, 16))

    # El guard de Swift, espejado: si types no trae una entrada por lane se
    # devuelve un LineResult vacío y no se muta nada MÁS ALLÁ del settle
    # inicial. Aquí hay hasta una columna llena: ni entra línea ni se
    # expulsa a nadie, pero la id 30 que flotaba sí cae.
    board = make_board(
        *[(2, y, 10 + y, y % 2) for y in range(8)],
        (4, 6, 30, 4),
    )
    result = board.insert_line(DOWN, [0, 1, 2, 3, 4], next_id=100)  # 5, no 6
    check_eq("types corto: LineResult vacío, sin línea ni expulsadas",
             result, LineResult(new_ids=[], expelled=[]))
    check_eq("types corto: solo se aplicó el settle (30 en (4,0), 17 intacta)",
             (positions_by_id(board)[30], positions_by_id(board)[17],
              board.gem_count()),
             ((4, 0), (2, 7), 9))
    settled = board.snapshot()
    result = board.insert_line(DOWN, [0, 1, 2, 3, 4, 0, 1], next_id=100)  # 7
    check("types largo: también vacío y el tablero ya asentado no se toca",
          result == LineResult(new_ids=[], expelled=[])
          and board.snapshot() == settled)


# ======================================================================
# 7. Legalidad de los intercambios
# ======================================================================

def test_swap_legality() -> None:
    section("7. Intercambios: solo perpendiculares a la gravedad")

    board = Board()  # la legalidad es geométrica; el contenido no importa
    a = (2, 3)

    # En el eje de la gravedad: ilegal en las 4, a favor y en contra.
    check("down: ilegal hacia abajo y hacia arriba",
          not board.is_legal_swap(a, (2, 2), DOWN)
          and not board.is_legal_swap(a, (2, 4), DOWN))
    check("up: ilegal hacia arriba y hacia abajo",
          not board.is_legal_swap(a, (2, 4), UP)
          and not board.is_legal_swap(a, (2, 2), UP))
    check("left: ilegal a la izquierda y a la derecha",
          not board.is_legal_swap(a, (1, 3), LEFT)
          and not board.is_legal_swap(a, (3, 3), LEFT))
    check("right: ilegal a la derecha y a la izquierda",
          not board.is_legal_swap(a, (3, 3), RIGHT)
          and not board.is_legal_swap(a, (1, 3), RIGHT))

    # Perpendicular: legal en las 4, en ambos sentidos.
    check("down/up: legal en horizontal",
          all(board.is_legal_swap(a, b, g)
              for g in (DOWN, UP) for b in ((1, 3), (3, 3))))
    check("left/right: legal en vertical",
          all(board.is_legal_swap(a, b, g)
              for g in (LEFT, RIGHT) for b in ((2, 2), (2, 4))))

    # Geometría inválida, sea cual sea la gravedad.
    check("diagonal: ilegal en las 4 gravedades",
          not any(board.is_legal_swap(a, (3, 4), g) for g in CLOCKWISE_ORDER))
    check("a dos celdas: ilegal aunque el eje sea el bueno",
          not board.is_legal_swap(a, (4, 3), DOWN)
          and not board.is_legal_swap(a, (2, 5), LEFT))
    check("la misma celda: ilegal",
          not any(board.is_legal_swap(a, a, g) for g in CLOCKWISE_ORDER))
    check("fuera del tablero: x=6, x=-1, y=8, y=-1",
          not board.is_legal_swap((5, 3), (6, 3), DOWN)
          and not board.is_legal_swap((0, 3), (-1, 3), DOWN)
          and not board.is_legal_swap((2, 7), (2, 8), LEFT)
          and not board.is_legal_swap((2, 0), (2, -1), RIGHT))
    check("en el borde, hacia dentro y perpendicular: legal",
          board.is_legal_swap((5, 7), (4, 7), DOWN)
          and board.is_legal_swap((5, 7), (5, 6), RIGHT))


# ======================================================================
# 8. Intercambio con vacío (+ intercambio que crea match)
# ======================================================================

def test_swap_with_empty() -> None:
    section("8. Intercambio con vacío y caída posterior")

    # Down. Columna 0 con tres gemas, columna 1 con una. Se arrastra la
    # de arriba (id 12, en (0,2)) al vacío (1,2): legal, es perpendicular.
    # Al asentar, cae sobre la id 13 y queda en (1,1).
    board = make_board(
        (0, 0, 10, 0), (0, 1, 11, 1), (0, 2, 12, 2),
        (1, 0, 13, 3),
    )
    check("intercambiar con un vacío perpendicular es legal",
          board.is_legal_swap((0, 2), (1, 2), DOWN))
    board.swap((0, 2), (1, 2))
    check_eq("tras el swap la gema flota en (1,2) y (0,2) queda vacío",
             (positions_by_id(board)[12], board.gem_at((0, 2))), ((1, 2), None))
    moved = board.settle(DOWN)
    check_eq("el settle solo mueve la gema arrastrada", moved, {12})
    check_eq("y cae exactamente sobre la de la columna 1",
             contents(board),
             {(0, 0): (10, 0), (0, 1): (11, 1),
              (1, 0): (13, 3), (1, 1): (12, 2)})

    # El movimiento básico del juego: swap entre dos gemas que crea match.
    # Suelo 0,0,1,0 -> intercambiar (2,0) con (3,0) deja 0,0,0,1.
    board = make_board(
        (0, 0, 10, 0), (1, 0, 11, 0), (2, 0, 12, 1), (3, 0, 13, 0),
        (2, 1, 14, 2),
    )
    check_eq("antes del swap no hay match", board.find_matches(), set())
    board.swap((2, 0), (3, 0))
    board.settle(DOWN)
    check_eq("el swap crea el match del suelo",
             board.find_matches(), {(0, 0), (1, 0), (2, 0)})
    check_eq("se resuelve en una cadena de 3",
             board.resolve_chains(DOWN), [(1, 3)])
    check_eq("la gema que estaba encima (14) cae al suelo de su columna",
             contents(board), {(2, 0): (14, 2), (3, 0): (12, 1)})


# ======================================================================
# 9. Estrés aleatorio con semilla: invariantes tras cada operación,
#    con la economía de corazones de la escena simulada encima
# ======================================================================

def test_stress(operations: int = 800, seed: int = 20261211) -> None:
    section(f"9. Estrés aleatorio: {operations} operaciones legales "
            f"(semilla {seed}) + 10 corazones")

    # La lógica pura no sabe de corazones; esta simulación le pone encima
    # la economía de GameScene.swift, en su mismo orden, solo como olfato
    # de balance: se empieza con 10, cada expulsada cuesta 1 (sin bajar de
    # 0), cada escalón de cadena x2 o más devuelve 1 (tope 10), y la
    # muerte se comprueba DESPUÉS de resolver los matches de la línea, así
    # que una cadena puede rescatarte en el último momento.
    #
    # También se copian de la escena el arranque (4 líneas con down, sin
    # matches ya hechos; no cuentan como líneas jugadas) y los tipos de
    # línea (sin 3 iguales seguidas dentro de la línea misma), porque un
    # bot que parte de tablero vacío y se regala matches de línea daría un
    # balance demasiado optimista: la partida real empieza con la pila a
    # 4 filas completas, y girar pronto ya cuesta.
    #
    # Ojo con el bot, que juega MAL a propósito de ser aleatorio: swaps al
    # azar sin buscar matches, giros al azar en ~3 de cada 10 operaciones
    # (nadie gira tanto) y cero rescates de lanes llenas antes de la línea.
    # Lo que dure es un suelo muy pesimista, no la duración de una partida
    # humana.
    rng = random.Random(seed)
    gravity = DOWN
    next_id = 1
    hearts = 10

    def random_line_types(count: int) -> list[int]:
        types: list[int] = []
        while len(types) < count:
            t = rng.randrange(5)
            if len(types) >= 2 and types[-1] == t and types[-2] == t:
                continue
            types.append(t)
        return types

    def seeded_board() -> Board:
        nonlocal next_id
        while True:
            fresh = Board()
            for _ in range(4):
                result = fresh.insert_line(DOWN, random_line_types(WIDTH), next_id)
                next_id += len(result.new_ids)
            if not fresh.find_matches():
                return fresh

    board = seeded_board()
    expected_count = 4 * WIDTH  # entradas - limpiadas - expulsadas, por su cuenta
    stats = {"líneas": 0, "expulsadas": 0, "swaps": 0, "giros": 0,
             "gemas_limpiadas": 0, "cadena_máxima": 0,
             "escalones_x2_o_más": 0, "corazones_devueltos": 0}
    expelled_per_line: list[int] = []
    finished: list[tuple[int, int]] = []  # (líneas, expulsadas) por partida
    lines_this_game = expelled_this_game = 0
    problem = None

    def resolve() -> None:
        nonlocal expected_count, hearts
        for chain, cleared in board.resolve_chains(gravity):
            expected_count -= cleared
            stats["gemas_limpiadas"] += cleared
            stats["cadena_máxima"] = max(stats["cadena_máxima"], chain)
            if chain >= 2:
                stats["escalones_x2_o_más"] += 1
                before = hearts
                hearts = min(10, hearts + 1)
                # Solo los que de verdad entraron: a 10 el tope se los come.
                stats["corazones_devueltos"] += hearts - before

    def invariant_error(step: int, what: str) -> str | None:
        gems = board.all_gems()
        ids = [gem.id for _, gem in gems]
        if len(ids) != len(set(ids)):
            return f"paso {step} ({what}): ids duplicados"
        if any(not 0 <= gem.type <= 4 for _, gem in gems):
            return f"paso {step} ({what}): tipo fuera de 0..4"
        if len(gems) != expected_count:
            return (f"paso {step} ({what}): el tablero tiene {len(gems)} "
                    f"gemas y la contabilidad dice {expected_count}")
        if not 0 <= len(gems) <= WIDTH * HEIGHT:
            return f"paso {step} ({what}): conteo imposible {len(gems)}"
        if not 0 <= hearts <= 10:
            return f"paso {step} ({what}): corazones fuera de 0..10: {hearts}"
        # Tras cada operación completa el tablero está asentado: en cada
        # lane, desde el borde de la gravedad, primero gemas y luego
        # vacíos. Ninguna gema flotando en contra de la gravedad.
        for lane in lanes(gravity):
            seen_empty = False
            for pos in lane:
                if board.gem_at(pos) is None:
                    seen_empty = True
                elif seen_empty:
                    return (f"paso {step} ({what}): gema flotando en {pos} "
                            f"con gravedad {gravity.name}")
        if board.find_matches():
            return f"paso {step} ({what}): quedaron matches sin resolver"
        return None

    for step in range(1, operations + 1):
        # Con el tablero casi vacío solo tiene sentido meter línea.
        roll = rng.random()
        if expected_count < 6 or roll < 0.35:
            what = "línea"
            board_lanes = lanes(gravity)
            types = random_line_types(len(board_lanes))
            count_before = board.gem_count()
            # El desborde se juzga tras el settle interno; como la
            # operación anterior dejó el tablero asentado, las lanes
            # llenas de ahora son exactamente las que deben expulsar.
            full = {lane[-1] for lane, h in zip(board_lanes,
                                                board.lane_heights(gravity))
                    if h >= len(lane)}
            result = board.insert_line(gravity, types, next_id)
            if result.new_ids != list(range(next_id, next_id + len(types))):
                problem = f"paso {step}: la línea no entró entera o ids no consecutivos"
                break
            if {pos for pos, _ in result.expelled} != full:
                problem = (f"paso {step}: expulsó de "
                           f"{sorted(pos for pos, _ in result.expelled)} y las "
                           f"lanes llenas terminaban en {sorted(full)}")
                break
            if len(result.expelled) != len(full):
                problem = f"paso {step}: más de una expulsada por lane llena"
                break
            on_board = {gem.id for _, gem in board.all_gems()}
            if any(gem.id in on_board for _, gem in result.expelled):
                problem = f"paso {step}: una expulsada sigue en el tablero"
                break
            if board.gem_count() != (count_before + len(result.new_ids)
                                     - len(result.expelled)):
                problem = f"paso {step}: contabilidad de la línea rota"
                break
            next_id += len(result.new_ids)
            expected_count += len(result.new_ids) - len(result.expelled)
            stats["líneas"] += 1
            stats["expulsadas"] += len(result.expelled)
            expelled_per_line.append(len(result.expelled))
            lines_this_game += 1
            expelled_this_game += len(result.expelled)
            # Orden de la escena: cobrar, resolver (las cadenas pueden
            # devolver) y solo entonces mirar si quedan corazones.
            hearts = max(0, hearts - len(result.expelled))
            resolve()
            if hearts <= 0:
                finished.append((lines_this_game, expelled_this_game))
                board, gravity = seeded_board(), DOWN
                expected_count, hearts = 4 * WIDTH, 10
                lines_this_game = expelled_this_game = 0
                what = "línea, fin por corazones y partida nueva"
        elif roll < 0.70:
            what = "swap"
            pos, _ = rng.choice(board.all_gems())
            # Los dos vecinos perpendiculares; al menos uno es siempre legal.
            if gravity.is_vertical:
                candidates = [(pos[0] - 1, pos[1]), (pos[0] + 1, pos[1])]
            else:
                candidates = [(pos[0], pos[1] - 1), (pos[0], pos[1] + 1)]
            legal = [b for b in candidates if board.is_legal_swap(pos, b, gravity)]
            board.swap(pos, rng.choice(legal))
            board.settle(gravity)
            stats["swaps"] += 1
            resolve()
        else:
            what = "giro"
            index = CLOCKWISE_ORDER.index(gravity)
            gravity = CLOCKWISE_ORDER[(index + rng.choice((-1, 1))) % 4]
            board.settle(gravity)
            stats["giros"] += 1
            resolve()

        problem = invariant_error(step, what)
        if problem:
            break

    check("invariantes en cada paso: ids únicos, tipos 0..4, nada flotando, "
          "entradas - limpiadas - expulsadas coherente, sin matches pendientes",
          problem is None, problem or "")
    check("cada línea entró entera y expulsó una por lane llena, ni una más "
          "(comprobado línea a línea dentro del estrés)",
          problem is None and len(expelled_per_line) == stats["líneas"])
    check("el estrés ejercitó líneas, swaps, giros, expulsiones y fines de "
          "partida por corazones de verdad",
          all(stats[k] > 0 for k in ("líneas", "swaps", "giros", "expulsadas"))
          and len(finished) > 0,
          f"estadísticas: {stats}, partidas terminadas: {len(finished)}")
    print("        " + " · ".join(f"{k}: {v}" for k, v in stats.items()))

    if finished:
        game_lines = [n for n, _ in finished]
        game_expelled = [n for _, n in finished]
        with_loss = sum(1 for n in expelled_per_line if n)
        distribution = dict(sorted(Counter(expelled_per_line).items()))
        print(f"        balance (bot aleatorio, juega mal: swaps y giros al azar, "
              f"sin buscar matches ni rescatar lanes):")
        print(f"        · {len(finished)} partidas terminadas por corazones "
              f"(+1 en curso con {lines_this_game} líneas y {hearts} ♥, "
              f"excluida de las medias)")
        print(f"        · duración: {mean(game_lines):.1f} líneas/partida de media, "
              f"mediana {median(game_lines):g}, rango {min(game_lines)}-{max(game_lines)} "
              f"(líneas jugadas tras las 4 de arranque)")
        print(f"        · expulsadas: {mean(game_expelled):.1f}/partida, "
              f"{mean(expelled_per_line):.2f}/línea; {with_loss} de "
              f"{len(expelled_per_line)} líneas ({with_loss / len(expelled_per_line):.0%}) "
              f"costaron al menos un corazón, máx {max(expelled_per_line)} en una línea")
        print(f"        · expulsadas por línea (nº de expulsadas: nº de líneas): "
              f"{distribution}")
        print(f"        · corazones devueltos por cadenas x2+: "
              f"{stats['corazones_devueltos']} efectivos de "
              f"{stats['escalones_x2_o_más']} escalones x2 o más "
              f"(el resto se perdió contra el tope de 10)")


# ======================================================================
# 10. Caso borde DOCUMENTADO: el giro convierte la línea en lane llena
# ======================================================================

def test_rotation_expulsion_edge_case() -> None:
    section("10. Caso borde documentado: girar cuesta corazones, no la partida")

    # La historia completa, porque es la decisión de diseño más importante
    # del prototipo y la descubrieron estas pruebas:
    #
    # Una línea nueva llena SIEMPRE todo el borde de la gravedad (6 gemas
    # en la fila del suelo, u 8 en la columna del borde). Al girar 90°, ese
    # borde pasa a ser una LANE de la nueva orientación, y está llena por
    # definición (6/6 o 8/8). Con la regla vieja («lane llena = fin del
    # juego») la siguiente línea te mataba con el tablero casi vacío:
    # girar, la mecánica estrella, era una trampa.
    #
    # Con la regla actual la línea siempre entra y cada lane llena expulsa
    # su gema del borde contrario, a un corazón cada una (lo cobra la
    # escena). Girar con la pila baja cuesta 1 corazón; con la pila alta,
    # varios. Es una decisión con precio, no una sentencia.

    # Tablero vacío + 1 línea + giro + línea = 1 expulsada, no muerte.
    board = Board()
    result = board.insert_line(DOWN, [0, 1, 2, 3, 4, 0], next_id=1)
    check("una sola línea en tablero vacío: 6 gemas, sin match, sin expulsadas",
          result.new_ids == [1, 2, 3, 4, 5, 6] and result.expelled == []
          and board.gem_count() == 6 and not board.find_matches())
    board.settle(LEFT)  # el jugador gira el aparato
    check_eq("tras girar a left, la fila del suelo es una lane 6/6",
             board.lane_heights(LEFT), [6, 0, 0, 0, 0, 0, 0, 0])
    result = board.insert_line(LEFT, [0, 1, 2, 3, 4, 0, 1, 2], next_id=100)
    check_eq("la siguiente línea entra y expulsa SOLO la id 6 de (5,0): "
             "1 corazón, no la partida",
             result.expelled, [((5, 0), Gem(id=6, type=0))])
    check_eq("tablero exacto: 8 nuevas en x=0 y la fila vieja en x=1..5",
             contents(board),
             {(0, 0): (100, 0), (0, 1): (101, 1), (0, 2): (102, 2),
              (0, 3): (103, 3), (0, 4): (104, 4), (0, 5): (105, 0),
              (0, 6): (106, 1), (0, 7): (107, 2),
              (1, 0): (1, 0), (2, 0): (2, 1), (3, 0): (3, 2),
              (4, 0): (4, 3), (5, 0): (5, 4)})
    check_eq("contabilidad: 6 + 8 - 1 = 13 gemas", board.gem_count(), 13)

    # Simétrico: línea horizontal, giro a down, la columna del borde es la
    # lane llena y sale su gema de arriba.
    board = Board()
    result = board.insert_line(LEFT, [0, 1, 2, 3, 4, 0, 1, 2], next_id=1)
    check("simétrico: una línea horizontal, 8 gemas, sin match",
          len(result.new_ids) == 8 and result.expelled == []
          and board.gem_count() == 8 and not board.find_matches())
    board.settle(DOWN)
    check_eq("tras girar a down, la columna del borde es una lane 8/8",
             board.lane_heights(DOWN), [8, 0, 0, 0, 0, 0])
    result = board.insert_line(DOWN, [0, 1, 2, 3, 4, 0], next_id=100)
    check_eq("la siguiente línea entra y expulsa SOLO la id 8 de (0,7)",
             result.expelled, [((0, 7), Gem(id=8, type=2))])
    check_eq("tablero exacto: 6 nuevas en y=0 y la columna vieja en y=1..7",
             contents(board),
             {(0, 0): (100, 0), (1, 0): (101, 1), (2, 0): (102, 2),
              (3, 0): (103, 3), (4, 0): (104, 4), (5, 0): (105, 0),
              (0, 1): (1, 0), (0, 2): (2, 1), (0, 3): (3, 2),
              (0, 4): (4, 3), (0, 5): (5, 4), (0, 6): (6, 0),
              (0, 7): (7, 1)})

    # El precio escala con la pila, que es lo que se buscaba: 3 filas
    # completas con down (ids 10..15, 20..25, 30..35; tipos (x+2y)%5, sin
    # ningún match), giro a left y línea = 3 lanes llenas = 3 expulsadas,
    # una por fila, en orden de lanes. Girar con la pila alta duele, pero
    # con 10 corazones se puede decidir hacerlo.
    board = make_board(*[
        (x, y, 10 + 10 * y + x, (x + 2 * y) % 5)
        for y in range(3) for x in range(6)
    ])
    check("pila de 3 filas completas, asentada y sin matches",
          board.settle(DOWN) == set() and not board.find_matches())
    board.settle(LEFT)
    check_eq("tras el giro son 3 lanes 6/6",
             board.lane_heights(LEFT), [6, 6, 6, 0, 0, 0, 0, 0])
    result = board.insert_line(LEFT, [0, 1, 2, 3, 4, 0, 1, 2], next_id=100)
    check_eq("la línea expulsa exactamente 3, la del borde contrario de cada fila",
             result.expelled,
             [((5, 0), Gem(id=15, type=0)),
              ((5, 1), Gem(id=25, type=2)),
              ((5, 2), Gem(id=35, type=4))])
    check_eq("tablero exacto: 8 nuevas en x=0 y cada fila vieja en x=1..5",
             contents(board),
             {(0, 0): (100, 0), (0, 1): (101, 1), (0, 2): (102, 2),
              (0, 3): (103, 3), (0, 4): (104, 4), (0, 5): (105, 0),
              (0, 6): (106, 1), (0, 7): (107, 2),
              (1, 0): (10, 0), (2, 0): (11, 1), (3, 0): (12, 2),
              (4, 0): (13, 3), (5, 0): (14, 4),
              (1, 1): (20, 2), (2, 1): (21, 3), (3, 1): (22, 4),
              (4, 1): (23, 0), (5, 1): (24, 1),
              (1, 2): (30, 4), (2, 2): (31, 0), (3, 2): (32, 1),
              (4, 2): (33, 2), (5, 2): (34, 3)})
    check_eq("contabilidad: 18 + 8 - 3 = 23 gemas", board.gem_count(), 23)

    # Y sigue habiendo margen de rescate, ahora para no pagar ni el
    # corazón: la expulsión solo se juzga al entrar la línea, así que entre
    # el giro y la línea el jugador puede sacar una gema de la lane llena
    # con un swap hacia un vacío (aquí, la de (5,0) a la fila 1 con
    # gravedad left; al asentar se pega al borde, en (0,1)).
    board = Board()
    board.insert_line(DOWN, [0, 1, 2, 3, 4, 0], next_id=1)
    board.settle(LEFT)
    board.swap((5, 0), (5, 1))
    board.settle(LEFT)
    check_eq("sacar una gema de la lane llena la deja en 5/6",
             board.lane_heights(LEFT)[:2], [5, 1])
    result = board.insert_line(LEFT, [0, 1, 2, 3, 4, 0, 1, 2], next_id=100)
    check_eq("y entonces la línea entra con 0 expulsadas (rescate limpio)",
             result.expelled, [])
    check_eq("tablero exacto: la rescatada (id 6) empujada a (1,1)",
             contents(board),
             {(0, 0): (100, 0), (0, 1): (101, 1), (0, 2): (102, 2),
              (0, 3): (103, 3), (0, 4): (104, 4), (0, 5): (105, 0),
              (0, 6): (106, 1), (0, 7): (107, 2),
              (1, 0): (1, 0), (2, 0): (2, 1), (3, 0): (3, 2),
              (4, 0): (4, 3), (5, 0): (5, 4), (1, 1): (6, 0)})

# ======================================================================
# 11. Rocas del juey (beta 0.2.0): caen, no se cambian, se rompen
# ======================================================================

def rock_board() -> Board:
    """Pila sencilla: 3 rojas en el suelo de las columnas 0-2 ya serían
    match, así que tipos mezclados; roca id 90 encima de la columna 1."""
    b = make_board((0, 0, 1, 0), (1, 0, 2, 1), (2, 0, 3, 0), (0, 1, 4, 2))
    b.set_gem((1, 1), Gem(id=90, type=-1, is_rock=True))
    return b


def test_rocks() -> None:
    section("11. Rocas: settle en 4 gravedades, líneas, desborde, ruptura")

    # La roca CAE con la gravedad, preservando el orden de su lane.
    for g, expected in ((DOWN, (1, 1)), (UP, (1, 7)), (LEFT, (1, 1)), (RIGHT, (5, 1))):
        b = rock_board()
        b.settle(g)
        check_eq(f"roca cae con gravedad {g.name} (orden de lane intacto)",
                 positions_by_id(b)[90], expected)
    b = rock_board(); b.settle(UP)
    check_eq("hacia arriba la roca, que estaba encima, llega primero al techo",
             (positions_by_id(b)[2], positions_by_id(b)[90]), ((1, 6), (1, 7)))

    # Nunca hace match: ni 3 rocas juntas, ni parte de una racha roja.
    b = Board()
    for i, x in enumerate((0, 1, 2)):
        b.set_gem((x, 0), Gem(id=90 + i, type=-1, is_rock=True))
    check_eq("tres rocas en fila no son match", b.find_matches(), set())
    b = make_board((0, 0, 1, 0), (1, 0, 2, 0), (3, 0, 3, 0))
    b.set_gem((2, 0), Gem(id=90, type=-1, is_rock=True))
    check_eq("la roca rompe la racha roja", b.find_matches(), set())

    # No se intercambia, ni como salida ni como destino; el hueco sí.
    b = rock_board()
    check_eq("swap hacia la roca: bloqueado por roca",
             b.swap_block((0, 1), (1, 1), DOWN), "rock")
    check_eq("swap desde la roca: bloqueado por roca",
             b.swap_block((1, 1), (2, 1), DOWN), "rock")
    check("gema libre con hueco sigue legal", b.can_swap((0, 1), (0, 1), DOWN) is False
          and b.can_swap((2, 0), (3, 0), DOWN))
    check_eq("contra la gravedad manda la geometría, no la roca",
             b.swap_block((1, 0), (1, 1), DOWN), "geometry")

    # add_rocks: encima de la pila, tope, lanes repetidas y llenas.
    b = make_board((0, 0, 1, 0), (0, 1, 2, 1), (1, 0, 3, 2))
    placed = b.add_rocks(DOWN, [0, 1, 1, 5], max_rocks=6, next_id=50)
    check_eq("rocas caen encima de cada pila (lane repetida no duplica)",
             [(p, g.id) for p, g in placed], [((0, 2), 50), ((1, 1), 51), ((5, 0), 52)])
    check_eq("tope de rocas en tablero se respeta",
             len(b.add_rocks(DOWN, [2, 3, 4], max_rocks=4, next_id=60)), 1)
    b = Board()
    for y in range(8):
        b.set_gem((0, y), Gem(id=y + 1, type=y % 5))
    check_eq("lane llena: esa roca no entra",
             b.add_rocks(DOWN, [0], max_rocks=6, next_id=50), [])
    placed = b.add_rocks(LEFT, [3], max_rocks=6, next_id=50)
    check_eq("de lado, la roca cae contra el borde izquierdo",
             [p for p, _ in placed], [(1, 3)])

    # Ruptura por match pegado: ortogonal sí, diagonal no, gemas jamás.
    b = make_board((0, 0, 1, 0), (1, 0, 2, 0), (2, 0, 3, 0))
    b.set_gem((1, 1), Gem(id=90, type=-1, is_rock=True))   # pegada
    b.set_gem((3, 1), Gem(id=91, type=-1, is_rock=True))   # diagonal de (2,0)
    b.set_gem((5, 5), Gem(id=92, type=-1, is_rock=True))   # lejos
    m = b.find_matches()
    check_eq("solo la roca ortogonal al match está en peligro",
             b.rocks_adjacent(m), {(1, 1)})
    broken = b.break_rocks({(1, 1), (0, 0)})
    check_eq("break_rocks rompe la roca y no se come la gema",
             ([g.id for _, g in broken], b.gem_at((0, 0)).id), ([90], 1))
    check_eq("break_all_rocks limpia el resto (poder del Corazón)",
             sorted(g.id for _, g in b.break_all_rocks()), [91, 92])

    # La línea empuja la roca como a una gema pesada...
    b = make_board((0, 0, 1, 0))
    b.set_gem((0, 1), Gem(id=90, type=-1, is_rock=True))
    b.insert_line(DOWN, [1, 2, 3, 4, 1, 2], next_id=10)
    check_eq("la línea empuja la roca en contra de la gravedad",
             positions_by_id(b)[90], (0, 2))
    # ...y si la lane llena la expulsa, sale identificada como roca
    # (la escena no cobra daño por ella).
    b = Board()
    for y in range(7):
        b.set_gem((0, y), Gem(id=y + 1, type=y % 5))
    b.set_gem((0, 7), Gem(id=90, type=-1, is_rock=True))
    r = b.insert_line(DOWN, [1, 2, 3, 4, 1, 2], next_id=10)
    check_eq("roca expulsada por desborde, marcada is_rock",
             [(p, g.id, g.is_rock) for p, g in r.expelled], [((0, 7), 90, True)])
    check_eq("y el tablero queda sin esa roca", b.rock_count(), 0)


# ======================================================================
# 12. Raíces de la guabá: el dedo no, el giro sí
# ======================================================================

def test_roots() -> None:
    section("12. Raíces: swap bloqueado, topes, liberación al girar")

    b = make_board(*[(x, y, y * 6 + x + 1, (x + y) % 5)
                     for y in range(3) for x in range(6)])  # 18 gemas
    b.set_gem((0, 3), Gem(id=90, type=-1, is_rock=True))
    added = b.root_gems([1, 2, 90, 999, 2, 3], max_rooted=8, min_free=8)
    check_eq("enreda gemas de verdad; roca, fantasma y repetida fuera",
             added, [1, 2, 3])
    check_eq("gema enredada no se intercambia",
             b.swap_block((0, 0), (1, 0), DOWN), "roots")
    check("las libres se siguen moviendo", b.can_swap((3, 0), (4, 0), DOWN))

    # Topes: ni más de max_rooted ni dejar menos de min_free libres.
    b.root_gems(list(range(4, 19)), max_rooted=8, min_free=8)
    check_eq("tope de 8 enredadas", len(b.rooted_ids), 8)
    b2 = make_board(*[(x, 0, x + 1, x % 5) for x in range(6)]
                    + [(x, 1, x + 7, (x + 1) % 5) for x in range(4)])  # 10
    b2.root_gems(list(range(1, 11)), max_rooted=8, min_free=8)
    check_eq("con 10 gemas solo enreda 2: siempre quedan 8 libres",
             (len(b2.rooted_ids), b2.playable_gem_count() - len(b2.rooted_ids)), (2, 8))

    # La raíz va CON la gema si cae; no la clava a la celda.
    b = make_board((2, 5, 1, 0), (2, 0, 2, 1))
    b.root_gems([1], max_rooted=8, min_free=0)
    b.settle(DOWN)
    check_eq("la enredada cae con sus raíces puestas",
             (positions_by_id(b)[1], b.is_rooted(1)), ((2, 1), True))

    # Girar suelta TODO, y devuelve qué había (para el efecto).
    had = b.on_gravity_changed()
    check_eq("cambiar la gravedad suelta las raíces",
             (had, b.rooted_ids, b.can_swap((2, 1), (3, 1), DOWN)), ({1}, set(), True))

    # Una enredada SÍ se cobra en un match (las raíces no la protegen),
    # y su id no se queda fantasma en rooted_ids.
    b = make_board((0, 0, 1, 0), (1, 0, 2, 0), (2, 0, 3, 0))
    b.root_gems([2], max_rooted=8, min_free=0)
    b.clear(b.find_matches())
    check_eq("match cobra la enredada y limpia su raíz",
             (b.gem_count(), b.rooted_ids), (0, set()))

    # Expulsada enredada: sale sin dejar raíz fantasma.
    b = Board()
    for y in range(8):
        b.set_gem((0, y), Gem(id=y + 1, type=y % 5))
    b.root_gems([8], max_rooted=8, min_free=0)
    b.insert_line(DOWN, [1, 2, 3, 4, 1, 2], next_id=10)
    check_eq("la expulsada se lleva su raíz con ella", b.rooted_ids, set())


# ======================================================================
# 13. Efectos 0.4.0: todo pega, cadenas, Golpe, multiplicador, planos
# (sustituye la 13 de la 0.2.0: solo pegaba la roja, bonus «4+ del mismo
# color la extra doble» y Gravedad Cargada de botón)
# ======================================================================

def _fx(types, chain=1, gravity=False, tenths=10, lanes_=0, blasts=0):
    return C.MatchEffects.compute(types, lanes_, blasts, chain, gravity, tenths)


def test_combat_effects() -> None:
    section("13. Combate 0.4.0: todo match pega solo")
    check_eq("match de 3 quieto por color: roja 21, azul 9, verde 9, guanín 15, amatista 12",
             [_fx([t] * 3).raw_damage for t in range(5)], [21, 9, 9, 15, 12])
    check_eq("y además lo suyo: escudo 12, cura 9, cargas 3 y 3",
             (_fx([1] * 3).shield, _fx([2] * 3).heal,
              _fx([3] * 3).heart_charge, _fx([4] * 3).gravity_charge),
             (12, 9, 3, 3))
    check_eq("solo el guanín atraviesa el cristal quieto",
             [_fx([t] * 3).packets[0].kind for t in range(5)],
             [C.NORMAL, C.NORMAL, C.NORMAL, C.PIERCING, C.NORMAL])
    check_eq("contra el cristal, 3 quietas: 11/5/5/15/6, nunca cero",
             [C.damage_taken(_fx([t] * 3).packets[0].raw,
                             _fx([t] * 3).packets[0].kind, True) for t in range(5)],
             [11, 5, 5, 15, 6])
    check_eq("Golpe de Gravedad (+4/gema): 33/21/21/27/24, todo de gravedad",
             [(_fx([t] * 3, gravity=True).raw_damage,
               _fx([t] * 3, gravity=True).packets[0].kind) for t in range(5)],
             [(33, C.GRAVITY), (21, C.GRAVITY), (21, C.GRAVITY),
              (27, C.GRAVITY), (24, C.GRAVITY)])
    check_eq("contra el cristal virando (150%): 50/32/32/41/36",
             [C.damage_taken(_fx([t] * 3, gravity=True).raw_damage, C.GRAVITY, True)
              for t in range(5)], [50, 32, 32, 41, 36])
    check_eq("sin bonus viejo: 6 rojas sueltas en el escalón = 42, no 54",
             _fx([0] * 6).raw_damage, 42)
    check_eq("cadena x2 dobla y x3 triplica daño, escudo, cargas y planos",
             [(_fx([0] * 3 + [1] * 3 + [3] * 3, chain=k, lanes_=1).raw_damage,
               _fx([1] * 3, chain=k).shield,
               _fx([3] * 3, chain=k).heart_charge) for k in (1, 2, 3)],
             [(57, 12, 3), (114, 24, 6), (171, 36, 9)])
    check_eq("4 rojas con la lane vacía = 28 + 12 del rayo; 5 = 35 + 36",
             (_fx([0] * 4, lanes_=1).raw_damage, _fx([0] * 5, blasts=1).raw_damage),
             (40, 71))
    check_eq("los mismos virando: 56 y 91, planos de gravedad",
             [(_fx([0] * 4, gravity=True, lanes_=1).raw_damage,
               _fx([0] * 4, gravity=True, lanes_=1).packets[-1].kind),
              (_fx([0] * 5, gravity=True, blasts=1).raw_damage,
               _fx([0] * 5, gravity=True, blasts=1).packets[-1].kind)],
             [(56, C.GRAVITY), (91, C.GRAVITY)])
    check_eq("quieto: el rayo plano es normal (el cristal lo parte), el corazón atraviesa",
             (_fx([0] * 4, lanes_=1).packets[-1].kind,
              _fx([0] * 5, blasts=1).packets[-1].kind), (C.NORMAL, C.HEART))
    check_eq("multiplicador: 33 con x1.5 = 50 (hacia arriba), x2 = 66, x2.5 = 83",
             [_fx([0] * 3, gravity=True, tenths=t).raw_damage for t in (15, 20, 25)],
             [50, 66, 83])
    check_eq("el multiplicador no toca escudo/cura/cargas ni un swap",
             (_fx([1] * 3 + [4] * 3, gravity=True, tenths=25).shield,
              _fx([1] * 3 + [4] * 3, gravity=True, tenths=25).gravity_charge,
              _fx([0] * 3, tenths=25).raw_damage), (12, 3, 21))
    check_eq("un paquete por color y plano, en orden, para los proyectiles",
             [(p.gem_type, p.source, p.raw)
              for p in _fx([4, 0, 0, 0, 3, 3, 3], lanes_=1, blasts=1).packets],
             [(0, C.GEMS, 21), (3, C.GEMS, 15), (4, C.GEMS, 4),
              (None, C.LANE, 12), (None, C.BLAST, 36)])
    check_eq("escalón vacío no inventa daño ni planos",
             _fx([], gravity=True, tenths=25, lanes_=2, blasts=1).raw_damage, 0)


# ======================================================================
# 14. Estado: topes, Corazón automático, multiplicador, cristal, etapas
# (sustituye la 14 de botones: use_heart/use_gravity_power ya no existen)
# ======================================================================

def test_combat_state() -> None:
    section("14. Estado 0.4.0: automáticos, cristal y etapas")

    st = C.CombatState(C.spec(1)); st.player_hp, st.shield = 95, 35
    done = st.apply(_fx([1] * 3 + [2] * 3 + [3] * 6 + [4] * 6, chain=2))
    check_eq("topes: escudo 40, vida 100, amatista 9; el guanín NO tiene tope",
             (st.shield, st.player_hp, st.heart_charge, st.gravity_charge,
              done.shield_gained, done.healed), (40, 100, 12, 9, 5, 5))
    check_eq("lo aplicado trae cada paquete con lo que entró",
             (done.damage_dealt, sum(d.after_crystal for d in done.damage)),
             (144, 144))

    st = C.CombatState(C.spec(1)); st.shield = 10
    check_eq("el escudo absorbe primero (14: 10 escudo + 4 vida)",
             (st.hurt_player(14), st.shield, st.player_hp), ((10, 4), 0, 96))
    check_eq("expulsadas: 4 cada una (eran 6)", st.hurt_player(2 * C.EXPELLED_DAMAGE), (0, 8))
    st.hurt_player(999)
    check_eq("la vida no baja de cero", (st.player_hp, st.player_down), (0, True))

    # Corazón automático: excedente, encadenado y freno al liberar.
    st = C.CombatState(C.spec(1))
    check_eq("sin carga no hay Corazón", st.take_auto_heart(), None)
    st.heart_charge = 14
    e1, e2, e3 = st.take_auto_heart(), st.take_auto_heart(), st.take_auto_heart()
    check_eq("14 cargas = dos Corazones de 38 y 2 de sobra, el tercero no",
             (e1.damage_dealt, e1.charge_remaining, e2.damage_dealt,
              e2.charge_remaining, e3, st.enemy_hp), (38, 8, 38, 2, None, 200 - 76))
    st = C.CombatState(C.spec(3)); st.enemy_hp = 30; st.heart_charge = 12
    e = st.take_auto_heart()
    check_eq("atraviesa el cristal entero y si libera no dispara otro encima",
             (e.damage_dealt, st.enemy_hp, st.take_auto_heart(), st.heart_charge),
             (30, 0, None, 6))

    # Multiplicador de amatista.
    check_eq("pasos: 0-2 cargas x1, 3-5 x1.5, 6-8 x2, 9 x2.5",
             [C.gravity_multiplier_tenths(n) for n in (0, 2, 3, 5, 6, 8, 9, 20)],
             [10, 10, 15, 15, 20, 20, 25, 25])
    st = C.CombatState(C.spec(1)); st.gravity_charge = 2
    cas = st.begin_gravity_cascade(); st.end_gravity_cascade(cas, True)
    check_eq("cargas parciales no se pierden por girar y cobrar",
             (cas.multiplier_tenths, cas.reserved_charge, st.gravity_charge), (10, 0, 2))
    st.gravity_charge = 6
    cas = st.begin_gravity_cascade(); st.end_gravity_cascade(cas, False)
    check_eq("girar en vacío devuelve el multiplicador entero",
             (cas.multiplier_tenths, st.gravity_charge), (20, 6))
    st.gravity_charge = 7
    cas = st.begin_gravity_cascade()
    st.apply(_fx([4] * 3, gravity=True, tenths=cas.multiplier_tenths))
    st.end_gravity_cascade(cas, True)
    check_eq("con 7: x2 gasta 6, queda 1, y la amatista de la cascada carga la siguiente",
             (cas.multiplier_tenths, cas.reserved_charge, st.gravity_charge,
              st.pending_multiplier_tenths), (20, 6, 4, 15))

    # Cristal.
    check_eq("sin cristal todo entra entero",
             [C.damage_taken(21, k, False) for k in (C.NORMAL, C.PIERCING, C.GRAVITY, C.HEART)],
             [21] * 4)
    check_eq("cristal: normal 50% hacia arriba (21->11, 1->1), guanín y Corazón enteros",
             (C.damage_taken(21, C.NORMAL, True), C.damage_taken(1, C.NORMAL, True),
              C.damage_taken(0, C.NORMAL, True), C.damage_taken(15, C.PIERCING, True),
              C.damage_taken(38, C.HEART, True), C.damage_taken(33, C.GRAVITY, True)),
             (11, 1, 0, 15, 38, 50))
    st = C.CombatState(C.spec(3))
    check_eq("3 rojas contra el culebrón: 11 quietas, 50 virando, 75 con x1.5",
             (st.apply(_fx([0] * 3)).damage_dealt,
              st.apply(_fx([0] * 3, gravity=True)).damage_dealt,
              st.apply(_fx([0] * 3, gravity=True, tenths=15)).damage_dealt),
             (11, 50, 75))
    st.enemy_hp = 10
    done = st.apply(_fx([0] * 3, gravity=True))
    check_eq("el golpe que libera: after_crystal 50, bajó 10, ni un punto más",
             (done.damage[0].after_crystal, done.damage_dealt, st.enemy_hp), (50, 10, 0))
    check_eq("etapas del cristal en los bordes exactos de 480",
             [C.crystal_stage(hp, 480) for hp in (480, 361, 360, 241, 240, 121, 120, 1, 0)],
             ["intact", "intact", "cracked", "cracked", "fractured",
              "fractured", "shattering", "shattering", "liberated"])


# ======================================================================
# 15. Niveles, líneas, Mina y progreso (números de la 0.4.0)
# ======================================================================

def test_levels_and_progress() -> None:
    section("15. Los 3 niveles, el ritmo nuevo y el desbloqueo")
    check_eq("tres niveles: HP 200/325/480 porque ahora pega todo",
             [(s.number, s.place, s.enemy_hp) for s in C.LEVELS],
             [(1, "La Vereda Mojada", 200), (2, "Las Raíces de la Ceiba", 325),
              (3, "La Boca de la Cueva", 480)])
    check("juey tira rocas, guabá enreda, culebrón vira y tiene cristal",
          C.spec(1).rocks_per_attack == 2 and C.spec(2).roots_per_attack == 4
          and C.spec(3).boss_turn_interval == 20.0 and C.spec(3).boss_shield
          and not C.spec(1).boss_shield and C.spec(2).boss_turn_interval == 0)
    check_eq("líneas 0.5.0: 5.5/5.0/4.5 (lateral x1.5), ataques intactos 8/10/12",
             ([s.line_interval for s in C.LEVELS],
              [C.line_interval(s.line_interval, False) for s in C.LEVELS],
              [s.attack_damage for s in C.LEVELS],
              [s.attack_interval for s in C.LEVELS], C.LINE_GRACE_SECONDS),
             ([5.5, 5.0, 4.5], [8.25, 7.5, 6.75], [8, 10, 12],
              [12.0, 11.0, 11.0], 3.0))
    check_eq("Mina 0.5.0: 7.0 s al salir, -1 por minuto, suelo 3.0 a los 240 s",
             [C.mina_line_interval(t, True) for t in (0, 60, 120, 180, 240, 600)]
             + [C.mina_line_interval(0, False)],
             [7.0, 6.0, 5.0, 4.0, 3.0, 3.0, 10.5])

    p = C.GameProgress()
    check_eq("de entrada solo el 1", [p.can_play(n) for n in (1, 2, 3)],
             [True, False, False])
    check_eq("liberar el 1 abre el 2 y se puede rejugar el 1",
             (p.liberate(1), p.can_play(1), p.can_play(2), p.can_play(3)),
             (True, True, True, False))
    check_eq("liberar dos veces no da fragmento nuevo", p.liberate(1), False)
    p.liberate(2); p.liberate(3)
    check_eq("los tres fragmentos", (p.all_liberated, p.can_play(3)), (True, True))
    p = C.GameProgress({1, 7, 0, -2})
    check_eq("un guardado raro no desbloquea niveles que no existen",
             (p.liberated, p.can_play(7), p.can_play(0)), ({1}, False, False))


# ======================================================================
# 16. Forma real: rayo de 4/cruce, corazón de 5+, rocas, raíces, solapes
# ======================================================================

def _rock(board, pos, gem_id):
    board.set_gem(pos, Gem(id=gem_id, type=-1, is_rock=True))


def test_match_shapes() -> None:
    section("16. Forma real: 4/cruce = rayo de lane, 5+ = corazón 3x3")
    from board_logic_mirror import BLASTED, HEART_BLAST, LANE_CLEAR, MATCHED, SWEPT

    # 4 horizontal, gravedad abajo: ancla la 2ª (x=1), lane = su columna.
    b = make_board((0, 0, 1, 0), (1, 0, 2, 0), (2, 0, 3, 0), (3, 0, 4, 0),
                   (1, 1, 5, 1), (1, 3, 6, 2), (2, 1, 7, 4))
    _rock(b, (1, 5), 90); _rock(b, (3, 1), 91)   # en la lane / pegada al match
    _rock(b, (2, 3), 92); _rock(b, (5, 5), 93)   # pegada a barrida / lejos
    b.root_gems([5], max_rooted=8, min_free=0)
    step = b.find_match_step(DOWN)
    s = step.specials[0]
    check_eq("4 horizontal: un rayo, ancla (1,0), lane la columna x=1 entera",
             (len(step.specials), s.kind, s.anchor, s.affected, s.longest_run),
             (1, LANE_CLEAR, (1, 0), frozenset((1, y) for y in range(8)), 4))
    check_eq("cobra el match y lo barrido una vez; lo de fuera ni se toca",
             [(c.pos, c.source) for c in step.cleared],
             [((0, 0), MATCHED), ((1, 0), MATCHED), ((2, 0), MATCHED),
              ((3, 0), MATCHED), ((1, 1), SWEPT), ((1, 3), SWEPT)])
    check_eq("rocas: la de la lane y la pegada al match; la de la barrida, no",
             [p for p, _ in step.rocks_broken], [(3, 1), (1, 5)])
    b.apply_match_step(step)
    check_eq("aplicar limpia gemas, rocas y la raíz de la enredada cobrada",
             (sorted(contents(b)), b.rooted_ids), ([(2, 1), (2, 3), (5, 5)], set()))

    # 4 vertical con gravedad abajo: la lane es la suya.
    b = make_board((2, 1, 1, 0), (2, 2, 2, 0), (2, 3, 3, 0), (2, 4, 4, 0),
                   (2, 0, 5, 1), (2, 6, 6, 2), (3, 2, 7, 4))
    step = b.find_match_step(DOWN)
    check_eq("4 vertical: ancla (2,2), barre su propia columna arriba y abajo",
             (step.specials[0].anchor, [c.pos for c in step.cleared]),
             ((2, 2), [(2, 0), (2, 1), (2, 2), (2, 3), (2, 4), (2, 6)]))

    # La misma racha con gravedad lateral: la lane es la FILA.
    b = make_board((0, 0, 1, 0), (1, 0, 2, 0), (2, 0, 3, 0), (3, 0, 4, 0),
                   (5, 0, 5, 1), (1, 1, 6, 2))
    step = b.find_match_step(LEFT)
    check_eq("gravedad lateral: el rayo va por la fila, en dirección de la gravedad",
             (step.specials[0].affected, [c.pos for c in step.cleared]),
             (frozenset((x, 0) for x in range(6)),
              [(0, 0), (1, 0), (2, 0), (3, 0), (5, 0)]))

    # T de 3+3 y L de 3+3: rayo por el cruce. 4+3: un solo rayo.
    b = make_board((0, 0, 1, 0), (1, 0, 2, 0), (2, 0, 3, 0),
                   (1, 1, 4, 0), (1, 2, 5, 0), (1, 4, 6, 1))
    step = b.find_match_step(DOWN)
    check_eq("T de 3+3: rayo con ancla en el cruce, no un match de 5",
             [(s.kind, s.anchor, s.is_intersection, s.longest_run)
              for s in step.specials], [(LANE_CLEAR, (1, 0), True, 3)])
    b = make_board((0, 0, 1, 0), (1, 0, 2, 0), (2, 0, 3, 0),
                   (0, 1, 4, 0), (0, 2, 5, 0))
    check_eq("L de 3+3: ancla la esquina",
             [(s.kind, s.anchor) for s in b.find_match_step(DOWN).specials],
             [(LANE_CLEAR, (0, 0))])
    b = make_board((0, 0, 1, 0), (1, 0, 2, 0), (2, 0, 3, 0), (3, 0, 4, 0),
                   (1, 1, 5, 0), (1, 2, 6, 0))
    check_eq("4+3 en T: UNA figura, UN rayo",
             [(s.kind, s.anchor, s.longest_run)
              for s in b.find_match_step(DOWN).specials], [(LANE_CLEAR, (1, 0), 4)])
    b = make_board((0, 0, 1, 0), (1, 0, 2, 0), (2, 0, 3, 0),
                   (0, 7, 4, 0), (1, 7, 5, 0), (2, 7, 6, 0))
    step = b.find_match_step(DOWN)
    check_eq("dos matches de 3 rojas separados: sin especial ni bonus viejo",
             (step.specials, len(step.cleared)), ((), 6))

    # 5: corazón 3x3 alrededor del centro, rocas del área incluidas.
    b = make_board((0, 2, 1, 0), (1, 2, 2, 0), (2, 2, 3, 0), (3, 2, 4, 0),
                   (4, 2, 5, 0), (2, 3, 6, 1), (3, 1, 7, 2), (5, 2, 8, 4))
    _rock(b, (1, 3), 90); _rock(b, (5, 5), 91)
    step = b.find_match_step(DOWN)
    s = step.specials[0]
    check_eq("5 en línea: corazón solo, ancla el centro, área 3x3",
             (s.kind, s.anchor, len(s.affected)), (HEART_BLAST, (2, 2), 9))
    check_eq("explotadas las del área, la de fuera se queda, roca del área rota",
             ([(c.pos, c.source) for c in step.cleared if c.source == BLASTED],
              [p for p, _ in step.rocks_broken]),
             ([((3, 1), BLASTED), ((2, 3), BLASTED)], [(1, 3)]))
    b = make_board(*[(x, 3, x + 1, 0) for x in range(5)],
                   (2, 1, 6, 0), (2, 2, 7, 0), (2, 4, 8, 0), (2, 5, 9, 0))
    check_eq("cruz de 5+5: una sola explosión, en el cruce",
             [(s.kind, s.anchor) for s in b.find_match_step(DOWN).specials],
             [(HEART_BLAST, (2, 3))])
    b = make_board(*[(x, 0, x + 1, 0) for x in range(6)])
    step = b.find_match_step(DOWN)
    check_eq("6 en línea en el borde: ancla la 3ª y el 3x3 se recorta al tablero",
             (step.specials[0].anchor, len(step.specials[0].affected)), ((2, 0), 6))

    # Figuras separadas a la vez, solapes sin doble cobro, cero recursión.
    b = make_board((0, 0, 1, 0), (1, 0, 2, 0), (2, 0, 3, 0), (3, 0, 4, 0),
                   (2, 7, 5, 1), (3, 7, 6, 1), (4, 7, 7, 1), (5, 7, 8, 1))
    step = b.find_match_step(DOWN)
    check_eq("dos rayos en el mismo escalón; la lane que cruza el otro match no lo recobra",
             (len(step.specials), len(step.cleared),
              len({c.pos for c in step.cleared})), (2, 8, 8))
    b = make_board(*[(x, 2, x + 1, 0) for x in range(5)],
                   (0, 6, 6, 1), (1, 6, 7, 1), (2, 6, 8, 1), (3, 6, 9, 1),
                   (1, 3, 10, 2))
    step = b.find_match_step(DOWN)
    check_eq("gema en el 3x3 y en la lane a la vez: una vez, como explotada",
             [(c.pos, c.source) for c in step.cleared if c.pos == (1, 3)],
             [((1, 3), BLASTED)])
    b = make_board((0, 0, 1, 0), (1, 0, 2, 0), (2, 0, 3, 0), (3, 0, 4, 0),
                   (1, 1, 5, 2), (1, 3, 6, 2), (1, 5, 7, 2), (1, 7, 8, 2))
    check_eq("cuatro verdes barridas no disparan un rayo propio: cero recursión",
             len(b.find_match_step(DOWN).specials), 1)
    check_eq("find_match_step no muta el tablero",
             (b.snapshot(), b.find_match_step(DOWN) and b.snapshot()),
             (b.snapshot(), b.snapshot()))


# ======================================================================
# 17. Hint: swap legal que cobra, con hueco, bloqueos y sin salidas
# ======================================================================

def test_hint() -> None:
    section("17. Hint puro y determinista")
    b = make_board((0, 0, 1, 0), (1, 0, 2, 0), (2, 0, 3, 1), (3, 0, 4, 0))
    h = b.find_hint(DOWN)
    check_eq("el swap que hace el match, en el eje perpendicular",
             (h.a, h.b, h.matched_count, h.special_count), ((2, 0), (3, 0), 3, 0))
    check_eq("determinista y sin mutar", (b.find_hint(DOWN), len(contents(b))), (h, 4))

    b = make_board((0, 0, 1, 0), (1, 0, 2, 0), (3, 1, 3, 0), (3, 0, 4, 1))
    h = b.find_hint(DOWN)
    check_eq("swap con hueco: la gema cae y cobra (la caída va en la simulación)",
             (h.a, h.b, h.matched_count), ((2, 1), (3, 1), 3))

    b = make_board((1, 0, 1, 0), (1, 1, 2, 0), (1, 2, 3, 1), (1, 3, 4, 0),
                   (2, 2, 5, 0))
    h = b.find_hint(DOWN)
    check_eq("si hay un 4, el hint lo enseña antes que un 3",
             (h.a, h.b, h.matched_count, h.special_count), ((1, 2), (2, 2), 4, 1))

    b = make_board((0, 0, 1, 0), (1, 0, 2, 0), (2, 0, 3, 1), (3, 0, 4, 0))
    b.root_gems([4], max_rooted=8, min_free=0)
    check_eq("enredada en raíces: ese swap no existe para el hint",
             b.find_hint(DOWN), None)
    b = make_board((0, 0, 1, 0), (1, 0, 2, 0), (3, 0, 4, 0))
    _rock(b, (2, 0), 90)
    check_eq("roca en medio: tampoco", b.find_hint(DOWN), None)

    b = make_board((0, 0, 1, 0), (0, 1, 2, 0), (0, 2, 3, 1), (0, 3, 4, 0))
    h = b.find_hint(LEFT)
    check_eq("gravedad lateral: el eje legal es el vertical",
             (h.a, h.b, h.matched_count), ((0, 2), (0, 3), 3))
    h = b.find_hint(DOWN)
    check_eq("y boca abajo el hint cambia: sacar la azul de lado deja caer las rojas",
             (h.a, h.b, h.matched_count), ((0, 2), (1, 2), 3))
    b = make_board((0, 0, 1, 0), (2, 0, 2, 1), (4, 0, 3, 2), (1, 3, 4, 3))
    check_eq("sin swaps que cobren: None, no una insinuación falsa",
             b.find_hint(DOWN), None)
    b = make_board((0, 0, 1, 0), (1, 0, 2, 0), (2, 0, 3, 0))
    check_eq("con un match ya en el tablero: se resuelve, no se insinúa",
             b.find_hint(DOWN), None)


# ======================================================================
# 18. El bucle entero en pequeño: cascada, Corazón al cerrar, fin seguro
# ======================================================================

def test_auto_loop() -> None:
    section("18. Cascada + Corazón automático: orden y terminación")
    # Match dorado en cadena que llena el Corazón, roca y raíz en escena:
    # el Corazón sale DESPUÉS de la cascada y limpia el tablero.
    b = make_board((0, 0, 1, 3), (1, 0, 2, 3), (2, 0, 3, 3),
                   (4, 0, 4, 1), (5, 0, 5, 2))
    _rock(b, (5, 1), 90)
    b.root_gems([4], max_rooted=8, min_free=0)
    st = C.CombatState(C.spec(1)); st.heart_charge = 4
    step = b.find_match_step(DOWN)
    st.apply(C.MatchEffects.compute_step(step, 1, False))
    b.apply_match_step(step); b.settle(DOWN)
    check_eq("la cascada cobra primero: 15 de guanín y la carga a 7",
             (st.enemy_hp, st.heart_charge, b.find_match_step(DOWN).is_empty),
             (185, 7, True))
    events = []
    while (e := st.take_auto_heart()) is not None:
        events.append(e)
        b.break_all_rocks(); b.release_all_roots(); b.settle(DOWN)
        assert len(events) < 10, "el bucle del Corazón no termina"
    check_eq("al cerrar: un Corazón de 38, rocas y raíces fuera, y se acabó",
             (len(events), events[0].damage_dealt, st.enemy_hp, st.heart_charge,
              b.rock_count(), b.rooted_ids), (1, 38, 147, 1, 0, set()))



# ======================================================================
# 19. 0.5.0: Hard, estrellas, diario, misterio y gracia
# ======================================================================

def test_050() -> None:
    section("19. 0.5.0: Hard, estrellas, diario y menos texto")
    from board_logic_mirror import Board, Gravity as _G
    # Hard por nivel: números exactos del Swift.
    h1, h2, h3 = C.hard_spec(1), C.hard_spec(2), C.hard_spec(3)
    check_eq("Hard: HP 500/800/1100, líneas 4.5/4.0/3.5, viraje 15 s solo el 3",
             [(h.enemy_hp, h.line_interval, h.boss_turn_interval) for h in (h1, h2, h3)],
             [(500, 4.5, 0), (800, 4.0, 0), (1100, 3.5, 15.0)])
    check_eq("Hard: ataques +2 y 1.5 s antes, más rocas/raíces, gracia 2.5",
             [(h.attack_damage, h.attack_interval, h.rocks_per_attack,
               h.roots_per_attack, h.grace_seconds) for h in (h1, h2, h3)],
             [(10, 10.5, 3, 2, 2.5), (12, 9.5, 1, 6, 2.5), (14, 9.5, 1, 2, 2.5)])
    check_eq("Hard: mismo fragmento, mismo misterio, dificultad marcada",
             [(h.difficulty, h.mystery_line, h.freed_line == C.spec(h.number).freed_line)
              for h in (h1, h2, h3)],
             [("hard", "Algo brilla bajo el agua.", True),
              ("hard", "Las raíces se mueven solas.", True),
              ("hard", "Algo respira dentro de la cueva.", True)])
    check("Hard de nivel que no existe: None", C.hard_spec(7) is None)

    # Desbloqueo: Hard SOLO tras completar ESE nivel en Normal.
    p = C.GameProgress()
    check_eq("sin liberar nada: ningún Hard",
             [p.can_play_hard(n) for n in (1, 2, 3)], [False, False, False])
    p.liberate(1)
    check_eq("liberar el 1 abre su Hard, no el del 2",
             (p.can_play_hard(1), p.can_play_hard(2), p.liberate_hard(1),
              p.is_hard_liberated(1), p.liberate_hard(1)),
             (True, False, True, True, False))
    check_eq("Hard no da fragmento Normal nuevo ni abre el nivel 2",
             (p.is_liberated(2), p.can_play(2)), (False, True))

    # Estrellas: vida + tiempo, por dificultad, y el mejor manda.
    check_eq("estrellas Normal: 3 con vida y tiempo, 2 a medias, 1 por ganar",
             [C.stars_for(hp, t, 1, False) for hp, t in
              ((80, 55), (80, 80), (50, 90), (10, 200), (100, 69))],
             [3, 2, 2, 1, 3])
    check_eq("estrellas Hard: objetivo 120/150/180 s, no el de Normal",
             [C.stars_for(80, 110, 1, True), C.stars_for(80, 160, 1, False),
              C.stars_for(80, 200, 3, True)],
             [3, 1, 3])
    p.record_stars(1, False, 2); p.record_stars(1, False, 1)
    check_eq("guardar estrellas: el mejor se queda, por dificultad",
             (p.stars_for(1, False), p.stars_for(1, True)),
             (2, 0))

    # Diario: rotación por fecha, sin servidor, determinista.
    d1 = C.DailyChallenge.for_date(345, 11)   # 11 dic 2026
    d2 = C.DailyChallenge.for_date(345, 11)
    check_eq("mismo día, mismo reto; nivel rota 1-2-3, regla por día del mes",
             (d1, d2, C.DailyChallenge.for_date(1, 3).level,
              C.DailyChallenge.for_date(2, 3).level,
              C.DailyChallenge.for_date(3, 3).level,
              C.DailyChallenge.for_date(10, 3).rule,
              C.DailyChallenge.for_date(10, 1).rule,
              C.DailyChallenge.for_date(10, 2).rule),
             (d1, d1, 1, 2, 3, "rapid_lines", "double_gravity", "slow_attacks"))
    check_eq("diario líneas rapidísimas: intervalo x0.65, resto intacto",
             (C.DailyChallenge(1, "rapid_lines").modified_spec().line_interval,
              C.DailyChallenge(1, "rapid_lines").modified_spec().enemy_hp),
             (5.5 * 0.65, 200))
    check_eq("diario ataques lentos: intervalo x1.5",
             C.DailyChallenge(2, "slow_attacks").modified_spec().attack_interval,
             11.0 * 1.5)
    check_eq("diario Golpes x2: el spec no cambia, el x2 lo pone la escena",
             C.DailyChallenge(1, "double_gravity").modified_spec(),
             C.spec(1))

    # Menos texto: una sola línea de misterio por nivel, sin párrafos.
    check_eq("cada nivel: UNA línea de misterio, corta y sin spoilers",
             [len(s.tutorial) for s in C.LEVELS], [1, 1, 1])
    check_eq("misterios 0.5.0",
             [s.mystery_line for s in C.LEVELS],
             ["Algo brilla bajo el agua.", "Las raíces se mueven solas.",
              "Algo respira dentro de la cueva."])

    # Sin Caos (decisión de William, 0.5.0): arriba/abajo con gravedad
    # abajo sigue siendo ilegal en todas partes, también en la Mina.
    b = Board()
    check_eq("arriba/abajo con gravedad abajo es ilegal, siempre",
             (b.is_legal_swap((2, 2), (2, 3), _G.DOWN),
              b.is_legal_swap((2, 2), (2, 1), _G.DOWN)), (False, False))
    check_eq("el Bestiario se llena solo al liberar",
             (C.GameProgress().bestiary_unlocked(1),
              C.GameProgress({1}).bestiary_unlocked(1)), (False, True))
    check_eq("gracia Normal 3.0, Hard 2.5, giro fluido 0.42 s",
             (C.LINE_GRACE_SECONDS, C.HARD_LINE_GRACE_SECONDS,
              C.TURN_TRANSITION_SECONDS), (3.0, 2.5, 0.42))


def main() -> int:
    print("Borikén — pruebas de la lógica pura (BoardLogic + CombatLogic)")
    test_fundamentals()
    test_settle()
    test_matches()
    test_chain()
    test_rotation_match()
    test_insert_line()
    test_overflow_expulsion()
    test_swap_legality()
    test_swap_with_empty()
    test_stress()
    test_rotation_expulsion_edge_case()
    test_rocks()
    test_roots()
    test_combat_effects()
    test_combat_state()
    test_levels_and_progress()
    test_match_shapes()
    test_hint()
    test_auto_loop()
    test_050()

    print(f"\n{'=' * 70}")
    if _failed:
        print(f"RESULTADO: {_passed} pasan, {_failed} FALLAN de {_passed + _failed} casos")
        for name in _failures:
            print(f"  - {name}")
        return 1
    print(f"RESULTADO: {_passed}/{_passed} casos pasan")
    return 0


if __name__ == "__main__":
    sys.exit(main())
