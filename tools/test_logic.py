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
        if any(not 0 <= gem.type <= 5 for _, gem in gems):
            return f"paso {step} ({what}): tipo fuera de 0..5"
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

    check("invariantes en cada paso: ids únicos, tipos 0..5, nada flotando, "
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
    # 0.6.0: el AZUL ya no da escudo; la VERDE da 1 escudo por cada 3
    # verdes y 1 carga de Corazón por cada 3, y YA NO CURA (heal = 0).
    check_eq("y además lo suyo: azul 0 escudo, verde 1 escudo + 1 carga, sin cura",
             (_fx([1] * 3).shield, _fx([2] * 3).shield, _fx([2] * 3).heal,
              _fx([2] * 3).heart_charge, _fx([3] * 3).heart_charge,
              _fx([4] * 3).gravity_charge),
             (0, 1, 0, 1, 3, 3))
    check_eq("1 o 2 verdes sueltas no dan escudo ni carga; 6 verdes dan 2",
             (_fx([2, 2]).shield, _fx([2, 2]).heart_charge,
              _fx([2] * 6).shield, _fx([2] * 6).heart_charge), (0, 0, 2, 2))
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
    check_eq("cadena x2 dobla y x3 triplica daño, escudo verde, cargas y planos",
             [(_fx([0] * 3 + [2] * 3 + [3] * 3, chain=k, lanes_=1).raw_damage,
               _fx([2] * 3, chain=k).shield,
               _fx([3] * 3, chain=k).heart_charge) for k in (1, 2, 3)],
             [(57, 1, 3), (114, 2, 6), (171, 3, 9)])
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
             (_fx([2] * 3 + [4] * 3, gravity=True, tenths=25).shield,
              _fx([2] * 3 + [4] * 3, gravity=True, tenths=25).gravity_charge,
              _fx([0] * 3, tenths=25).raw_damage), (1, 3, 21))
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

    # 0.6.0, CORAZONES: 10 de vida, escudo con tope 5. Verde en cadena x2:
    # escudo (3*2)//3 = 2 (de 4 a 5, solo entra 1); carga Corazón guanín
    # 6*2 = 12 + verde (3*2)//3 = 2 -> 14; amatista 6*2 = 12 -> tope 9;
    # la verde NO cura: la vida se queda en 9.
    st = C.CombatState(C.spec(1)); st.player_hp, st.shield = 9, 4
    done = st.apply(_fx([1] * 3 + [2] * 3 + [3] * 6 + [4] * 6, chain=2))
    check_eq("topes 0.6.0: escudo 5, corazones 10, amatista 9; el guanín NO tiene tope",
             (st.shield, st.player_hp, st.heart_charge, st.gravity_charge,
              done.shield_gained, done.healed), (5, 9, 14, 9, 1, 0))
    check_eq("lo aplicado trae cada paquete con lo que entró",
             (done.damage_dealt, sum(d.after_crystal for d in done.damage)),
             (144, 144))

    st = C.CombatState(C.spec(1)); st.shield = 3
    check_eq("el escudo absorbe primero (4 corazones: 3 escudo + 1 vida)",
             (st.hurt_player(4), st.shield, st.player_hp), ((3, 1), 0, 9))
    check_eq("expulsadas: 1 corazón cada una", st.hurt_player(2 * C.EXPELLED_DAMAGE), (0, 2))
    st.hurt_player(999)
    check_eq("la vida no baja de cero", (st.player_hp, st.player_down), (0, True))

    # Corazón automático: excedente, encadenado y freno al liberar.
    st = C.CombatState(C.spec(1))
    check_eq("sin carga no hay Corazón", st.take_auto_heart(), None)
    st.heart_charge = 14
    e1, e2, e3 = st.take_auto_heart(), st.take_auto_heart(), st.take_auto_heart()
    check_eq("14 cargas = dos Corazones de 38 y 2 de sobra, el tercero no",
             (e1.damage_dealt, e1.charge_remaining, e2.damage_dealt,
              e2.charge_remaining, e3, st.enemy_hp), (38, 8, 38, 2, None, 240 - 76))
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
    check_eq("etapas del cristal en los bordes exactos de 340 (HP 0.6.0 del culebrón)",
             [C.crystal_stage(hp, 340) for hp in (340, 256, 255, 171, 170, 86, 85, 1, 0)],
             ["intact", "intact", "cracked", "cracked", "fractured",
              "fractured", "shattering", "shattering", "liberated"])


# ======================================================================
# 15. Niveles, líneas, Mina y progreso (números de la 0.4.0)
# ======================================================================

def test_levels_and_progress() -> None:
    section("15. Los 3 niveles, el ritmo nuevo y el desbloqueo")
    # 0.6.0: CINCO jefes; el ataque es 1 corazón en todos (Hard ataca
    # más seguido, no más fuerte) y las líneas son 4.5/4.0/3.5/3.5/3.5.
    check_eq("cinco niveles: HP 240/325/410/395/310 (0.7.2, x1.2)",
             [(s.number, s.place, s.enemy_hp) for s in C.LEVELS],
             [(1, "La Vereda Mojada", 240), (2, "Las Raíces de la Ceiba", 325),
              (3, "La Boca de la Cueva", 410), (4, "El Árbol Hueco", 395),
              (5, "La Charca Escondida", 310)])
    check("juey tira rocas, guabá enreda, culebrón vira y tiene cristal, "
          "múcaro apaga la luz cada 25 s (4 s), sapo embarra 3 cada 20 s",
          C.spec(1).rocks_per_attack == 2 and C.spec(2).roots_per_attack == 4
          and C.spec(3).boss_turn_interval == 20.0 and C.spec(3).boss_shield
          and not C.spec(1).boss_shield and C.spec(2).boss_turn_interval == 0
          and C.spec(4).trick.kind == "darkness" and C.spec(4).trick.interval == 25.0
          and C.spec(4).trick.duration == 4.0
          and C.spec(5).trick.kind == "mud" and C.spec(5).trick.interval == 20.0
          and C.spec(5).trick.count == 3)
    check_eq("líneas 0.6.0: 4.5/4.0/3.5/3.5/3.5 (lateral x1.5), ataques 1 corazón",
             ([s.line_interval for s in C.LEVELS],
              [C.line_interval(s.line_interval, False) for s in C.LEVELS],
              [s.attack_damage for s in C.LEVELS],
              [s.attack_interval for s in C.LEVELS], C.LINE_GRACE_SECONDS),
             ([4.5, 4.0, 3.5, 3.5, 3.5], [6.75, 6.0, 5.25, 5.25, 5.25],
              [1, 1, 1, 1, 1], [12.0, 11.0, 11.0, 10.0, 10.0], 3.0))
    check_eq("Mina 0.6.0: 6.0 s al salir, -1 por minuto, suelo 3.0 a los 180 s",
             [C.mina_line_interval(t, True) for t in (0, 60, 120, 180, 240, 600)]
             + [C.mina_line_interval(0, False)],
             [6.0, 5.0, 4.0, 3.0, 3.0, 3.0, 9.0])

    # 0.7.0, UN SOLO CAMINO: los jefes NO se juegan por camino directo:
    # el jefe 1 exige sus 10 spawns (nodos 1-10); de entrada ningún jefe
    # es jugable, solo el nodo 1. `liberate(nivel)` marca su nodo jefe.
    p = C.GameProgress()
    check_eq("de entrada ningún jefe es jugable (exigen sus 10 spawns); solo el nodo 1",
             ([p.can_play(n) for n in (1, 2, 3, 4, 5)], p.can_play_node(1)),
             ([False] * 5, True))
    check_eq("liberar al Juey abre su rejuego y el tramo 2, no al jefe 2",
             (p.liberate(1), p.can_play(1), p.can_play(2), p.can_play_node(12)),
             (True, True, False, True))
    check_eq("liberar dos veces no da fragmento nuevo", p.liberate(1), False)
    p.liberate(2); p.liberate(3)
    check_eq("con 3 de 5 no está todo liberado", (p.all_liberated, p.can_play(3)), (False, True))
    p.liberate(4); p.liberate(5)
    check_eq("los cinco fragmentos", (p.all_liberated, p.can_play(5)), (True, True))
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
             (225, 7, True))
    events = []
    while (e := st.take_auto_heart()) is not None:
        events.append(e)
        b.break_all_rocks(); b.release_all_roots(); b.settle(DOWN)
        assert len(events) < 10, "el bucle del Corazón no termina"
    check_eq("al cerrar: un Corazón de 38, rocas y raíces fuera, y se acabó",
             (len(events), events[0].damage_dealt, st.enemy_hp, st.heart_charge,
              b.rock_count(), b.rooted_ids), (1, 38, 187, 1, 0, set()))



