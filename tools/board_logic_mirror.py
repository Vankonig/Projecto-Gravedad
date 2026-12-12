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
GEM_TYPES = 5  # tipos de gema válidos: 0..4 (la cemí es el tipo 5, 0.6.0)
CEMI_TYPE = 5
MAX_CEMI_ON_BOARD = 1
# 0.7.0, SOL (Piedra del Sol taíno): tipo 6, disco con rayos, sin cara.
SUN_TYPE = 6
MAX_SUN_ON_BOARD = 1
MAX_MUDDIED = 8
MIN_FREE_GEMS_MUD = 8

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
    cemi_removed: list[int] = None  # cemís que se fueron con la línea (0.6.0)
    sun_removed: list[int] = None  # soles que se fueron con la línea (0.7.0)

    def __post_init__(self):
        if self.cemi_removed is None:
            object.__setattr__(self, "cemi_removed", [])
        if self.sun_removed is None:
            object.__setattr__(self, "sun_removed", [])


# --- 0.4.0: formas reales, especiales automáticos y hint ---
# Fuentes de una gema cobrada en un escalón. Una gema se cobra UNA vez:
# matched manda sobre blasted, y blasted sobre swept si dos especiales
# se solapan.
MATCHED, SWEPT, BLASTED = "matched", "swept", "blasted"
LANE_CLEAR, HEART_BLAST = "laneClear", "heartBlast"


@dataclass(frozen=True)
class MatchRun:
    """Racha maximal de 3+ del mismo tipo, en un solo eje."""

    type: int
    cells: tuple  # ordenadas a lo largo del eje de la racha
    is_horizontal: bool


@dataclass(frozen=True)
class MatchSpecial:
    """Especial automático de un escalón (sin gema guardada ni botón).

    ``affected`` es la lane entera (rayo) o el 3x3 recortado al tablero
    (corazón), haya lo que haya dentro: es lo que la escena dibuja.
    """

    kind: str          # LANE_CLEAR | HEART_BLAST
    type: int
    anchor: Position
    affected: frozenset
    longest_run: int
    is_intersection: bool  # T/L/cruz: dos rachas que comparten celda


@dataclass(frozen=True)
class ClearedGem:
    pos: Position
    gem: Gem
    source: str        # MATCHED | SWEPT | BLASTED


@dataclass(frozen=True)
class MatchStep:
    """Un escalón completo ya resuelto EN PAPEL: el tablero no se toca.

    La escena cobra los efectos, anima ``cleared``/``specials``/
    ``rocks_broken``, y solo entonces limpia y asienta. Las gemas
    barridas o explotadas NO disparan formas nuevas en este escalón
    (cero recursión); si la caída deja otra forma, es el escalón
    siguiente de la cadena, como siempre.
    """

    runs: tuple
    matched: frozenset
    specials: tuple
    cleared: tuple       # ClearedGem, orden (y, x), sin repetidas
    rocks_broken: tuple  # (pos, roca), orden (y, x)
    cemi_cleared: int = 0
    cemi_lane_roots: frozenset = frozenset()
    cemi_lane_mud: frozenset = frozenset()
    # 0.7.0, SOL: soles cobrados (0 o 1). Limpia TODO el lodo y TODA la
    # oscuridad; no rompe rocas ni suelta raíces.
    sun_cleared: int = 0

    @property
    def is_empty(self) -> bool:
        return not self.matched

    @property
    def cleared_positions(self) -> set:
        return {c.pos for c in self.cleared}

    @property
    def lane_clears(self) -> int:
        return sum(1 for s in self.specials if s.kind == LANE_CLEAR)

    @property
    def heart_blasts(self) -> int:
        return sum(1 for s in self.specials if s.kind == HEART_BLAST)


