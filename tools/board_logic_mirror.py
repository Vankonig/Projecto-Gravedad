"""Espejo en Python de la lógica pura del tablero de «Borikén».

(Nació como Proyecto Gravedad; la beta 0.2.0 suma rocas y raíces.)

IMPORTANTE — SINCRONÍA:
    Este archivo espeja función por función ``BoardLogic.swift`` (la lógica
    pura del prototipo iOS de Vankonig Studios). Existe porque en la máquina
    de desarrollo (Linux) no hay toolchain de Swift, y así la lógica se puede
    probar de verdad con ``tools/test_logic.py``.

    Si cambia una regla en ``BoardLogic.swift``, hay que cambiarla aquí (y al
    revés) en el mismo commit. Si los dos archivos divergen, estas pruebas
    dejan de decir nada sobre el juego real.

Especificación espejada:
    - Tablero de 6 columnas (x = 0..5, de izquierda a derecha del aparato)
      por 8 filas (y = 0..7, de abajo a arriba del aparato). Las coordenadas
      son del APARATO, no de la pantalla girada: girar el teléfono cambia la
      gravedad, no las coordenadas.
    - Cada celda está vacía (``None``) o tiene una gema con id único entero
      y tipo 0..4.
    - Gravedad: down (0,-1), up (0,+1), left (-1,0), right (+1,0).
      Orden en sentido horario en pantalla: [down, left, up, right].
    - Una «lane» (carril) es una columna si la gravedad es vertical, o una
      fila si es horizontal, con sus posiciones ordenadas desde el borde de
      la gravedad hacia el borde opuesto.
    - Una línea nueva SIEMPRE entra: si una lane estaba llena, su gema del
      borde contrario sale expulsada (ver ``insert_line``; los corazones
      que eso cuesta son de la escena, no de esta lógica pura).

Sin dependencias externas; solo biblioteca estándar.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

# Dimensiones del tablero, en coordenadas del aparato.
WIDTH = 6    # columnas: x = 0..5
HEIGHT = 8   # filas:    y = 0..7
GEM_TYPES = 5  # tipos de gema válidos: 0..4

# Una posición del tablero: (x, y).
Position = tuple[int, int]


class Gravity(Enum):
    """Dirección de la gravedad, con su vector (dx, dy).

    El vector apunta HACIA donde caen las gemas: con ``down`` caen hacia
    y = 0, con ``left`` hacia x = 0, etc.
    """

    DOWN = (0, -1)
    UP = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

    @property
    def vector(self) -> Position:
        return self.value

    @property
    def is_vertical(self) -> bool:
        return self in (Gravity.DOWN, Gravity.UP)


# Orden de las gravedades en sentido horario en pantalla.
# Girar el aparato 90° en sentido horario avanza un paso en esta lista
# (la gravedad, que en el mundo no se mueve, pasa a apuntar a la izquierda
# del aparato, etc.). Es cíclica: después de RIGHT vuelve DOWN.
CLOCKWISE_ORDER: list[Gravity] = [
    Gravity.DOWN,
    Gravity.LEFT,
    Gravity.UP,
    Gravity.RIGHT,
]


@dataclass(frozen=True)
class Gem:
    """Una gema: identidad estable (para animarla) y tipo (para los matches).

    Es inmutable a propósito: las gemas se mueven de celda, nunca cambian
    de id ni de tipo.
    """

    id: int
    type: int
    is_rock: bool = False  # roca del juey: tipo -1, cae y la empuja la línea


@dataclass(frozen=True)
class LineResult:
    """Espejo de ``LineResult`` en Swift: qué entró y qué salió expulsado.

    ``new_ids`` son los ids creados, en orden de lanes. ``expelled`` trae
    una entrada ``(posición, gema)`` por cada lane que estaba llena —la
    posición es el borde contrario a la gravedad, de donde la escena
    anima la salida—, también en orden de lanes. Vacío y vacío significa
    que ``types`` no traía una entrada por lane y no entró ninguna línea.
    """

    new_ids: list[int]
    expelled: list[tuple[Position, Gem]]


def in_bounds(pos: Position) -> bool:
    """¿Está la posición dentro del tablero 6x8?"""
    x, y = pos
    return 0 <= x < WIDTH and 0 <= y < HEIGHT


def lanes(gravity: Gravity) -> list[list[Position]]:
    """Carriles del tablero para una gravedad, en orden fijo.

    - Gravedad vertical: una lane por columna x (x ascendente), con las
      posiciones desde el borde de la gravedad hacia el opuesto
      (down: y = 0..7; up: y = 7..0).
    - Gravedad horizontal: una lane por fila y (y ascendente), igual
      (left: x = 0..5; right: x = 5..0).

    El orden de las lanes y el de las posiciones dentro de cada lane es
    parte de la especificación: ``insert_line`` recibe los tipos en este
    orden y asigna los ids nuevos en este orden.
    """
    if gravity is Gravity.DOWN:
        return [[(x, y) for y in range(HEIGHT)] for x in range(WIDTH)]
    if gravity is Gravity.UP:
        return [[(x, y) for y in reversed(range(HEIGHT))] for x in range(WIDTH)]
    if gravity is Gravity.LEFT:
        return [[(x, y) for x in range(WIDTH)] for y in range(HEIGHT)]
    if gravity is Gravity.RIGHT:
        return [[(x, y) for x in reversed(range(WIDTH))] for y in range(HEIGHT)]
    raise ValueError(f"gravedad desconocida: {gravity!r}")  # inalcanzable


def depth(gravity: Gravity) -> int:
    """Longitud de cada lane: 8 si la gravedad es vertical, 6 si horizontal.

    Ojo con la asimetría: en horizontal las lanes son más cortas (6) pero
    hay más (8), así que una línea nueva mete 8 gemas en lanes de 6.
    """
    return HEIGHT if gravity.is_vertical else WIDTH


class Board:
    """El tablero 6x8 y todas las operaciones puras sobre él.

    ``cells[x][y]`` es ``None`` (vacío) o una ``Gem``. Ninguna operación
    sabe nada de pantalla, tiempo, puntuación ni aleatoriedad: quien llama
    decide cuándo entra una línea y de qué tipos.
    """

    def __init__(self) -> None:
        self.cells: list[list[Gem | None]] = [
            [None] * HEIGHT for _ in range(WIDTH)
        ]
        self.rooted_ids: set[int] = set()  # gemas enredadas (guabá)

    # ------------------------------------------------------------------
    # Acceso básico (ayudas; en Swift serían el subscript del tablero)
    # ------------------------------------------------------------------

    def gem_at(self, pos: Position) -> Gem | None:
        x, y = pos
        return self.cells[x][y]

    def set_gem(self, pos: Position, gem: Gem | None) -> None:
        x, y = pos
        self.cells[x][y] = gem

    def all_gems(self) -> list[tuple[Position, Gem]]:
        """Todas las gemas con su posición, en orden x y luego y."""
        return [
            ((x, y), self.cells[x][y])
            for x in range(WIDTH)
            for y in range(HEIGHT)
            if self.cells[x][y] is not None
        ]

    def gem_count(self) -> int:
        return len(self.all_gems())

    def rock_count(self) -> int:
        return sum(1 for _, g in self.all_gems() if g.is_rock)

    def playable_gem_count(self) -> int:
        return self.gem_count() - self.rock_count()

    def is_rooted(self, gem_id: int) -> bool:
        return gem_id in self.rooted_ids

    def snapshot(self) -> tuple:
        """Foto inmutable del tablero, para comparar «antes / después»."""
        return tuple(tuple(column) for column in self.cells)

    # ------------------------------------------------------------------
    # Gravedad
    # ------------------------------------------------------------------

    def settle(self, gravity: Gravity) -> set[int]:
        """Deja caer todas las gemas en la dirección de la gravedad.

        En cada lane recoge las gemas en orden (desde el borde de la
        gravedad), las recoloca compactadas desde ese borde preservando
        el orden, y deja el resto vacío. No se crea ni se destruye ninguna
        gema, y ninguna cambia de lane.

        Devuelve el conjunto de ids que cambiaron de posición (lo que la
        capa de presentación necesita para animar la caída).
        """
        moved: set[int] = set()
        for lane in lanes(gravity):
            # Gemas de la lane en orden desde el borde de la gravedad,
            # recordando de dónde venía cada una.
            present = [
                (pos, self.gem_at(pos))
                for pos in lane
                if self.gem_at(pos) is not None
            ]
            for pos in lane:
                self.set_gem(pos, None)
            for target, (origin, gem) in zip(lane, present):
                self.set_gem(target, gem)
                if target != origin:
                    moved.add(gem.id)
        return moved

    def lane_heights(self, gravity: Gravity) -> list[int]:
        """Número de gemas por lane, en el orden de ``lanes(gravity)``.

        Cuenta gemas, no «altura hasta la más alta»: con huecos dentro,
        una lane con 3 gemas mide 3. Por eso ``insert_line`` hace settle
        antes de mirar si algo está lleno.
        """
        return [
            sum(1 for pos in lane if self.gem_at(pos) is not None)
            for lane in lanes(gravity)
        ]

    # ------------------------------------------------------------------
    # Matches
    # ------------------------------------------------------------------

    def find_matches(self) -> set[Position]:
        """Posiciones que forman parte de alguna racha de 3+ del mismo tipo.

        Rachas horizontales (misma y, x consecutivas) y verticales
        (misma x, y consecutivas). Devuelve la UNIÓN de todas: una L o una
        T cuenta todas sus gemas una sola vez, y una racha de 4 o 5 cuenta
        entera. Un hueco o un tipo distinto rompen la racha. La gravedad
        no interviene: los matches son del tablero, no de la orientación.
        """
        matched: set[Position] = set()

        def scan(line: list[Position]) -> None:
            run: list[Position] = []
            run_type: int | None = None
            for pos in line + [None]:  # None final: cierra la última racha
                gem = self.gem_at(pos) if pos is not None else None
                if gem is not None and gem.is_rock:
                    gem = None  # la roca rompe la racha, nunca hace match
                if gem is not None and gem.type == run_type:
                    run.append(pos)
                    continue
                if len(run) >= 3:
                    matched.update(run)
                run = [pos] if gem is not None else []
                run_type = gem.type if gem is not None else None

        for y in range(HEIGHT):  # horizontales, fila a fila
            scan([(x, y) for x in range(WIDTH)])
        for x in range(WIDTH):   # verticales, columna a columna
            scan([(x, y) for y in range(HEIGHT)])
        return matched

    def clear(self, positions) -> None:
        """Vacía las celdas indicadas (las gemas que hubiera desaparecen)."""
        for pos in positions:
            gem = self.gem_at(pos)
            if gem is not None:
                self.rooted_ids.discard(gem.id)
            self.set_gem(pos, None)

    # ------------------------------------------------------------------
    # Rocas (juey) y raíces (guabá) — espejo de BoardLogic.swift
    # La roca CAE con la gravedad y la empuja la línea; no se intercambia
    # ni hace match; se rompe con match pegado o poder; expulsada no
    # cuesta nada. Las raíces van con la gema, bloquean el dedo y se
    # sueltan todas al cambiar la gravedad.
    # ------------------------------------------------------------------

    def add_rocks(self, gravity, lane_indices, max_rocks, next_id):
        """Rocas sobre la pila en las lanes pedidas. Ids desde ``next_id``
        (en Swift los pone el tablero). Devuelve [(pos, roca), ...]."""
        self.settle(gravity)
        board_lanes = lanes(gravity)
        placed = []
        used = set()
        for i in lane_indices:
            if self.rock_count() >= max_rocks or not (0 <= i < len(board_lanes)) or i in used:
                continue
            used.add(i)
            spot = next((q for q in board_lanes[i] if self.gem_at(q) is None), None)
            if spot is None:
                continue
            rock = Gem(id=next_id + len(placed), type=-1, is_rock=True)
            self.set_gem(spot, rock)
            placed.append((spot, rock))
        return placed

    def rocks_adjacent(self, positions) -> set:
        out = set()
        for x, y in positions:
            for q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if in_bounds(q):
                    g = self.gem_at(q)
                    if g is not None and g.is_rock:
                        out.add(q)
        return out

    def break_rocks(self, positions):
        broken = []
        for pos in positions:
            g = self.gem_at(pos)
            if g is not None and g.is_rock:
                broken.append((pos, g))
                self.set_gem(pos, None)
        return broken

    def break_all_rocks(self):
        return self.break_rocks({pos for pos, g in self.all_gems() if g.is_rock})

    def root_gems(self, ids, max_rooted, min_free):
        by_id = {g.id: g for _, g in self.all_gems()}
        added = []
        for gem_id in ids:
            g = by_id.get(gem_id)
            if g is None or g.is_rock or gem_id in self.rooted_ids:
                continue
            if len(self.rooted_ids) >= max_rooted:
                break
            if self.playable_gem_count() - len(self.rooted_ids) <= min_free:
                break
            self.rooted_ids.add(gem_id)
            added.append(gem_id)
        return added

    def release_all_roots(self) -> set:
        had = set(self.rooted_ids)
        self.rooted_ids = set()
        return had

    def on_gravity_changed(self) -> set:
        return self.release_all_roots()

    # ------------------------------------------------------------------
    # Intercambios
    # ------------------------------------------------------------------

    def is_legal_swap(self, a: Position, b: Position, gravity: Gravity) -> bool:
        """¿Se puede intercambiar ``a`` con ``b`` con esta gravedad?

        Legal si ambas están dentro del tablero, son adyacentes
        ortogonales, y el eje del intercambio es PERPENDICULAR a la
        gravedad:

        - gravedad vertical   -> misma y, |dx| = 1 (se mueve en horizontal)
        - gravedad horizontal -> misma x, |dy| = 1 (se mueve en vertical)

        Nunca se puede empujar una gema a favor ni en contra de la gravedad;
        para eso está girar el aparato. El contenido no importa: intercambiar
        con un vacío en el eje permitido es legal (y luego la gema cae).
        """
        if not (in_bounds(a) and in_bounds(b)):
            return False
        (ax, ay), (bx, by) = a, b
        if gravity.is_vertical:
            return ay == by and abs(ax - bx) == 1
        return ax == bx and abs(ay - by) == 1

    def swap_block(self, a, b, gravity):
        """None si se puede; 'geometry' | 'rock' | 'roots' si no."""
        if not self.is_legal_swap(a, b, gravity):
            return "geometry"
        for pos in (a, b):
            g = self.gem_at(pos)
            if g is not None:
                if g.is_rock:
                    return "rock"
                if g.id in self.rooted_ids:
                    return "roots"
        return None

    def can_swap(self, a, b, gravity) -> bool:
        return self.swap_block(a, b, gravity) is None

    def swap(self, a: Position, b: Position) -> None:
        """Intercambia el contenido de dos celdas, sin validar nada.

        La legalidad se comprueba antes con ``is_legal_swap``; esta función
        solo mueve contenidos (incluidos vacíos).
        """
        gem_a, gem_b = self.gem_at(a), self.gem_at(b)
        self.set_gem(a, gem_b)
        self.set_gem(b, gem_a)

    # ------------------------------------------------------------------
    # Línea nueva y expulsiones
    # ------------------------------------------------------------------

    def insert_line(
        self, gravity: Gravity, types: list[int], next_id: int
    ) -> LineResult:
        """Mete una línea de gemas nuevas por el borde de la gravedad.

        ``types`` trae una entrada por lane (6 si la gravedad es vertical,
        8 si es horizontal), en el orden de ``lanes(gravity)``.

        1. Primero settle: la línea entra sobre un tablero compactado.
        2. Si ``types`` no trae exactamente una entrada por lane, devuelve
           un ``LineResult`` vacío sin mutar nada más allá de ese settle
           (igual que el ``guard`` de Swift: no es un error, es no hacer
           nada).
        3. La línea SIEMPRE entra. En cada lane las gemas existentes se
           desplazan una celda en contra de la gravedad y la gema nueva
           ocupa el borde de la gravedad. Si la lane estaba llena (altura
           == depth), ese desplazamiento echa fuera a la gema del borde
           contrario: se recoge antes en ``expelled``, con su posición.

        DESBORDE — la decisión de diseño que estas pruebas descubrieron:
        «lane llena = fin del juego» es incompatible con girar. La fila del
        suelo casi siempre está completa y al girar 90° se convierte en una
        lane llena por definición, así que morirías en la siguiente línea
        con el tablero casi vacío y girar (la mecánica estrella) sería una
        trampa. Regla actual: la expulsada cuesta un corazón, pero eso lo
        cobra la escena (empieza con 10, cada escalón de cadena x2 o más
        devuelve uno hasta 10, y a cero tras resolver, fin); esta lógica
        pura solo dice qué entró y qué salió.

        Los ids nuevos son consecutivos desde ``next_id``, en orden de
        lanes. (En Swift el tablero lleva su propio ``nextID`` interno;
        aquí lo pasa quien llama, para que las pruebas puedan sembrar
        tableros con ids arbitrarios.)
        """
        self.settle(gravity)
        board_lanes = lanes(gravity)
        if len(types) != len(board_lanes):
            return LineResult(new_ids=[], expelled=[])

        new_ids: list[int] = []
        expelled: list[tuple[Position, Gem]] = []
        for index, (lane, gem_type) in enumerate(zip(board_lanes, types)):
            # Como en Swift: altura >= longitud de la lane (tras el settle
            # no puede pasar de ahí) y gema en el borde contrario.
            far_gem = self.gem_at(lane[-1])
            if (sum(1 for pos in lane if self.gem_at(pos) is not None) >= len(lane)
                    and far_gem is not None):
                expelled.append((lane[-1], far_gem))
                self.rooted_ids.discard(far_gem.id)
            # Desplazar en contra de la gravedad: la posición i recibe lo
            # que había en la i-1. Se recorre desde el fondo para no pisar
            # gemas aún sin mover. Si la lane estaba llena, este
            # desplazamiento es el que echa fuera a la expulsada.
            for i in range(len(lane) - 1, 0, -1):
                self.set_gem(lane[i], self.gem_at(lane[i - 1]))
            new_gem = Gem(id=next_id + index, type=gem_type)
            self.set_gem(lane[0], new_gem)
            new_ids.append(new_gem.id)
        return LineResult(new_ids=new_ids, expelled=expelled)

    # ------------------------------------------------------------------
    # Resolución de cadenas (referencia para pruebas)
    # ------------------------------------------------------------------

    def resolve_chains(self, gravity: Gravity) -> list[tuple[int, int]]:
        """Resuelve matches y caídas hasta que el tablero queda estable.

        Repite find_matches -> clear -> settle contando cadenas: la primera
        limpieza es la cadena 1, la que provoca la caída siguiente la 2, y
        así. Devuelve ``[(cadena, nº de gemas limpiadas), ...]``, vacío si
        no había ningún match.

        No entra ninguna gema nueva durante la resolución, así que siempre
        termina. Nota: si no hay matches no hace settle — quien llama
        asienta el tablero antes si lo necesita (tras un swap o un giro).
        """
        chains: list[tuple[int, int]] = []
        while True:
            matched = self.find_matches()
            if not matched:
                return chains
            self.clear(matched)
            self.settle(gravity)
            chains.append((len(chains) + 1, len(matched)))