# ======================================================================
# 19. 0.5.0: Hard, estrellas, diario, misterio y gracia
# ======================================================================

def test_050() -> None:
    # 0.6.0: esta sección era la de la 0.5.0 (3 jefes, 100 de vida, verde
    # que curaba, diario por jefe). Todos sus números cambiaron por
    # decisión de la 0.6.0, así que se reescribe entera: 5 jefes, 10
    # corazones, diario por spawn. Lo que NO cambió (Hard solo tras su
    # Normal, diario determinista) se vuelve a comprobar con los números
    # nuevos. En la 0.7.0 las estrellas se acabaron: aquí se comprueban
    # los CHECKS que las sustituyen (y Caos vive en la §21).
    section("19. 0.6.0: Hard x5, diario por spawn, checks (0.7.0)")
    from board_logic_mirror import Board, Gravity as _G
    h1, h2, h3, h4, h5 = (C.hard_spec(n) for n in (1, 2, 3, 4, 5))
    check_eq("Hard: HP 600/505/625/480/420 (0.7.2, x1.2), líneas 3.5/3.0/2.5/3.0/2.5, viraje 15 s solo el 3",
             [(h.enemy_hp, h.line_interval, h.boss_turn_interval) for h in (h1, h2, h3, h4, h5)],
             [(600, 3.5, 0), (505, 3.0, 0), (625, 2.5, 15.0), (480, 3.0, 0), (420, 2.5, 0)])
    check_eq("Hard: ataques 1 corazón pero 1.5 s antes, más rocas/raíces, gracia 2.5",
             [(h.attack_damage, h.attack_interval, h.rocks_per_attack,
               h.roots_per_attack, h.grace_seconds) for h in (h1, h2, h3, h4, h5)],
             [(1, 10.5, 3, 2, 2.5), (1, 9.5, 1, 6, 2.5), (1, 9.5, 1, 2, 2.5),
              (1, 8.5, 1, 2, 2.5), (1, 8.5, 1, 2, 2.5)])
    check_eq("Hard: truco más seguido (oscuridad 18 s, lodo 14 s)",
             [(h4.trick.kind, h4.trick.interval), (h5.trick.kind, h5.trick.interval)],
             [("darkness", 18.0), ("mud", 14.0)])
    check_eq("Hard: mismo fragmento, mismo misterio, dificultad marcada",
             [(h.difficulty, h.mystery_line, h.freed_line == C.spec(h.number).freed_line)
              for h in (h1, h2, h3, h4, h5)],
             [("hard", "Algo brilla bajo el agua.", True),
              ("hard", "Las raíces se mueven solas.", True),
              ("hard", "Algo respira dentro de la cueva.", True),
              ("hard", "Algo parpadea en la oscuridad.", True),
              ("hard", "Algo se mueve bajo el lodo.", True)])
    check("Hard de nivel que no existe: None", C.hard_spec(7) is None)

    # Desbloqueo: Hard SOLO tras completar ESE nivel en Normal.
    p = C.GameProgress()
    check_eq("sin liberar nada: ningún Hard",
             [p.can_play_hard(n) for n in (1, 2, 3, 4, 5)], [False] * 5)
    p.liberate(1)
    check_eq("liberar el 1 abre su Hard, no el del 2",
             (p.can_play_hard(1), p.can_play_hard(2), p.liberate_hard(1),
              p.is_hard_liberated(1), p.liberate_hard(1)),
             (True, False, True, True, False))
    check_eq("0.7.0: Hard no abre el jefe 2 (el jefe 2 exige sus 10 spawns en Normal)",
             (p.is_liberated(2), p.can_play(2)), (False, False))

    # 0.7.0, CHECKS EN VEZ DE ESTRELLAS: completar el nodo = check, sin
    # tiempos ni corazones. No existe stars_for ni objetivo por tiempo.
    check("sin estrellas en la lógica 0.7.0 (ni función ni objetivos)",
          not hasattr(C, "stars_for")
          and not hasattr(C, "star_target_seconds")
          and not hasattr(C, "STAR_TARGETS"))
    check_eq("victoria 0.7.0: título '¡Completado!', sin estrellas",
             C.VICTORY_TITLE, "¡Completado!")
    check_eq("checks: liberar el nodo 1 en Normal marca solo su check Normal",
             (p.liberate_node(1, "normal"), p.checks_for(1)), (True, (True, False, False)))
    p.liberate_node(1, "hard")
    check_eq("...y en Hard marca el segundo, sin tocar el tercero ni el nodo 2",
             (p.checks_for(1), p.checks_for(2)), ((True, True, False), (False, False, False)))
    check_eq("color del check: verde en Normal/Hard (0.8.0), violeta en Caos",
             (p.check_mark(1, "normal"), p.check_mark(1, "hard"),
              p.check_mark(1, "chaos")),
             ((True, "verde"), (True, "verde"), (False, "violeta")))

    # Diario 0.6.0: SPAWN aleatorio (nodo), no jefe. Día 345 (11 dic):
    # spawn nº 45 de la lista (índice 44) = nodo 49, tramo 5, regla por
    # día 11 -> slow_attacks.
    d1 = C.DailyChallenge.for_date(345, 11)   # 11 dic 2026
    d2 = C.DailyChallenge.for_date(345, 11)
    check_eq("mismo día, mismo reto; nodo spawn 1..55 (nunca jefe), regla por día del mes",
             (d1, d2, d1.node, C.AdventureLoop.is_boss_node(d1.node),
              C.DailyChallenge.for_date(10, 3).rule,
              C.DailyChallenge.for_date(10, 1).rule,
              C.DailyChallenge.for_date(10, 2).rule),
             (d1, d1, 49, False, "rapid_lines", "double_gravity", "slow_attacks"))
    check_eq("diario líneas rapidísimas: intervalo x0.65 sobre el spawn, resto intacto",
             (C.DailyChallenge(12, "rapid_lines").spawn_fight().line_interval,
              C.DailyChallenge(12, "rapid_lines").spawn_fight().total_hp),
             (4.25 * 0.65, 240))
    check_eq("diario ataques lentos: intervalo x1.5",
             C.DailyChallenge(12, "slow_attacks").spawn_fight().attack_interval,
             12.0 * 1.5)
    check_eq("diario Golpes x2: el spec no cambia, el x2 lo pone la escena",
             C.DailyChallenge(12, "double_gravity").spawn_fight(),
             C.ShadowFight.for_node(12, False, 1))
    check_eq("diario como LevelSpec: número 100+nodo, nunca un jefe",
             C.DailyChallenge(12, "rapid_lines").modified_spec().number, 112)

    # Menos texto: una sola línea de misterio por nivel, sin párrafos.
    check_eq("cada nivel: UNA línea de misterio, corta y sin spoilers",
             [len(s.tutorial) for s in C.LEVELS], [1, 1, 1, 1, 1])
    check_eq("misterios 0.6.0",
             [s.mystery_line for s in C.LEVELS],
             ["Algo brilla bajo el agua.", "Las raíces se mueven solas.",
              "Algo respira dentro de la cueva.", "Algo parpadea en la oscuridad.",
              "Algo se mueve bajo el lodo."])

    # 0.7.0: Caos SÍ existe como dificultad (ver §21); lo que sigue sin
    # existir es el "Modo Caos" LIBRE de mover gemas en cualquier
    # dirección (rechazado en la 0.5.0): arriba/abajo con gravedad abajo
    # sigue siendo ilegal en todas partes.
    b = Board()
    check_eq("arriba/abajo con gravedad abajo es ilegal, siempre",
             (b.is_legal_swap((2, 2), (2, 3), _G.DOWN),
              b.is_legal_swap((2, 2), (2, 1), _G.DOWN)), (False, False))
    check_eq("el Bestiario se llena solo al liberar el NODO JEFE (11/22/33/44/55)",
             (C.GameProgress().bestiary_unlocked(1),
              C.GameProgress(nodes_liberated={11}).bestiary_unlocked(1),
              # 0.7.0, MIGRACIÓN: un jefe liberado a la vieja (sin nodos)
              # concede todo su tramo, así que el Bestiario también se abre.
              C.GameProgress({1}).bestiary_unlocked(1)), (False, True, True))
    check_eq("gracia Normal 3.0, Hard 2.5, giro fluido 0.42 s",
             (C.LINE_GRACE_SECONDS, C.HARD_LINE_GRACE_SECONDS,
              C.TURN_TRANSITION_SECONDS), (3.0, 2.5, 0.42))