@dataclass(frozen=True)
class SwapHint:
    a: Position
    b: Position
    matched_count: int
    cleared_count: int
    special_count: int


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
        self.muddy_ids: set[int] = set()   # gemas embarradas (sapo, 0.6.0)
        self.cemi_spawned_this_fight: int = 0
        self.cemi_is_boss_fight: bool = False
        # 0.7.0, SOL: contadores del sol (nunca con la cemí a la vez).
        self.sun_spawned_this_fight: int = 0
        self.sun_is_boss_fight: bool = False

    def cemi_count(self) -> int:
        return sum(1 for _, g in self.all_gems() if g.type == CEMI_TYPE)

    def sun_count(self) -> int:
        return sum(1 for _, g in self.all_gems() if g.type == SUN_TYPE)

    @property
    def special_on_board(self) -> bool:
        return self.cemi_count() > 0 or self.sun_count() > 0

    def is_muddy(self, gem_id: int) -> bool:
        return gem_id in self.muddy_ids

    def begin_fight(self, is_boss: bool) -> None:
        self.cemi_spawned_this_fight = 0
        self.cemi_is_boss_fight = is_boss
        self.sun_spawned_this_fight = 0
        self.sun_is_boss_fight = is_boss

    @property
    def cemi_spawn_limit_this_fight(self) -> int:
        return 2 if self.cemi_is_boss_fight else 1

    @property
    def sun_spawn_limit_this_fight(self) -> int:
        return 2 if self.sun_is_boss_fight else 1

    def spawn_cemi(self, gravity, lane_index: int, first_line: bool,
                   next_id: int):
        """Siembra una cemí en la lane pedida, o None si no se puede:
        nunca en la primera línea, nunca si ya hay una, nunca si se acabó
        el cupo de la pelea (1 en spawns, 2 en bosses), nunca en lane llena.
        Id desde ``next_id`` (en Swift lo pone el tablero)."""
        if (first_line or self.cemi_count() >= MAX_CEMI_ON_BOARD
                or self.cemi_spawned_this_fight >= self.cemi_spawn_limit_this_fight
                or self.sun_count() > 0):  # 0.7.0: nunca con el sol
            return None
        self.settle(gravity)
        board_lanes = lanes(gravity)
        if not (0 <= lane_index < len(board_lanes)):
            return None
        spot = next((q for q in board_lanes[lane_index]
                     if self.gem_at(q) is None), None)
        if spot is None:
            return None
        cemi = Gem(id=next_id, type=CEMI_TYPE)
        self.set_gem(spot, cemi)
        self.cemi_spawned_this_fight += 1
        return (spot, cemi)

    def spawn_sun(self, gravity, lane_index: int, first_line: bool,
                  next_id: int):
        """Siembra un sol en la lane pedida, o None si no se puede:
        nunca en la primera línea, nunca si ya hay uno, nunca si hay
        una cemí (las dos especiales nunca coinciden), nunca si se acabó
        el cupo de la pelea (1 en spawns, 2 en bosses), nunca en lane llena."""
        if (first_line or self.sun_count() >= MAX_SUN_ON_BOARD
                or self.sun_spawned_this_fight >= self.sun_spawn_limit_this_fight
                or self.cemi_count() > 0):
            return None
        self.settle(gravity)
        board_lanes = lanes(gravity)
        if not (0 <= lane_index < len(board_lanes)):
            return None
        spot = next((q for q in board_lanes[lane_index]
                     if self.gem_at(q) is None), None)
        if spot is None:
            return None
        sun = Gem(id=next_id, type=SUN_TYPE)
        self.set_gem(spot, sun)
        self.sun_spawned_this_fight += 1
        return (spot, sun)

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
            # 0.6.0, CEMÍ COMODÍN: la cemí (tipo 5) adopta el tipo de la
            # racha. Vale con 3+ celdas y al menos 2 gemas de verdad iguales.
            run: list[Position] = []
            run_type: int | None = None
            run_real = 0
            for pos in line + [None]:  # None final: cierra la última racha
                gem = self.gem_at(pos) if pos is not None else None
                if gem is not None and gem.is_rock:
                    gem = None  # la roca rompe la racha, nunca hace match
                if gem is not None and gem.type in (CEMI_TYPE, SUN_TYPE):
                    run.append(pos)  # 0.7.0: el sol es comodín como la cemí
                    continue
                if gem is not None and (run_type is None or gem.type == run_type):
                    run_type = gem.type
                    run.append(pos)
                    run_real += 1
                    continue
                if len(run) >= 3 and run_real >= 2:
                    matched.update(run)
                if gem is not None:
                    run, run_type, run_real = [pos], gem.type, 1
                else:
                    run, run_type, run_real = [], None, 0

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
                self.muddy_ids.discard(gem.id)
            self.set_gem(pos, None)

    def copy(self) -> "Board":
        """Copia independiente (celdas, raíces, lodo y cemí), para simular."""
        other = Board()
        other.cells = [list(column) for column in self.cells]
        other.rooted_ids = set(self.rooted_ids)
        other.muddy_ids = set(self.muddy_ids)
        other.cemi_spawned_this_fight = self.cemi_spawned_this_fight
        other.cemi_is_boss_fight = self.cemi_is_boss_fight
        other.sun_spawned_this_fight = self.sun_spawned_this_fight
        other.sun_is_boss_fight = self.sun_is_boss_fight
        return other

    def find_runs(self) -> list:
        """Rachas maximales de 3+ en ambos ejes (la FORMA, no la unión).

        Orden fijo: primero horizontales (y ascendente), luego verticales
        (x ascendente). Una racha de 5 es UNA racha de 5, nunca un 3+2.
        """
        runs = []

        def scan(line, horizontal):
            run, run_type, run_real = [], None, 0
            for pos in line + [None]:
                gem = self.gem_at(pos) if pos is not None else None
                if gem is not None and gem.is_rock:
                    gem = None
                if gem is not None and gem.type in (CEMI_TYPE, SUN_TYPE):
                    run.append(pos)  # 0.7.0: el sol es comodín como la cemí
                    continue
                if gem is not None and (run_type is None or gem.type == run_type):
                    run_type = gem.type
                    run.append(pos)
                    run_real += 1
                    continue
                if len(run) >= 3 and run_real >= 2:
                    runs.append(MatchRun(run_type, tuple(run), horizontal))
                if gem is not None:
                    run, run_type, run_real = [pos], gem.type, 1
                else:
                    run, run_type, run_real = [], None, 0

        for y in range(HEIGHT):
            scan([(x, y) for x in range(WIDTH)], True)
        for x in range(WIDTH):
            scan([(x, y) for y in range(HEIGHT)], False)
        return runs

    def find_match_step(self, gravity: Gravity) -> MatchStep:
        """El escalón de combate 0.4.0, con especiales automáticos.

        REGLAS EXACTAS (sustituyen el viejo «4+ del mismo color en el
        escalón, la extra vale doble»: ahora manda la forma real, así que
        dos matches de 3 rojas separados son dos matches de 3, sin bonus):

        - Las rachas que comparten una celda forman UNA figura (T, L, cruz).
        - Figura con una racha de 5+  -> CORAZÓN: explota solo, 3x3
          alrededor del ancla. Una sola explosión por figura aunque sea
          una cruz de 5+5.
        - Si no, figura con racha de 4 O con cruce (T/L de 3+3) -> RAYO:
          limpia la LANE ENTERA del ancla en dirección de la gravedad
          (la columna si la gravedad es vertical, la fila si es lateral;
          da igual que la racha fuera paralela o perpendicular). Un solo
          rayo por figura: un 4+3 en T no dispara dos.
        - Racha de 3 sola -> match normal.
        - ANCLA: la celda del cruce si lo hay (si hubiera varias, la
          primera en orden (y, x)); si no, la celda central de la racha
          en el índice (n-1)//2 de su eje (4 -> la 2ª, 5 -> la 3ª,
          6 -> la 3ª, contando desde x/y menor).
        - Figuras separadas del mismo escalón disparan a la vez, calculado
          todo sobre la foto original: las gemas barridas/explotadas se
          cobran una vez (matched > blasted > swept) y no crean formas
          nuevas en este escalón. Cero recursión y cero doble cobro.
        - Rocas: se rompen las pegadas (ortogonal) a una celda de match,
          las que estén en la lane del rayo y las del 3x3 del corazón.
          Una roca pegada solo a una gema barrida fuera de la lane, no.
        - Raíces: una gema enredada cobrada (como sea) sale con sus
          raíces; el rayo no suelta raíces de gemas que no cobra.

        No muta el tablero.
        """
        runs = self.find_runs()
        matched = frozenset(p for r in runs for p in r.cells)

        # Figuras: rachas unidas por celdas compartidas (union-find simple).
        parent = list(range(len(runs)))

        def root(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i

        for i in range(len(runs)):
            for j in range(i + 1, len(runs)):
                if set(runs[i].cells) & set(runs[j].cells):
                    parent[root(j)] = root(i)
        figures = {}
        for i, run in enumerate(runs):
            figures.setdefault(root(i), []).append(run)

        board_lanes = lanes(gravity)
        specials = []
        for figure in figures.values():
            longest = max(len(r.cells) for r in figure)
            crosses = sorted(
                {p for r in figure for p in r.cells
                 if sum(p in q.cells for q in figure) >= 2},
                key=lambda p: (p[1], p[0]))
            if longest < 4 and len(figure) < 2:
                continue  # match de 3 de toda la vida
            if crosses:
                anchor = crosses[0]
            else:
                run = figure[0]  # sin cruce, la figura es una sola racha
                anchor = run.cells[(len(run.cells) - 1) // 2]
            if longest >= 5:
                ax, ay = anchor
                affected = frozenset(
                    (x, y) for x in range(ax - 1, ax + 2)
                    for y in range(ay - 1, ay + 2) if in_bounds((x, y)))
                kind = HEART_BLAST
            else:
                affected = frozenset(
                    next(lane for lane in board_lanes if anchor in lane))
                kind = LANE_CLEAR
            specials.append(MatchSpecial(
                kind, figure[0].type, anchor, affected, longest,
                bool(crosses)))
        specials.sort(key=lambda s: (s.anchor[1], s.anchor[0], s.kind))

        source = {p: MATCHED for p in matched}
        for kind, label in ((HEART_BLAST, BLASTED), (LANE_CLEAR, SWEPT)):
            for s in specials:
                if s.kind == kind:
                    for p in s.affected:
                        g = self.gem_at(p)
                        if g is not None and not g.is_rock and p not in source:
                            source[p] = label
        cleared = tuple(
            ClearedGem(p, self.gem_at(p), source[p])
            for p in sorted(source, key=lambda p: (p[1], p[0])))
        rock_positions = set(self.rocks_adjacent(set(matched)))
        for s in specials:
            rock_positions |= {p for p in s.affected
                               if (g := self.gem_at(p)) is not None and g.is_rock}
        rocks = tuple((p, self.gem_at(p))
                      for p in sorted(rock_positions, key=lambda p: (p[1], p[0])))
        # 0.7.0, SOL: soles cobrados (0 o 1); limpia TODO el lodo.
        sun_cleared = sum(1 for c in cleared if c.gem.type == SUN_TYPE)
        # 0.6.0, CEMÍ: rompe rocas de su lane y suelta raíces/lodo de su lane.
        cemi_positions = [c.pos for c in cleared if c.gem.type == CEMI_TYPE]
        cemi_roots: set = set()
        cemi_mud: set = set()
        if cemi_positions:
            all_rock_positions = set(rock_positions)
            for cemi_pos in cemi_positions:
                lane = next(l for l in board_lanes if cemi_pos in l)
                for q in lane:
                    g = self.gem_at(q)
                    if g is None:
                        continue
                    if g.is_rock:
                        all_rock_positions.add(q)
                    if g.id in self.rooted_ids:
                        cemi_roots.add(g.id)
                    if g.id in self.muddy_ids:
                        cemi_mud.add(g.id)
            rocks = tuple((p, self.gem_at(p))
                          for p in sorted(all_rock_positions,
                                          key=lambda p: (p[1], p[0])))
            return MatchStep(tuple(runs), matched, tuple(specials), cleared,
                             rocks, len(cemi_positions),
                             frozenset(cemi_roots), frozenset(cemi_mud),
                             sun_cleared)
        return MatchStep(tuple(runs), matched, tuple(specials), cleared, rocks,
                         sun_cleared=sun_cleared)

    def apply_match_step(self, step: MatchStep) -> None:
        """Limpia lo que el escalón ya cobró en papel: gemas y rocas.

        No asienta: la escena anima la caída con ``settle`` después.
        """
        self.clear(step.cleared_positions)
        self.break_rocks({p for p, _ in step.rocks_broken})
        self.release_roots(step.cemi_lane_roots)
        self.release_mud(step.cemi_lane_mud)
        if step.sun_cleared > 0:  # 0.7.0: el sol limpia TODO el lodo
            self.release_all_mud()

    def release_roots(self, ids) -> set:
        had = set(self.rooted_ids) & set(ids)
        self.rooted_ids -= had
        return had

    def release_mud(self, ids) -> set:
        had = set(self.muddy_ids) & set(ids)
        self.muddy_ids -= had
        return had

    def find_hint(self, gravity: Gravity):
        """Un swap legal que produce match, o None si no hay ninguno.

        Prueba cada pareja adyacente en el eje perpendicular (40 como
        mucho: barato de sobra para llamarlo al quedar quieto el tablero),
        con la legalidad completa (ni rocas ni raíces; el hueco sí vale),
        simula swap + settle en una copia — exactamente lo que hará el
        dedo, caída incluida — y se queda con el mejor: más especiales,
        luego más gemas de match, luego más cobradas, y a empate el
        primero en orden de barrido fijo (determinista). Si el tablero ya
        tiene matches sin resolver devuelve None: eso se resuelve, no se
        insinúa. No muta el tablero.
        """
        if self.find_matches():
            return None
        if gravity.is_vertical:
            pairs = [((x, y), (x + 1, y))
                     for y in range(HEIGHT) for x in range(WIDTH - 1)]
        else:
            pairs = [((x, y), (x, y + 1))
                     for x in range(WIDTH) for y in range(HEIGHT - 1)]
        best, best_key = None, None
        for a, b in pairs:
            if self.gem_at(a) is None and self.gem_at(b) is None:
                continue
            if not self.can_swap(a, b, gravity):
                continue
            trial = self.copy()
            trial.swap(a, b)
            trial.settle(gravity)
            step = trial.find_match_step(gravity)
            if step.is_empty:
                continue
            key = (len(step.specials), len(step.matched), len(step.cleared))
            if best_key is None or key > best_key:
                best_key = key
                best = SwapHint(a, b, len(step.matched), len(step.cleared),
                                len(step.specials))
        return best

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
        # 0.6.0: el cambio de gravedad suelta raíces (guabá) Y lodo (sapo).
        self.release_all_mud()
        return self.release_all_roots()

    def release_all_mud(self) -> set:
        had = set(self.muddy_ids)
        self.muddy_ids = set()
        return had

    def release_mud_adjacent(self, positions) -> set:
        """El lodo se suelta con un match ADYACENTE (ortogonal) a la gema
        embarrada. La escena lo llama al cerrar cada escalón."""
        freed: set = set()
        for x, y in positions:
            for q in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                if in_bounds(q):
                    g = self.gem_at(q)
                    if g is not None and g.id in self.muddy_ids:
                        freed.add(g.id)
        return self.release_mud(freed)

    def mud_gems(self, ids, max_muddied, min_free):
        by_id = {g.id: g for _, g in self.all_gems()}
        added = []
        for gem_id in ids:
            g = by_id.get(gem_id)
            if g is None or g.is_rock or gem_id in self.muddy_ids:
                continue
            if len(self.muddy_ids) >= max_muddied:
                break
            free = (self.playable_gem_count() - len(self.rooted_ids)
                    - len(self.muddy_ids))
            if free <= min_free:
                break
            self.muddy_ids.add(gem_id)
            added.append(gem_id)
        return added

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
                if g.id in self.muddy_ids:
                    return "mud"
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

        # 0.6.0, CEMÍ NO FARMEABLE: la cemí que no se rompió se va CON
        # esta línea, antes de que entre: no cuesta corazón ni se expulsa.
        # 0.7.0, SOL: lo mismo para el sol (no farmeable).
        removed_cemi = [g for _, g in self.all_gems() if g.type == CEMI_TYPE]
        removed_sun = [g for _, g in self.all_gems() if g.type == SUN_TYPE]
        for g in removed_cemi + removed_sun:
            self.rooted_ids.discard(g.id)
            self.muddy_ids.discard(g.id)
            pos = next(p for p, gem in self.all_gems() if gem.id == g.id)
            self.set_gem(pos, None)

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
        return LineResult(new_ids=new_ids, expelled=expelled,
                          cemi_removed=[g.id for g in removed_cemi],
                          sun_removed=[g.id for g in removed_sun])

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