# ======================================================================
# 20. 0.6.0: 10 corazones, escudo con tope 5, cemí 40, loop 55,
#     sombras en grupo, Múcaro/Sapo, Bestiario y Desarrollador
# ======================================================================

def test_060() -> None:
    section("20. 0.6.0: corazones, escudo 5, cemí, loop 55, Bestiario, Dev")
    from board_logic_mirror import CEMI_TYPE, Board, Gem, Gravity as _G

    # --- 10 corazones ---
    st = C.CombatState(C.spec(1))
    check_eq("Caona empieza con 10 corazones, 0 escudos",
             (st.player_hp, st.shield, C.PLAYER_MAX_HP), (10, 0, 10))
    check_eq("expulsada = 1 corazón; ataque telegrafiado = 1 corazón",
             (st.hurt_player(1 * C.EXPELLED_DAMAGE), st.hurt_player(C.spec(1).attack_damage)),
             ((0, 1), (0, 1)))
    check_eq("Hard: el ataque del jefe también es 1 corazón",
             C.hard_spec(5).attack_damage, 1)
    st.player_hp = 4
    st.restore_full_hearts()
    check_eq("al ganar se restauran los 10 corazones", st.player_hp, 10)

    # --- Escudo con tope 5 (William) ---
    st = C.CombatState(C.spec(1)); st.shield = 5
    done = st.apply(_fx([2] * 3))   # 3 verdes: 1 escudo más, pero ya hay 5
    check_eq("verde con 5 escudos NO suma un sexto (tope 5)",
             (st.shield, done.shield_gained), (5, 0))
    check_eq("...pero sigue pegando su daño (9) y cargando el Corazón (+1)",
             (done.damage_dealt, done.heart_charge_gained), (9, 1))
    st = C.CombatState(C.spec(1)); st.shield = 4
    done = st.apply(_fx([2] * 6))   # 6 verdes: 2 escudos, solo entra 1
    check_eq("verde con 4 escudos: entra 1 y se queda en 5",
             (st.shield, done.shield_gained), (5, 1))
    st = C.CombatState(C.spec(1)); st.shield = 2
    check_eq("el escudo sigue absorbiendo primero: 3 corazones, 2 escudo + 1 vida",
             (st.hurt_player(3), st.shield, st.player_hp), ((2, 1), 0, 9))
    st.shield = 1
    check_eq("1 escudo absorbe 1 golpe entero (ataque de 1 corazón)",
             (st.hurt_player(1), st.shield, st.player_hp), ((1, 0), 0, 9))
    check_eq("tope de escudo en la lógica: 5", C.SHIELD_MAX, 5)

    # --- Cemí 40 perforante, comodín, límites, no farmeable ---
    check_eq("cemí: 40 de daño perforante (William la bajó de 60)",
             C.CEMI_DAMAGE, 40)
    # Comodín: [roja, roja, cemí] en el suelo es match de 3 rojas + cemí.
    b = make_board((0, 0, 1, 0), (1, 0, 2, 0))
    b.set_gem((2, 0), Gem(id=3, type=CEMI_TYPE))
    step = b.find_match_step(DOWN)
    check_eq("la cemí adopta el tipo: 2 rojas + cemí = match, cemí cobrada",
             (len(step.matched), step.cemi_cleared), (3, 1))
    st = C.CombatState(C.spec(3))   # culebrón con cristal
    fx = C.MatchEffects.compute_step(step, 1, False)
    done = st.apply(fx)
    # El match es 2 rojas + cemí: rojas 14 -> 7 tras el cristal, cemí 40 entera.
    check_eq("40 perforante atraviesa el cristal entero (rojas 14 -> 7, cemí 40 -> 40)",
             (done.damage_dealt, st.enemy_hp), (7 + 40, 410 - 47))
    check_eq("la cemí da +2 cargas de Corazón", done.heart_charge_gained, 2)
    # Sin cemí en la racha no hay paquete de 40.
    b2 = make_board((0, 0, 1, 0), (1, 0, 2, 0), (2, 0, 3, 0))
    check_eq("match sin cemí: 0 cemís, sin paquete de 40",
             (b2.find_match_step(DOWN).cemi_cleared,
              C.MatchEffects.compute_step(b2.find_match_step(DOWN), 1, False).raw_damage),
             (0, 21))
    # La cemí sola (sin 2 del mismo tipo) NO hace match.
    b3 = make_board((0, 0, 1, 0), (1, 0, 2, 1))
    b3.set_gem((2, 0), Gem(id=3, type=CEMI_TYPE))
    check_eq("cemí + 2 de distinto tipo: ningún match", b3.find_matches(), set())
    # Límites de siembra: 1 en tablero, 1 por pelea en spawns, 2 en bosses.
    b = Board(); b.begin_fight(is_boss=False)
    first = b.spawn_cemi(DOWN, 0, first_line=True, next_id=1)
    check_eq("nunca en la primera línea", first, None)
    one = b.spawn_cemi(DOWN, 0, first_line=False, next_id=1)
    check_eq("siembra 1 cemí en spawn", (one is not None, b.cemi_count()), (True, 1))
    check_eq("segunda en el mismo tablero: no (máx 1 a la vez)",
             b.spawn_cemi(DOWN, 1, first_line=False, next_id=2), None)
    # Se rompe (match) y se siembra otra: cupo de pelea agotado en spawn.
    b.clear(b.find_matches())  # la cemí sola no matchea: se quita a mano
    b.set_gem((0, 0), Gem(id=9, type=CEMI_TYPE))
    check_eq("cupo de spawn agotado tras 1 siembra",
             b.spawn_cemi(DOWN, 1, first_line=False, next_id=10), None)
    bb = Board(); bb.begin_fight(is_boss=True)
    check_eq("en jefe caben 2 por pelea (con tablero limpio entre medias)",
             (bb.spawn_cemi(DOWN, 0, first_line=False, next_id=1) is not None,
              bb.cemi_count()), (True, 1))
    bb.clear({(bb.all_gems()[0][0])})
    check_eq("segunda siembra en jefe: sí",
             bb.spawn_cemi(DOWN, 1, first_line=False, next_id=2) is not None, True)
    check_eq("tercera siembra en jefe: no", bb.spawn_cemi(DOWN, 2, first_line=False, next_id=3), None)
    # No farmeable: si no se rompe, se va con la siguiente línea.
    b = Board()
    b.set_gem((0, 0), Gem(id=7, type=CEMI_TYPE))
    b.set_gem((1, 0), Gem(id=8, type=0))
    r = b.insert_line(DOWN, [0, 1, 2, 3, 4, 0], next_id=100)
    check_eq("la cemí se va con la línea: en cemi_removed, fuera del tablero, sin costar",
             (r.cemi_removed, b.cemi_count(), r.expelled), ([7], 0, []))
    # Lane de la cemí: rompe rocas y suelta raíces/lodo de su lane.
    b = make_board((0, 0, 1, 0), (1, 0, 2, 0))
    b.set_gem((2, 0), Gem(id=3, type=CEMI_TYPE))
    b.set_gem((2, 1), Gem(id=90, type=-1, is_rock=True))
    b.set_gem((2, 2), Gem(id=4, type=1))
    b.root_gems([4], max_rooted=8, min_free=0)
    b.set_gem((2, 3), Gem(id=5, type=2))
    b.mud_gems([5], max_muddied=8, min_free=0)
    step = b.find_match_step(DOWN)
    check_eq("la cemí rompe la roca de su lane y suelta su raíz y su lodo",
             ([p for p, _ in step.rocks_broken], step.cemi_lane_roots, step.cemi_lane_mud),
             ([(2, 1)], {4}, {5}))
    b.apply_match_step(step)
    check_eq("aplicado: roca fuera, raíz y lodo sueltos, gemas en pie",
             (b.rock_count(), b.rooted_ids, b.muddy_ids, b.gem_at((2, 2)) is not None),
             (0, set(), set(), True))

    # --- Lodo del sapo ---
    b = make_board(*[(x, 0, x + 1, x % 5) for x in range(6)]
                   + [(x, 1, x + 7, (x + 1) % 5) for x in range(4)])
    added = b.mud_gems([1, 2, 3], max_muddied=8, min_free=0)
    check_eq("el sapo embarra 3 gemas", added, [1, 2, 3])
    check_eq("gema embarrada no se intercambia (bloqueo 'mud')",
             b.swap_block((0, 0), (1, 0), DOWN), "mud")
    check("las libres se siguen moviendo", b.can_swap((3, 0), (4, 0), DOWN))
    freed = b.release_mud_adjacent({(0, 1)})   # match pegado a la (0,0)
    check_eq("match adyacente suelta el lodo de la gema de al lado",
             (freed, b.muddy_ids), ({1}, {2, 3}))
    b.on_gravity_changed()
    check_eq("cambiar la gravedad suelta TODO el lodo (y las raíces)",
             b.muddy_ids, set())

    # --- Loop 55 ---
    check_eq("nodos jefe cada 11: 11/22/33/44/55; el resto, spawns",
             (C.AdventureLoop.BOSS_NODES,
              len(C.AdventureLoop.spawn_nodes()), C.AdventureLoop.spawn_nodes()[:3]),
             ([11, 22, 33, 44, 55], 50, [1, 2, 3]))
    check_eq("tramo y jefe por nodo",
             [(C.AdventureLoop.segment(n), C.AdventureLoop.boss_level(n))
              for n in (1, 11, 12, 22, 33, 44, 55)],
             [(0, 1), (0, 1), (1, 2), (1, 2), (2, 3), (3, 4), (4, 5)])
    pr = C.GameProgress()
    check_eq("desbloqueo secuencial: solo el nodo 1",
             (pr.can_play_node(1), pr.can_play_node(2), pr.can_play_node(55)),
             (True, False, False))
    pr.liberate_node(1)
    check_eq("liberar el 1 abre el 2, no el 3",
             (pr.can_play_node(2), pr.can_play_node(3)), (True, False))
    check_eq("liberar un nodo dos veces no suma", pr.liberate_node(1), False)
    check_eq("nodo inválido (0/56/99) no se libera",
             (pr.liberate_node(0), pr.liberate_node(56), pr.liberate_node(99)),
             (False, False, False))
    check_eq("Hard por nodo solo tras su Normal",
             (pr.can_play_hard_node(1), pr.can_play_hard_node(2)), (True, False))
    pr.liberate_node(11)
    check_eq("el nodo jefe 11 libera al Juey (fragmento + Bestiario)",
             (pr.is_liberated(1), pr.bestiary_unlocked(1),
              pr.bestiary_entry(1).name if pr.bestiary_entry(1) else None),
             (True, True, "Juey Enredado"))
    check_eq("checks por nodo y por dificultad no chocan (conjuntos aparte)",
             (pr.checks_for(1), pr.checks_for(11)), ((True, False, False), (True, False, False)))
    pr.liberate_node(1, "chaos")
    check_eq("el check de Caos es independiente del de Normal/Hard",
             pr.checks_for(1), (True, False, True))

    # --- Spawns: HP/línea por tramo, parejas y tríos ---
    check_eq("HP Normal por tramo 180/240/300/300/300 (0.7.2, x3)",
             [C.ShadowFight.for_node(n, False, 1).total_hp for n in (1, 12, 23, 34, 45)],
             [180, 240, 300, 300, 300])
    check_eq("HP Hard por tramo 240/320/400/400/400 (0.7.2, x2 sobre Hard 0.7.1)",
             [C.ShadowFight.for_node(n, True, 1).total_hp for n in (1, 12, 23, 34, 45)],
             [240, 320, 400, 400, 400])
    check_eq("línea de spawn baja de 4.5 a 3.5 por tramo; Hard 0.5 menos",
             [C.ShadowFight.for_node(n, False, 1).line_interval for n in (1, 12, 23, 34, 45)],
             [4.5, 4.25, 4.0, 3.75, 3.5])
    check_eq("línea Hard de spawn, tramo 1: 3.75 (4.25 - 0.5)",
             C.ShadowFight.for_node(12, True, 1).line_interval, 3.75)
    check_eq("sombras sin truco, ataque 1 corazón cada 12 s (10.5 Hard)",
             (C.ShadowFight.for_node(1, False, 1).attack_damage,
              C.ShadowFight.for_node(1, False, 1).attack_interval,
              C.ShadowFight.for_node(1, True, 1).attack_interval),
             (1, 12.0, 10.5))
    check_eq("grupo Normal: pareja el 35% (roll 0.34 -> 2, 0.35 -> 1), nunca trío",
             [C.ShadowFight.group_size_for(5, False, r) for r in (0.0, 0.34, 0.35, 0.99)],
             [2, 2, 1, 1])
    check_eq("grupo Hard: trío el 30%, pareja el 35%, solo el resto",
             [C.ShadowFight.group_size_for(5, True, r) for r in (0.0, 0.29, 0.30, 0.64, 0.65, 0.99)],
             [3, 3, 2, 2, 1, 1])
    check_eq("HP repartido: 100 en 3 = 34/33/33; 80 en 2 = 40/40",
             (C.ShadowFight.split_hp(100, 3), C.ShadowFight.split_hp(80, 2)),
             ((34, 33, 33), (40, 40)))
    st = C.CombatState.from_shadow(C.ShadowFight.for_node(12, False, 2))
    check_eq("el daño pega a la primera sombra viva (240 en pareja = 120/120)",
             (st.hurt_enemy(50, "normal"), st.shadow_group.hp, st.enemy_hp),
             (50, [70, 120], 190))
    check_eq("sin derrame: un paquete de 200 mata la primera y no toca la segunda",
             (st.hurt_enemy(200, "normal"), st.shadow_group.hp, st.enemy_hp),
             (70, [0, 120], 120))
    pr = C.GameProgress()
    check_eq("sombras liberadas: pareja suma 2, trío suma 3, tope 50",
             (pr.add_shadows_liberated(2), pr.add_shadows_liberated(3),
              pr.add_shadows_liberated(99), pr.shadows_freed_text),
             (2, 5, 50, "Sombras liberadas: 50/50"))

    # --- Múcaro / Sapo Hard ---
    check_eq("Múcaro Hard: HP 480, línea 3.0, oscuridad cada 18 s",
             (C.hard_spec(4).enemy_hp, C.hard_spec(4).line_interval,
              C.hard_spec(4).trick.interval), (480, 3.0, 18.0))
    check_eq("Sapo Hard: HP 420, línea 2.5, lodo cada 14 s",
             (C.hard_spec(5).enemy_hp, C.hard_spec(5).line_interval,
              C.hard_spec(5).trick.interval), (420, 2.5, 14.0))

    # --- Bestiario: misterio sin spoiler ---
    pr = C.GameProgress(nodes_liberated={11, 22, 33, 44, 55})
    hints = [pr.bestiary_entry(n).next_hint for n in (1, 2, 3, 4)]
    check("las pistas insinúan sin nombrar al siguiente animal",
          all(name not in hints[i] for i, name in
              enumerate(["Guabá", "Culebrón", "Múcaro", "Sapo Concho"])),
          f"pistas: {hints}")
    check_eq("al liberar al 5º no hay siguiente: el corazón late entero",
             pr.bestiary_entry(5).next_hint, "El corazón late entero. Borikén respira.")
    check_eq("Bestiario bloqueado: None, no entrada a medias",
             C.GameProgress().bestiary_entry(1), None)

    # --- Bestiario: DOS imágenes + línea de info real (0.6.0) ---
    # Las 5 líneas se verificaron en la web 2026-12-11 (fuentes en
    # NOTAS-0.6.0.md); son datos reales y sencillos, sin spoiler.
    check_eq("Bestiario: imagen corrupta siempre, sana al liberar",
             [(pr.bestiary_entry(n).corrupt_image,
               pr.bestiary_entry(n).healthy_image) for n in (1, 2, 3, 4, 5)],
             [("bestiario-juey", "juey-sano"),
              ("bestiario-guaba", "guaba-sana"),
              ("bestiario-culebron", "culebron-sano"),
              ("bestiario-mucaro", "mucaro-sano"),
              ("bestiario-sapo", "sapo-sano")])
    check_eq("Bestiario: línea de info real por animal (exacta)",
             [pr.bestiary_entry(n).info_line for n in (1, 2, 3, 4, 5)],
             ["Cangrejo de tierra que vive en cuevas que excava en la costa "
              "y sale de noche a comer.",
              "Araña látigo inofensiva, sin veneno, que vive en cuevas y "
              "palpa la oscuridad con sus patas largas.",
              "Boa endémica de Puerto Rico que crece hasta casi 2 metros y "
              "caza por constricción, sin veneno.",
              "El único búho endémico de Puerto Rico; caza de noche y su "
              "nombre significa «pies desnudos».",
              "El único sapo nativo de Puerto Rico, en peligro de "
              "extinción, con crestas marcadas sobre los ojos."])
    check("la línea de info es una sola línea corta por animal",
          all(0 < len(pr.bestiary_entry(n).info_line) <= 110
              and "\n" not in pr.bestiary_entry(n).info_line
              for n in (1, 2, 3, 4, 5)))
    check("la línea de info NO existe antes de liberar (entrada None)",
          C.GameProgress().bestiary_entry(1) is None)

    # --- Desarrollador: desbloqueo y borrado total ---
    dev = C.DeveloperLock()
    check_eq("bloqueado al empezar; 4 dígitos malos no abren y vacían el buffer",
             (dev.unlocked, dev.enter_digits("1234"), dev.unlocked, dev.buffer),
             (False, False, False, ""))
    check_eq("código parcial no abre (3 dígitos)",
             (dev.enter_digits("286"), dev.unlocked), (False, False))
    check_eq("el código completo abre (y solo entonces)",
             (dev.enter_digit("0"), dev.unlocked), (True, True))
    dev2 = C.DeveloperLock()
    check_eq("un dígito no numérico se ignora",
             (dev2.enter_digit("x"), dev2.buffer), (False, ""))
    check_eq("texto de confirmación del borrado total, exacto (0.7.0: sin estrellas)",
             C.DeveloperWipe.CONFIRMATION_TEXT,
             "¿Seguro? Se borra todo: niveles, fragmentos, Bestiario y récord de Mina Libre")
    store = {k: 1 for k in C.GameKeys.ALL_KEYS}
    store["otraClaveDelSistema"] = 9
    borradas = C.DeveloperWipe.wipe(store)
    check_eq("el borrado total quita TODAS las claves del juego (17 en 0.8.0, incluidas Caos, legada, idioma y reseteo)",
             (len(borradas), sorted(borradas) == sorted(C.GameKeys.ALL_KEYS),
              set(C.GameKeys.NORMAL_WIPE_KEYS) < set(C.GameKeys.ALL_KEYS)),
             (17, True, True))
    check_eq("...y no toca claves que no son del juego",
             store, {"otraClaveDelSistema": 9})
    check("las claves nuevas 0.6.0/0.7.0 están en la lista de borrado total",
          all(k in C.GameKeys.ALL_KEYS for k in
              ["borikenNodos", "borikenNodosHard", "borikenSombras", "borikenDevUnlocked",
               "borikenNodosCaos", "borikenCaosLiberados"]))
    check("la clave vieja de estrellas solo se borra, nunca se lee (legado)",
          C.GameKeys.LEGACY_STARS == "borikenEstrellas"
          and C.GameKeys.LEGACY_STARS in C.GameKeys.ALL_KEYS
          and C.GameKeys.LEGACY_STARS in C.GameKeys.NORMAL_WIPE_KEYS)
    check_eq("borrado normal 0.7.0: 9 claves, sin récord ni ajustes",
             (len(C.GameKeys.NORMAL_WIPE_KEYS),
              "record" not in C.GameKeys.NORMAL_WIPE_KEYS),
             (9, True))
    check("el borrado NORMAL no quita el récord de la Mina",
          "record" not in C.GameKeys.NORMAL_WIPE_KEYS
          and "borikenNodos" in C.GameKeys.NORMAL_WIPE_KEYS)

    # --- Menú de verdad (lógica de estilo, no píxeles) ---
    import pathlib as _pl
    menu = (_pl.Path(__file__).resolve().parent.parent
            / "ProyectoGravedad" / "MenuStyle.swift").read_text()
    check_eq("una sola familia de fuente en el menú (Avenir Next)",
             ('fontFamily = "AvenirNext"' in menu, 'fontHeavy = "AvenirNext-Heavy"' in menu),
             (True, True))
    check_eq("botones grandes: mínimo 260x52, nada por debajo de 44 de alto",
             ("buttonMinWidth: CGFloat = 260" in menu,
              "buttonMinHeight: CGFloat = 52" in menu,
              "buttonSmallHeight: CGFloat = 44" in menu), (True, True, True))
    check_eq("el HUD de combate enseña 10 corazones y escudo n/5",
             ("maxHeartsShown = CombatBalance.playerMaxHP" in menu,
              "maxShieldsShown = CombatBalance.shieldMax" in menu), (True, True))
    escena = (_pl.Path(__file__).resolve().parent.parent
              / "ProyectoGravedad" / "GameScene.swift").read_text()
    escena = (_pl.Path(__file__).resolve().parent.parent
              / "ProyectoGravedad" / "GameScene.swift").read_text()
    # 0.8.0 menú A: títulos/botones en serif monumental grabada
    # (Georgia-Bold vía MenuStyle.fontDisplay), cuerpo en Avenir.
    check("menú A: títulos en fuente monumental (fontDisplay)",
          "display ? MenuStyle.fontDisplay" in escena
          and 'fontDisplay = "Georgia-Bold"' in menu)
    swift_todo = ""
    for _f in (_pl.Path(__file__).resolve().parent.parent
               / "ProyectoGravedad").glob("*.swift"):
        swift_todo += _f.read_text()
    check("cero 'croa' en el código Swift (Kukú dice 'co-quí')",
          "croa" not in swift_todo.lower())

    # --- Auditoría de crash (lógica) ---
    b = Board()
    for x in range(6):
        for y in range(8):
            b.set_gem((x, y), Gem(id=y * 6 + x + 1, type=(x + y) % 5))
    b.set_gem((0, 0), Gem(id=99, type=CEMI_TYPE))
    b.mud_gems([1, 2], max_muddied=8, min_free=0)
    b.root_gems([3], max_rooted=8, min_free=0)
    b.settle(_G.LEFT); b.settle(_G.DOWN)   # giro a mitad de cascada: asentar 2 veces
    check_eq("giro a mitad de cascada con cemí + lodo + raíces: 48 gemas únicas, sin duplicar",
             (len({g.id for _, g in b.all_gems()}), b.gem_count()), (48, 48))
    r = b.insert_line(_G.DOWN, [0, 1, 2, 3, 4, 0], next_id=200)
    check("línea con cemí en tablero lleno de estados: entra entera, cemí fuera sin crash",
          len(r.new_ids) == 6 and b.cemi_count() == 0)
    st = C.CombatState(C.hard_spec(5))
    check_eq("Hard del sapo: estado válido, 420 HP, 10 corazones",
             (st.enemy_hp, st.player_hp), (420, 10))
    pr = C.GameProgress(nodes_liberated={n for n in range(1, 56)},
                        nodes_hard_liberated={n for n in range(1, 56)},
                        nodes_chaos_liberated={n for n in range(1, 56)},
                        shadows_liberated=50)
    check_eq("mapa 55 completo: 55 nodos, 50 sombras, todo liberado (x3 dificultades)",
             (len(pr.nodes_liberated), len(pr.nodes_chaos_liberated),
              pr.shadows_liberated, pr.all_nodes_liberated),
             (55, 55, 50, True))
    check_eq("borrar progreso deja un GameProgress vacío y válido",
             (C.GameProgress().nodes_liberated, C.GameProgress().liberated,
              C.GameProgress().shadows_liberated), (set(), set(), 0))


# ======================================================================
# 21. 0.7.0: bug de los spawns (UN SOLO CAMINO), Caos, sol 25,
#     checks, mapa agrupado en 5 tramos, boss te mira, reintento
# ======================================================================

def test_070() -> None:
    section("21. 0.7.0: spawns jugables, Caos, sol 25, checks, mapa agrupado")
    from board_logic_mirror import (
        SUN_TYPE, Board, Gem, Gravity as _G, MAX_SUN_ON_BOARD,
    )
    import pathlib as _pl
    root = _pl.Path(__file__).resolve().parent.parent

    # --- BUG PRIORIDAD 1: los 50 spawns jugables en orden ---
    # Causa raíz (ver DESBLOQUEO-070.md): en la 0.6.0 la escena mandaba
    # los nodos 1...5 por el camino viejo de jefe y la victoria de jefe
    # nunca escribía nodesLiberated: el nodo 2 no se abría jamás.
    pr = C.GameProgress()
    check_eq("de cero: SOLO el nodo 1 jugable (ni el 2, ni el 11, ni el 55)",
             (pr.can_play_node(1), pr.can_play_node(2),
              pr.can_play_node(11), pr.can_play_node(55)),
             (True, False, False, False))
    check_eq("de cero: ningún jefe jugable por camino directo (exige sus 10 spawns)",
             [pr.can_play(n) for n in (1, 2, 3, 4, 5)], [False] * 5)
    check_eq("de cero: el boss 1 NO se puede retar (0/10 sombras)",
             (pr.can_challenge_boss(1, "normal"),
              pr.segment_spawn_count(0, "normal"),
              pr.segment_shadows_text(0)),
             (False, 0, "Sombras liberadas: 0/10"))
    # Jugar el tramo 1 entero, nodo a nodo, en orden.
    for n in range(1, 10):
        check(pr.can_play_node(n), f"tramo 1: el nodo {n} se abre al liberar el anterior")
        check_eq(f"tramo 1: liberar el {n} abre el {n + 1} y no más",
                 (pr.liberate_node(n), pr.can_play_node(n + 1)), (True, True))
    check_eq("con 9/10 el boss sigue bloqueado",
             (pr.can_challenge_boss(1, "normal"), pr.can_play_node(11)), (False, False))
    pr.liberate_node(10)
    check_eq("con 10/10: el boss 1 se puede retar y el nodo 11 se abre",
             (pr.can_challenge_boss(1, "normal"), pr.can_play_node(11),
              pr.segment_shadows_text(0), pr.segment_state(0).boss_ready),
             (True, True, "Sombras liberadas: 10/10", True))
    check_eq("destino tras ganar el spawn 10: al boss (siguiente nodo)",
             pr.victory_destination(10), ("next", 11))
    pr.liberate_node(11)
    check_eq("al liberar al Juey: fragmento + Bestiario + tramo 2 abierto",
             (pr.is_liberated(1), pr.bestiary_unlocked(1),
              pr.is_segment_open(1, "normal"),
              pr.victory_destination(11)),
             (True, True, True, ("bestiary", 1)))
    check_eq("tramo 2: su primer spawn (12) jugable, su boss (22) aún no",
             (pr.can_play_node(12), pr.can_challenge_boss(2, "normal"),
              pr.segment_state(1).available_node), (True, False, 12))
    # Los 5 tramos en orden: el tramo k+1 exige el boss k.
    full = C.GameProgress()
    for tramo in range(5):
        first = tramo * 11 + 1
        check_eq(f"tramo {tramo + 1}: cerrado hasta liberar al animal anterior",
                 full.is_segment_open(tramo, "normal"), tramo == 0 or full.is_liberated(tramo))
        for n in range(first, first + 11):
            full.liberate_node(n)
    check_eq("los 5 tramos, en orden, liberan los 55 nodos y los 5 jefes",
             (len(full.nodes_liberated), full.all_liberated,
              full.victory_destination(55)), (55, True, ("bestiary", 5)))

    # --- Mapa agrupado: estados del nodo grande ---
    pr = C.GameProgress()
    check_eq("nodo grande 1 (tramo 0): abierto, 0/10, brilla el nodo 1",
             (pr.segment_state(0).locked, pr.segment_state(0).shadows_done,
              pr.segment_state(0).boss_ready, pr.segment_state(0).boss_done,
              pr.segment_state(0).available_node),
             (False, 0, False, False, 1))
    check_eq("nodo grande 2: con candado hasta liberar al Juey",
             (pr.segment_state(1).locked, pr.segment_state(1).available_node),
             (True, None))
    for n in range(1, 12):
        pr.liberate_node(n)
    check_eq("nodo grande 1 tras liberar al Juey: check, sin nodo que brille",
             (pr.segment_state(0).locked, pr.segment_state(0).shadows_done,
              pr.segment_state(0).boss_done, pr.segment_state(0).available_node),
             (False, 10, True, None))
    check_eq("tramos: 10 spawns por tramo, en orden (1-10, 12-21, ...)",
             [C.AdventureLoop.spawn_nodes_in_segment(t) for t in range(5)],
             [list(range(1, 11)), list(range(12, 22)), list(range(23, 33)),
              list(range(34, 44)), list(range(45, 55))])
    check_eq("nodos boss por tramo: 11/22/33/44/55",
             [C.AdventureLoop.boss_node_in_segment(t) for t in range(5)],
             [11, 22, 33, 44, 55])

    # --- Migración 0.6.0: el bug era nuestro, no del jugador ---
    old = C.GameProgress(liberated={1, 3}, hard_liberated={2})
    check_eq("migrar jefe 1 liberado a la vieja: todo su tramo en Normal",
             (sorted(n for n in old.nodes_liberated if n <= 11),
              old.is_liberated(1), old.bestiary_unlocked(1),
              old.is_segment_open(1, "normal")),
             (list(range(1, 12)), True, True, True))
    check_eq("migrar jefe 3: su tramo (23-33) en Normal",
             (23 in old.nodes_liberated, 33 in old.nodes_liberated,
              12 in old.nodes_liberated), (True, True, False))
    check_eq("migrar Hard del jefe 2: su tramo (12-22) en Hard",
             (12 in old.nodes_hard_liberated, 22 in old.nodes_hard_liberated,
              old.is_hard_liberated(2)), (True, True, True))
    check_eq("migrar no regala el tramo 5 (el boss 4 no estaba liberado)",
             (old.is_segment_open(4, "normal"), 45 in old.nodes_liberated),
             (False, False))

    # --- HARD MÁS RÁPIDO DE VERDAD (auditoría de TODOS los temporizadores) ---
    # Números VERIFICADOS EN CÓDIGO (la tarea citó 20/15 s para Juey/Guabá
    # y 16/12 s para sombras: esos números NO son los del código. El código
    # 0.6.0, ya balanceado, tiene Juey 12.0/10.5, Guabá 11.0/9.5 y sombras
    # 12.0/10.5; cambiarlos a 20/15 haría los jefes más fáciles y rompería
    # el balance 0.6.0 sin que William lo pidiera. Lo que manda es el
    # invariante Hard < Normal en TODO, que se comprueba aquí).
    for n in (1, 2, 3, 4, 5):
        norm, hard, caos = C.spec(n), C.hard_spec(n), C.chaos_spec(n)
        check(f"jefe {n}: línea Normal {norm.line_interval} > Hard {hard.line_interval} > Caos {caos.line_interval}",
              norm.line_interval > hard.line_interval > caos.line_interval)
        check(f"jefe {n}: ataque Normal {norm.attack_interval} > Hard {hard.attack_interval} > Caos {caos.attack_interval}",
              norm.attack_interval > hard.attack_interval > caos.attack_interval)
        check(f"jefe {n}: truco/viraje Normal {norm.trick.interval or norm.boss_turn_interval} > Hard > Caos",
              (norm.trick.interval or norm.boss_turn_interval)
              > (hard.trick.interval or hard.boss_turn_interval)
              > (caos.trick.interval or caos.boss_turn_interval)
              if (norm.trick.interval or norm.boss_turn_interval) else True)
        check(f"jefe {n}: gracia Normal {norm.grace_seconds} > Hard {hard.grace_seconds} > Caos {caos.grace_seconds}",
              norm.grace_seconds > hard.grace_seconds > caos.grace_seconds)
    check_eq("ataques reales en código (no 20/15): Juey 12.0/10.5/9.5, Guabá 11.0/9.5/8.5",
             [(C.spec(n).attack_interval, C.hard_spec(n).attack_interval,
               C.chaos_spec(n).attack_interval) for n in (1, 2)],
             [(12.0, 10.5, 9.5), (11.0, 9.5, 8.5)])
    check_eq("sombras: línea Normal 4.5-3.5 > Hard -0.5 > Caos 2.5; ataque 12.0 > 10.5 > 9.0",
             [(C.ShadowFight.for_node_difficulty(1, d, 1).line_interval,
               C.ShadowFight.for_node_difficulty(1, d, 1).attack_interval)
              for d in ("normal", "hard", "chaos")],
             [(4.5, 12.0), (4.0, 10.5), (2.5, 9.0)])

    # --- CAOS: desbloqueo, números, grupos ---
    check_eq("Caos jefes: HP 400/375/450/400/325 (0.7.2, modelo), líneas 2.5/2.0/2.0/2.0/2.0",
             [(C.chaos_spec(n).enemy_hp, C.chaos_spec(n).line_interval) for n in (1, 2, 3, 4, 5)],
             [(400, 2.5), (375, 2.0), (450, 2.0), (400, 2.0), (325, 2.0)])
    check_eq("Caos: trucos cada 10-12 s (oscuridad 10, lodo 10, viraje 12)",
             [(C.chaos_spec(n).trick.interval if C.chaos_spec(n).trick.interval else
               C.chaos_spec(n).boss_turn_interval) for n in (1, 2, 3, 4, 5)],
             [0.0, 0.0, 12.0, 10.0, 10.0])
    check_eq("Caos: mismo fragmento y misterio que Normal, dificultad marcada",
             [(C.chaos_spec(n).difficulty, C.chaos_spec(n).freed_line == C.spec(n).freed_line)
              for n in (1, 2, 3, 4, 5)],
             [("chaos", True)] * 5)
    check("Caos de nivel que no existe: None",
          C.chaos_spec(7) is None and C.chaos_spec(0) is None)
    pr = C.GameProgress()
    check_eq("Caos por nodo: cerrado hasta completar ese nodo en Hard",
             (pr.can_play_chaos_node(1), pr.can_play_node(1, "chaos")), (False, False))
    pr.liberate_node(1, "normal")
    check_eq("...con Normal hecho, Caos sigue cerrado (falta Hard)",
             pr.can_play_chaos_node(1), False)
    pr.liberate_node(1, "hard")
    check_eq("...con Hard hecho, Caos se abre para ESE nodo, no para el 2",
             (pr.can_play_chaos_node(1), pr.can_play_chaos_node(2)), (True, False))
    check_eq("dificultades jugables del nodo 1: las 3; del 2: solo Normal",
             (pr.playable_difficulties(1), pr.playable_difficulties(2)),
             (["normal", "hard", "chaos"], ["normal"]))
    check_eq("grupo Caos: siempre 3 o 4 (roll 0.34 -> 4, 0.35 -> 3)",
             [C.ShadowFight.group_size_for_difficulty(5, "chaos", r)
              for r in (0.0, 0.34, 0.35, 0.99)], [4, 4, 3, 3])
    check_eq("spawn Caos: HP 240/300/360/360/360 (0.7.2), línea 2.5, ataque 9.0",
             [(C.ShadowFight.for_node_difficulty(n, "chaos", 1).total_hp,
               C.ShadowFight.for_node_difficulty(n, "chaos", 1).line_interval,
               C.ShadowFight.for_node_difficulty(n, "chaos", 1).attack_interval)
              for n in (1, 12, 23, 34, 45)],
             [(240, 2.5, 9.0), (300, 2.5, 9.0), (360, 2.5, 9.0),
              (360, 2.5, 9.0), (360, 2.5, 9.0)])
    check_eq("HP repartido en Caos: 240 en 4 = 60 x4; 360 en 3 = 120 x3",
             (C.ShadowFight.split_hp(240, 4), C.ShadowFight.split_hp(360, 3)),
             ((60, 60, 60, 60), (120, 120, 120)))
    check_eq("grupo de 4 en Caos suma 4 sombras liberadas",
             C.GameProgress().add_shadows_liberated(4), 4)

    # --- PIEDRA DEL SOL (tipo 6, 25 perforante, William lo bajó de 45) ---
    check_eq("sol: 25 de daño perforante (NO 45), +1 escudo",
             (C.SUN_DAMAGE, C.SUN_SHIELD), (25, 1))
    check_eq("línea del sol, exacta (tutorial/Bestiario)",
             C.BestiaryEntry.SUN_LINE, "El sol viejo de la isla limpia la oscuridad.")
    b = make_board((0, 0, 1, 0), (1, 0, 2, 0))
    b.set_gem((2, 0), Gem(id=3, type=SUN_TYPE))
    step = b.find_match_step(DOWN)
    check_eq("el sol es comodín como la cemí: 2 rojas + sol = match, sol cobrado",
             (len(step.matched), step.sun_cleared, step.cemi_cleared), (3, 1, 0))
    st = C.CombatState(C.spec(3))   # culebrón con cristal
    fx = C.MatchEffects.compute_step(step, 1, False)
    done = st.apply(fx)
    check_eq("25 perforante atraviesa el cristal entero (rojas 14 -> 7, sol 25 -> 25)",
             (done.damage_dealt, st.enemy_hp), (7 + 25, 410 - 32))
    check_eq("el sol da +1 escudo (y las rojas su daño, sin cargas de Corazón)",
             (done.shield_gained, done.heart_charge_gained), (1, 0))
    check_eq("el sol marca que limpia la oscuridad (clears_darkness)",
             fx.clears_darkness, True)
    # Tope de escudo: con 5, el sol no suma un sexto.
    st = C.CombatState(C.spec(1)); st.shield = 5
    done = st.apply(C.MatchEffects.compute([0, 0, 0], 0, 0, 1, False, sun_count=1))
    check_eq("sol con 5 escudos: no suma un sexto, pero pega sus 25",
             (st.shield, done.shield_gained, done.damage_dealt), (5, 0, 21 + 25))
    # Limpieza: el sol suelta TODO el lodo del tablero.
    b = make_board(*[(x, 0, x + 1, x % 5) for x in range(6)]
                   + [(x, 1, x + 7, (x + 1) % 5) for x in range(4)])
    b.mud_gems([1, 2, 3, 4, 5, 6], max_muddied=8, min_free=0)
    b.set_gem((2, 0), Gem(id=3, type=SUN_TYPE)) if False else None
    b2 = make_board((0, 0, 1, 0), (1, 0, 2, 0), (3, 0, 4, 1), (4, 0, 5, 1), (5, 0, 6, 2))
    b2.set_gem((2, 0), Gem(id=3, type=SUN_TYPE))
    b2.mud_gems([1, 2, 4, 5, 6], max_muddied=8, min_free=0)
    step2 = b2.find_match_step(DOWN)
    b2.apply_match_step(step2)
    check_eq("el sol limpia TODO el lodo (no solo su lane)",
             (step2.sun_cleared, b2.muddy_ids), (1, set()))
    # El sol NO rompe rocas de su lane (eso es la cemí): una roca LEJOS
    # en su lane (no pegada al match) sigue en pie con el sol. (Una roca
    # pegada al match se rompe por el match mismo, sol o no.)
    b3 = make_board((0, 0, 1, 0), (1, 0, 2, 0))
    b3.set_gem((2, 0), Gem(id=3, type=SUN_TYPE))
    b3.set_gem((2, 3), Gem(id=90, type=-1, is_rock=True))
    step3 = b3.find_match_step(DOWN)
    check_eq("el sol no rompe la roca lejana de su lane (la cemí sí)",
             [p for p, _ in step3.rocks_broken], [])
    # Nunca con la cemí a la vez, en ningún sentido.
    b = Board(); b.begin_fight(is_boss=False)
    check_eq("siembra el sol en spawn (cupo 1)",
             (b.spawn_sun(DOWN, 0, first_line=False, next_id=1) is not None,
              b.sun_count(), b.cemi_count()), (True, 1, 0))
    check_eq("con el sol en tablero, la cemí no se siembra",
             b.spawn_cemi(DOWN, 1, first_line=False, next_id=2), None)
    b.clear(b.find_matches())
    b2 = Board(); b2.begin_fight(is_boss=False)
    b2.spawn_cemi(DOWN, 0, first_line=False, next_id=1)
    check_eq("con la cemí en tablero, el sol no se siembra",
             b2.spawn_sun(DOWN, 1, first_line=False, next_id=2), None)
    check_eq("el sol nunca sale en la primera línea",
             Board().spawn_sun(DOWN, 0, first_line=True, next_id=1), None)
    # Cupo por pelea: 1 en spawns, 2 en bosses.
    b.clear({(b.all_gems()[0][0])})
    check_eq("cupo de sol en spawn agotado tras 1 siembra",
             b.spawn_sun(DOWN, 1, first_line=False, next_id=10), None)
    bb = Board(); bb.begin_fight(is_boss=True)
    bb.spawn_sun(DOWN, 0, first_line=False, next_id=1)
    bb.clear({(bb.all_gems()[0][0])})
    check_eq("en jefe caben 2 soles por pelea",
             bb.spawn_sun(DOWN, 1, first_line=False, next_id=2) is not None, True)
    check_eq("tercer sol en jefe: no",
             bb.spawn_sun(DOWN, 2, first_line=False, next_id=3), None)
    # No farmeable: se va con la siguiente línea, sin costar.
    b = Board()
    b.set_gem((0, 0), Gem(id=7, type=SUN_TYPE))
    b.set_gem((1, 0), Gem(id=8, type=0))
    r = b.insert_line(DOWN, [0, 1, 2, 3, 4, 0], next_id=100)
    check_eq("el sol se va con la línea: en sun_removed, fuera, sin costar",
             (r.sun_removed, b.sun_count(), r.expelled), ([7], 0, []))
    # La copia conserva los contadores del sol (el hint no lo farmea).
    b = Board(); b.begin_fight(is_boss=True)
    b.spawn_sun(DOWN, 0, first_line=False, next_id=1)
    c = b.copy()
    check_eq("copia del tablero: contadores de sol intactos",
             (c.sun_spawned_this_fight, c.sun_is_boss_fight), (1, True))
    # La cemí queda como está: 40, +2 Corazón, rompe rocas.
    check_eq("cemí intacta: 40 perforante, +2 cargas",
             (C.CEMI_DAMAGE, C.CEMI_HEART_CHARGE), (40, 2))

    # --- Liberación automática + reintento rápido ---
    pr = C.GameProgress()
    check_eq("sin liberar, no hay liberación automática (None, sin selección)",
             pr.auto_liberation(1), None)
    for n in range(1, 12):
        pr.liberate_node(n)
    check_eq("al derrotar al boss: directo a su entrada del Bestiario",
             (pr.auto_liberation(1).name if pr.auto_liberation(1) else None,
              pr.auto_liberation(1).info_line if pr.auto_liberation(1) else None),
             ("Juey Enredado",
              "Cangrejo de tierra que vive en cuevas que excava en la costa y sale de noche a comer."))
    check("no existe ningún estado de 'seleccionar animal a liberar'",
          not hasattr(C.GameProgress, "select_liberation")
          and not hasattr(C, "LiberationChoice"))
    ctx = C.GameProgress.retry_context(23, "hard", False)
    check_eq("reintento rápido: mismo nodo, misma dificultad, sin mapa",
             (ctx.node, ctx.difficulty, ctx.is_daily), (23, "hard", False))
    ctxd = C.GameProgress.retry_context(49, "normal", True)
    check_eq("reintento del diario: mismo nodo y mismo día",
             (ctxd.node, ctxd.is_daily), (49, True))

    # --- EL BOSS TE MIRA (solo la sugerencia 3) ---
    check_eq("nodo grande, sin liberar: corrupto en sombra, ojos violetas",
             [C.BestiaryEntry.big_node_art(n, False) for n in (1, 2, 3, 4, 5)],
             [("bestiario-juey", "sombra-ojos-violetas"),
              ("bestiario-guaba", "sombra-ojos-violetas"),
              ("bestiario-culebron", "sombra-ojos-violetas"),
              ("bestiario-mucaro", "sombra-ojos-violetas"),
              ("bestiario-sapo", "sombra-ojos-violetas")])
    check_eq("nodo grande, liberado: mismo nodo, versión sana",
             [C.BestiaryEntry.big_node_art(n, True) for n in (1, 2, 3, 4, 5)],
             [("juey-sano", "sano"), ("guaba-sana", "sano"),
              ("culebron-sano", "sano"), ("mucaro-sano", "sano"),
              ("sapo-sano", "sano")])
    check_eq("el arte del nodo grande cambia al liberar (sin texto extra)",
             (C.GameProgress().big_node_art(1),
              C.GameProgress(nodes_liberated={11}).big_node_art(1),
              C.GameProgress(liberated={1}).big_node_art(1)),
             (("bestiario-juey", "sombra-ojos-violetas"),
              ("juey-sano", "sano"),
              ("juey-sano", "sano")))
    check_eq("sin jefe 6 ni pelea final contra El Quebrantador en este build",
             (len(C.LEVELS), C.spec(6), C.chaos_spec(6)), (5, None, None))

    # --- Versión 0.7.0 y puerta de calidad de los menús ---
    yml = (root / "project.yml").read_text()
    check_eq("project.yml: 0.8.0 / build 12",
             ('MARKETING_VERSION: "0.8.0"' in yml,
              'CURRENT_PROJECT_VERSION: "12"' in yml), (True, True))
    integ = (root / "tools" / "INTEGRACION-070.md").read_text()
    check("INTEGRACION-070: puerta de calidad de menús (no se sube si un menú se ve viejo)",
          "no se sube" in integ and "se corrige primero" in integ)
    check("INTEGRACION-070: rediseño a pantalla completa, 4 botones grandes, 4 gravedades, maquetas",
          all(frase in integ for frase in
              ["pantalla completa", "4 botones grandes", "4 gravedades", "maquetas"]))
    check("INTEGRACION-070: IPA Boriken-0.7.0.ipa",
          "Boriken-0.7.0.ipa" in integ)
    check("cero '45' como daño del sol en la lógica (25, William lo bajó)",
          C.SUN_DAMAGE == 25)
    swift_todo = ""
    for _f in (root / "ProyectoGravedad").glob("*.swift"):
        swift_todo += _f.read_text()
    check("cero 'croa' en el código Swift (Kukú dice 'co-quí')",
          "croa" not in swift_todo.lower())
    sin_comentarios = "\n".join(
        linea.split("//")[0] for linea in swift_todo.splitlines())
    check("'Modo Caos' no existe como modo (solo se niega en comentarios)",
          "modo caos" not in sin_comentarios.lower())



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
    test_060()
    test_070()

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
