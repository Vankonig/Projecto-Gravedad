"""Espejo en Python de ``CombatLogic.swift`` (Borikén 0.5.0).

SINCRONÍA: mismos números y mismas reglas que el Swift, función por
función. Si cambia un número de balance en un sitio, cambia en el otro en
el mismo commit y se corre ``python3 tools/test_logic.py``. El porqué de
cada número (playtest de William de la 0.3.0: daño lento, nada de botones
para pegar, líneas más rápidas) y la tabla del modelo están comentados en
CombatLogic.swift y en tools/balance_040.py; aquí no se repiten para que
no diverjan dos explicaciones.

0.4.0 en una línea: TODO match pega solo, el Corazón se dispara solo al
llenarse, la amatista carga un multiplicador que se gasta solo en el
próximo Golpe de Gravedad que cobre, y la forma real manda (4/cruce =
rayo de lane, 5+ = corazón que explota; ver board_logic_mirror).

Colores (0.6.0): 0 roja pega duro · 1 azul solo pega · 2 verde pega +
escudo (1 por cada 3 verdes) + un poco de carga de Corazón, YA NO CURA ·
3 guanín pega atravesando el cristal y carga el Corazón · 4 amatista pega
y carga el multiplicador de gravedad · 5 cemí: 40 perforante + 2 cargas.
"""

from __future__ import annotations

from dataclasses import dataclass, field

# --- CombatBalance (TODOS los números; espejo exacto del Swift) ---
PLAYER_MAX_HP = 5  # 0.6.0: 10 CORAZONES ROJOS (el nombre se queda por la escena)

# Daño base por gema cobrada, sea match, barrida por el rayo o explotada.
DAMAGE_PER_GEM = {0: 5, 1: 3, 2: 3, 3: 3, 4: 3}
CEMI_DAMAGE = 40  # 0.6.0: William la bajó de 60; fijo, sin cadena ni multiplicador
CEMI_HEART_CHARGE = 2
# 0.7.0, SOL (Piedra del Sol taíno): 25 perforante (William lo bajó de 45:
# su valor es la limpieza, no el daño) + 1 escudo (tope 5). Sin cadena ni
# multiplicador, sin cargas de Corazón. Limpia TODO el lodo y la oscuridad.
SUN_DAMAGE = 25
SUN_HEAL = 1
SUN_ABILITY_WHEN_FULL = 15  # 0.9.3: vida llena -> carga de supers
KUKU_MAX_CHARGE = 32  # 0.9.5: 8 gemas (antes 30/3 = 10)
KUKU_CHARGE_PER_GEM = 4  # verdes y azules cobradas, cadena incluida
KUKU_GEMS_NEEDED = KUKU_MAX_CHARGE // KUKU_CHARGE_PER_GEM
KUKU_FLIGHT_SECONDS = 0.55
CHARGE_PER_GEM = 1              # guanín y amatista, 1 por gema

GRAVITY_HIT_PER_GEM = 4         # extra por CADA gema en un Golpe
LANE_CLEAR_DAMAGE = 12          # golpe plano del rayo, además de su lane
HEART_BLAST_DAMAGE = 36         # golpe plano del corazón de 5+, además del 3x3

HEART_COST = 10                  # cargas de guanín; se dispara SOLO
HEART_DAMAGE = 38               # atraviesa el cristal; rompe rocas y raíces

# Amatista: 3 cargas = x1.5, 6 = x2, 9 = x2.5 (tope). Se gastan solo las
# del umbral alcanzado, y solo si el Golpe cobra algo.
GRAVITY_CHARGE_MAX = 9
GRAVITY_MULTIPLIER_STEPS = ((9, 25), (6, 20), (3, 15))  # (cargas, décimas)

EXPELLED_DAMAGE = 1
EXPELLED_CAP_PER_LINE = 2  # 0.9.5 sugerencia 1


def expelled_hearts(gems_out):
    return min(EXPELLED_CAP_PER_LINE, max(0, gems_out) * EXPELLED_DAMAGE)             # 0.6.0: 1 CORAZÓN por gema expulsada (era 4 de 100)
LINE_GRACE_SECONDS = 3.0        # gracia Normal tras girar (era 3.5)
HARD_LINE_GRACE_SECONDS = 2.5   # gracia Hard tras girar
CHAOS_LINE_GRACE_SECONDS = 2.0  # 0.7.0, Caos: gracia tras giro de 2.0 s
TURN_TRANSITION_SECONDS = 0.30  # 0.8.8: giro más rápido (antes 0.42)
LATERAL_LINE_FACTOR = 1.5

MAX_ROCKS = 6
MAX_ROOTED = 8
MIN_FREE_GEMS = 8

# Cristal del culebrón: normal al 50% (hacia arriba, mínimo 1), guanín y
# Corazón enteros, Golpe de Gravedad al 150%. Girar es LA forma sin que
# lo demás sea cero ni el jefe papel (0.3.0: 40% / x2, y solo pegaba la roja).
BOSS_NORMAL_PERCENT = 50
BOSS_GRAVITY_PERCENT = 150

TELEGRAPH_SECONDS = 2.5
BOSS_TURN_WARNING_SECONDS = 3.0
BOSS_TURN_WINDOW_SECONDS = 6.0

# --- Mina Libre: un pelo más viva, misma forma y mismo récord ---
MINA_LINE_START = 5.5           # 0.6.0: era 7.0
MINA_LINE_FLOOR = 2.8           # 0.5.0: era 3.5
MINA_LINE_TIGHTEN_SECONDS = 60.0  # -1 s por minuto (era /50)

NORMAL, PIERCING, GRAVITY, HEART = "normal", "piercing", "gravity", "heart"
GEMS, LANE, BLAST = "gems", "laneClear", "heartBlast"


def line_interval(base: float, vertical: bool) -> float:
    return base if vertical else base * LATERAL_LINE_FACTOR


def mina_line_interval(elapsed: float, vertical: bool) -> float:
    base = max(MINA_LINE_FLOOR,
               MINA_LINE_START - max(0.0, elapsed) / MINA_LINE_TIGHTEN_SECONDS)
    return line_interval(base, vertical)


def damage_taken(raw: int, kind: str, boss_shield: bool) -> int:
    """Lo que entra tras el cristal. Redondeo hacia arriba: nunca cero."""
    if raw <= 0:
        return 0
    if not boss_shield:
        return raw
    if kind == NORMAL:
        return max(1, (raw * BOSS_NORMAL_PERCENT + 99) // 100)
    if kind == GRAVITY:
        return (raw * BOSS_GRAVITY_PERCENT + 99) // 100
    return raw  # guanín (piercing) y Corazón atraviesan entero


def gravity_multiplier_tenths(charge: int) -> int:
    for needed, tenths in GRAVITY_MULTIPLIER_STEPS:
        if charge >= needed:
            return tenths
    return 10


def gravity_multiplier_cost(charge: int) -> int:
    """Cargas que gasta el multiplicador actual (0 si aún no hay paso)."""
    for needed, _ in GRAVITY_MULTIPLIER_STEPS:
        if charge >= needed:
            return needed
    return 0


# Etapas del cristal para el arte: >75 intacto, <=75 rajado, <=50 partido,
# <=25 a punto de soltarse, 0 liberado. Comparación entera, sin flotantes.
def crystal_stage(enemy_hp: int, max_hp: int) -> str:
    if enemy_hp <= 0:
        return "liberated"
    if max_hp <= 0 or enemy_hp * 100 > max_hp * 75:
        return "intact"
    if enemy_hp * 100 > max_hp * 50:
        return "cracked"
    if enemy_hp * 100 > max_hp * 25:
        return "fractured"
    return "shattering"


@dataclass(frozen=True)
class EnemyHPBar:
    """0.7.2, barra de HP por cuartos (espejo de EnemyHPBar en Swift).

    fraction 0.0...1.0 para el relleno; permille entero 0...1000;
    quarters_remaining 0...4 (el cuarto se pierde EN el borde exacto,
    igual que la grieta: >75%=4, 51-75%=3, 26-50%=2, 1-25%=1, 0=0);
    quarter_marks_hp = HP en el que cae cada cuarto [75%, 50%, 25%]
    con división entera. Contrato de escena: tools/INTEGRACION-072.md.
    """
    hp: int
    max_hp: int
    fraction: float
    permille: int
    quarters_remaining: int
    quarter_marks_hp: tuple
    stage: str

    @property
    def quarters_lost(self) -> int:
        return 4 - self.quarters_remaining


def enemy_hp_bar(hp: int, max_hp: int) -> EnemyHPBar:
    stage = crystal_stage(hp, max_hp)
    if max_hp <= 0:  # degenerado, nunca en el juego (todo HP > 0)
        alive = hp > 0
        return EnemyHPBar(hp, max_hp, 1.0 if alive else 0.0,
                          1000 if alive else 0, 4 if alive else 0,
                          (0, 0, 0), stage)
    clamped = max(0, min(max_hp, hp))
    if clamped <= 0:
        quarters = 0
    elif clamped * 100 > max_hp * 75:
        quarters = 4
    elif clamped * 100 > max_hp * 50:
        quarters = 3
    elif clamped * 100 > max_hp * 25:
        quarters = 2
    else:
        quarters = 1
    return EnemyHPBar(
        hp, max_hp, clamped / max_hp, clamped * 1000 // max_hp, quarters,
        (max_hp * 75 // 100, max_hp * 50 // 100, max_hp * 25 // 100), stage)


class BossTrick:
    """Truco de jefe 0.6.0: ('none',) | ('darkness', intervalo, duración)
    | ('mud', intervalo, cantidad)."""
    def __init__(self, kind="none", interval=0.0, duration=0.0, count=0):
        self.kind, self.interval, self.duration, self.count = kind, interval, duration, count
    def __eq__(self, other):
        return isinstance(other, BossTrick) and (self.kind, self.interval, self.duration, self.count) == (other.kind, other.interval, other.duration, other.count)
    def __repr__(self):
        return f"BossTrick({self.kind}, {self.interval}, {self.duration}, {self.count})"
    @staticmethod
    def none():
        return BossTrick("none")
    @staticmethod
    def darkness(interval, duration):
        return BossTrick("darkness", interval, duration)
    @staticmethod
    def mud(interval, count):
        return BossTrick("mud", interval, 0.0, count)


@dataclass(frozen=True)
class LevelSpec:
    number: int
    place: str
    enemy: str
    enemy_hp: int
    attack_interval: float
    attack_damage: int
    rocks_per_attack: int
    roots_per_attack: int
    line_interval: float
    boss_turn_interval: float
    boss_shield: bool
    difficulty: str = "normal"
    grace_seconds: float = LINE_GRACE_SECONDS
    tutorial: tuple = ()
    # 0.8.7: sin freed_line (victoria limpia).
    trick: object = None  # BossTrick; None = .none (los 3 primeros jefes)

    def __post_init__(self):
        if self.trick is None:
            object.__setattr__(self, "trick", BossTrick.none())

    @property
    def mystery_line(self) -> str:
        return self.tutorial[0] if self.tutorial else ""

# 0.7.2, BATALLAS MÁS LARGAS: William pidió vida x4; el modelo
# (tools/balance_072.py) dice que x4 ciego deja al medio en 20/400 en
# jefes Normal (antes 245/400) y al bueno en 2/400 en Hard. Desviación
# mínima en tools/INTEGRACION-072.md: jefes Normal/Hard x1.2 (medio
# 208/400 en Normal, mayoría; x1.25 ya 198/400), sombras Normal x3,
# sombras Hard x2 sobre su 0.7.1 y Caos re-escalado a HP ganable por
# el bueno ~1 de cada 3 (antes 1/400), por encima de Hard en
# dificultad efectiva (temporizadores), no en HP nominal.
# HP del modelo de tools/balance_040.py (tablero real, jugador imperfecto):
# jugador medio ~1 min / ~1.5 / ~2 min girando bien. Ver la tabla allí.
# 0.5.0: líneas 5.5/5.0/4.5 s (eran 7.5/7.0/6.5); una sola línea de
# misterio por nivel, sin párrafos; el truco se descubre jugando.
LEVELS = [
    LevelSpec(1, "La Vereda Mojada", "Juey Enredado", 225, 8.5, 1, 2, 0, 4.0, 0, False,
              "normal", LINE_GRACE_SECONDS, ("Algo brilla bajo el agua.",)),
    LevelSpec(2, "Las Raíces de la Ceiba", "Guabá de las Raíces", 300, 7.5, 1, 0, 4, 3.6, 0, False,
              "normal", LINE_GRACE_SECONDS, ("Las raíces se mueven solas.",)),
    LevelSpec(3, "La Boca de la Cueva", "El Culebrón", 390, 7.5, 1, 0, 0, 3.2, 16.0, True,
              "normal", LINE_GRACE_SECONDS, ("Algo respira dentro de la cueva.",)),
    LevelSpec(4, "El Árbol Hueco", "Múcaro", 375, 6.5, 1, 0, 0, 3.2, 0, False,
              "normal", LINE_GRACE_SECONDS, ("Algo parpadea en la oscuridad.",),
              BossTrick.darkness(20.0, 4.0)),
    LevelSpec(5, "La Charca Escondida", "Sapo Concho", 300, 6.5, 1, 0, 0, 3.2, 0, False,
              "normal", LINE_GRACE_SECONDS, ("Algo se mueve bajo el lodo.",),
              BossTrick.mud(16.0, 3)),
]

HARD_HP = {n: hp * 16 // 10 for n, hp in
           ((1, 225), (2, 300), (3, 390), (4, 375), (5, 300))}  # 0.9.5 x2
CHAOS_HP = {n: hp * 22 // 10 for n, hp in
            ((1, 225), (2, 300), (3, 390), (4, 375), (5, 300))}  # 0.9.5 x3
CHAOS_LINES = {1: 2.3, 2: 1.9, 3: 1.9, 4: 1.9, 5: 1.9}
# 0.7.0: SIN ESTRELLAS. La victoria es "¡Completado!" con un check grande
# (dorado en Normal/Hard, violeta en Caos). Las claves viejas de estrellas
# (`borikenEstrellas`) no se leen: se ignoran y se borran con el borrado.
VICTORY_TITLE = "¡Completado!"


def hard_spec(number: int):
    """Hard: HP más alto, líneas 1 s más rápidas, ataques +2 cada 1.5 s
    menos, más rocas/raíces, viraje del culebrón cada 15 s, gracia 2.5 s.
    Mismo fragmento, misma línea de misterio."""
    from dataclasses import replace
    base = spec(number)
    if base is None:
        return None
    if base.trick.kind == "darkness":
        hard_trick = BossTrick.darkness(18.0, base.trick.duration)
    elif base.trick.kind == "mud":
        hard_trick = BossTrick.mud(14.0, base.trick.count)
    else:
        hard_trick = BossTrick.none()
    hard_line = {4: 2.7, 5: 2.4}.get(number, base.line_interval - 0.8)
    return replace(base, enemy_hp=HARD_HP[number],
                   attack_interval=base.attack_interval - 1.0,
                   attack_damage=1,
                   rocks_per_attack=base.rocks_per_attack + 1,
                   roots_per_attack=base.roots_per_attack + 2,
                   line_interval=hard_line,
                   boss_turn_interval=12.0 if base.boss_turn_interval else 0,
                   difficulty="hard", grace_seconds=HARD_LINE_GRACE_SECONDS,
                   trick=hard_trick)


def chaos_spec(number: int):
    """Caos: HP 400/375/450/400/325 (0.7.2, re-escalado con el modelo;
    nominal < Hard pero dificultad efectiva > Hard por temporizadores),
    líneas 2.5/2.0/2.0/2.0/2.0, ataques 2.5 s antes que en Normal,
    trucos cada 10-12 s (oscuridad 10, lodo 10, viraje 12), gracia
    2.0 s. Rocas/raíces = los de Hard."""
    from dataclasses import replace
    base = spec(number)
    if base is None:
        return None
    hard = hard_spec(number)
    if base.trick.kind == "darkness":
        chaos_trick = BossTrick.darkness(14.0, base.trick.duration)
    elif base.trick.kind == "mud":
        chaos_trick = BossTrick.mud(12.0, base.trick.count)
    else:
        chaos_trick = BossTrick.none()
    return replace(base, enemy_hp=CHAOS_HP[number],
                   attack_interval=base.attack_interval - 1.8,
                   attack_damage=1,
                   rocks_per_attack=hard.rocks_per_attack,
                   roots_per_attack=hard.roots_per_attack,
                   line_interval=CHAOS_LINES[number],
                   boss_turn_interval=10.0 if base.boss_turn_interval else 0,
                   difficulty="chaos", grace_seconds=CHAOS_LINE_GRACE_SECONDS,
                   trick=chaos_trick)


class AdventureLoop:
    """Loop de 55 nodos (0.6.0): jefes en 11/22/33/44/55, resto spawns."""
    NODE_COUNT = 55
    BOSS_NODES = [11, 22, 33, 44, 55]

    @staticmethod
    def spawn_nodes():
        return [n for n in range(1, 56) if n not in AdventureLoop.BOSS_NODES]

    @staticmethod
    def is_boss_node(node: int) -> bool:
        return node in AdventureLoop.BOSS_NODES

    @staticmethod
    def kind(node: int) -> str:
        return "boss" if AdventureLoop.is_boss_node(node) else "spawn"

    @staticmethod
    def segment(node: int) -> int:
        return max(0, min(4, (node - 1) // 11))

    @staticmethod
    def boss_level(for_node: int) -> int:
        return AdventureLoop.segment(for_node) + 1

    @staticmethod
    def boss_node(for_level: int):
        return for_level * 11 if 1 <= for_level <= 5 else None

    # 0.7.0, MAPA AGRUPADO: 5 nodos grandes, uno por animal. Tocar un nodo
    # grande REVELA sus 10 sombras; revelar no es desbloquear (los spawns
    # siguen en orden y el boss exige sus 10).
    @staticmethod
    def segment_of(node: int) -> int:
        return AdventureLoop.segment(node)

    @staticmethod
    def first_node(in_segment: int) -> int:
        # 0.7.1: clamp a 0. El Swift de la 0.7.0 tenía max(1, ...) y el
        # tramo 0 empezaba en el nodo 12 (bloqueo total en el iPhone);
        # este espejo siempre tuvo max(0, ...). Ver DESBLOQUEO-071.md.
        return max(0, min(4, in_segment)) * 11 + 1

    @staticmethod
    def spawn_nodes_in_segment(segment: int):
        first = AdventureLoop.first_node(segment)
        return list(range(first, first + 10))

    @staticmethod
    def boss_node_in_segment(segment: int):
        return AdventureLoop.boss_node(segment + 1)


@dataclass(frozen=True)
class ShadowFight:
    """Pelea contra Sombras del Quebrantador (0.6.0; Caos en 0.7.0).

    0.7.2: HP total por tramo en tablas explícitas por dificultad
    (Normal x3 sobre 0.7.1, Hard x2 sobre su 0.7.1, Caos re-escalado;
    Caos aprieta por línea/ataque/grupo, no por HP nominal)."""
    node: int
    segment: int
    hard: bool
    chaos: bool  # 0.7.0: tercera dificultad (hard=False en Caos)
    group_size: int
    hp_per_shadow: tuple
    line_interval: float
    attack_interval: float
    attack_damage: int = 1

    HP_BY_SEGMENT = (160, 210, 260, 260, 260)      # Normal 0.9.3 x3
    HP_HARD_BY_SEGMENT = (270, 360, 445, 445, 445)  # Hard 0.9.3 x3
    HP_CHAOS_BY_SEGMENT = (300, 385, 460, 460, 460)  # Caos 0.9.3 x3
    LINE_BY_SEGMENT = (4.2, 4.0, 3.8, 3.6, 3.4)
    # 0.9.5 dúo Hard: negra 9 s, violeta 11 s desfasada 4,5 s;
    # HP total Hard intacto, repartido mitad/mitad.
    HARD_BLACK_ATTACK = 11.0
    HARD_VIOLET_ATTACK = 13.0
    HARD_VIOLET_OFFSET = 4.5

    @property
    def is_hard_duo(self):
        return self.hard and self.group_size == 2

    def attack_interval_for(self, index):
        if self.is_hard_duo:
            return (self.HARD_VIOLET_ATTACK if index == 1
                    else self.HARD_BLACK_ATTACK)
        if self.is_chaos_fusion:
            return (self.CHAOS_VIOLET_ATTACK if index == 1
                    else self.CHAOS_BLACK_ATTACK)
        return self.attack_interval

    # 0.9.5 fusión Caos: HP total Caos intacto, dos ataques por
    # tramo (negra 5,5 s con 1 corazón; violeta 8,5 s sin).
    CHAOS_BLACK_ATTACK = 9.0
    CHAOS_VIOLET_ATTACK = 12.0
    CHAOS_VIOLET_OFFSET = 4.25
    CHAOS_ATTACKS = (("rocks", "stealCharge"), ("roots", "darkness"),
                     ("rocks", "turnGravity"), ("darkness", "stealCharge"),
                     ("mud", "roots"))

    @property
    def is_chaos_fusion(self):
        return self.chaos

    def chaos_attacks(self):
        return self.CHAOS_ATTACKS[max(0, min(4, self.segment))]

    @property
    def total_hp(self) -> int:
        return sum(self.hp_per_shadow)

    @property
    def difficulty(self) -> str:
        return "chaos" if self.chaos else "hard" if self.hard else "normal"

    @staticmethod
    def split_hp(total: int, count: int) -> tuple:
        if count <= 0:
            return ()
        base, rest = total // count, total % count
        return tuple(base + 1 if i < rest else base for i in range(count))

    @staticmethod
    def group_size_for(node: int, hard: bool, roll: float) -> int:
        return ShadowFight.group_size_for_difficulty(
            node, "hard" if hard else "normal", roll)

    @staticmethod
    def group_size_for_difficulty(node: int, difficulty: str, roll: float) -> int:
        """Normal: pareja 35%. Hard: trío 30%, pareja 35%. Caos (0.7.0):
        SIEMPRE 3 o 4 sombras (4 el 35%)."""
        if not (1 <= node <= AdventureLoop.NODE_COUNT):
            return 1
        if difficulty == "chaos":
            return 1  # 0.9.5: fusión negra+violeta
        if difficulty == "hard":
            return 2  # 0.9.5: dúo negra+violeta siempre
        return 2 if roll < 0.35 else 1

    @staticmethod
    def for_node(node: int, hard: bool, group_size: int) -> "ShadowFight":
        return ShadowFight.for_node_difficulty(
            node, "hard" if hard else "normal", group_size)

    @staticmethod
    def for_node_difficulty(node: int, difficulty: str,
                            group_size: int) -> "ShadowFight":
        """HP de la tabla de la dificultad; Caos línea 2.5 s, ataque 9.0 s."""
        seg = AdventureLoop.segment(node)
        table = {"chaos": ShadowFight.HP_CHAOS_BY_SEGMENT,
                 "hard": ShadowFight.HP_HARD_BY_SEGMENT}.get(
                     difficulty, ShadowFight.HP_BY_SEGMENT)
        total = table[seg]
        max_size = {"chaos": 4, "hard": 2}.get(difficulty, 2)
        size = 2 if difficulty == "hard" else 1 if difficulty == "chaos" else max(1, min(max_size, group_size))
        if difficulty == "chaos":
            line, attack = 2.6, 9.0
        elif difficulty == "hard":
            line, attack = ShadowFight.LINE_BY_SEGMENT[seg] - 0.4, 10.5
        else:
            line, attack = ShadowFight.LINE_BY_SEGMENT[seg], 12.0
        return ShadowFight(node, seg, difficulty == "hard",
                           difficulty == "chaos", size,
                           ShadowFight.split_hp(total, size),
                           line, attack, 1)

    def as_level_spec(self) -> LevelSpec:
        grace = (CHAOS_LINE_GRACE_SECONDS if self.chaos
                 else HARD_LINE_GRACE_SECONDS if self.hard else LINE_GRACE_SECONDS)
        return LevelSpec(100 + self.node, "Aventura",
                         "Sombras",
                         self.total_hp, self.attack_interval, self.attack_damage,
                         0, 0, self.line_interval, 0, False,
                         self.difficulty, grace,
                         ("Sombras en la oscuridad.",))


@dataclass(frozen=True)
class DailyChallenge:
    """0.6.0: spawn aleatorio del loop con regla rara por fecha."""
    node: int
    rule: str  # rapid_lines | double_gravity | slow_attacks

    @property
    def level(self) -> int:
        return AdventureLoop.boss_level(self.node)

    # 0.8.1: sin rule_text (diario sin descripción en el menú).

    @staticmethod
    def for_date(day_of_year: int, day_of_month: int) -> "DailyChallenge":
        spawns = AdventureLoop.spawn_nodes()
        node = spawns[(max(1, day_of_year) - 1) % len(spawns)]
        rule = ("rapid_lines" if day_of_month % 3 == 0 else
                "double_gravity" if day_of_month % 3 == 1 else "slow_attacks")
        return DailyChallenge(node, rule)

    def spawn_fight(self) -> ShadowFight:
        fight = ShadowFight.for_node(self.node, False, 1)
        from dataclasses import replace
        if self.rule == "rapid_lines":
            return replace(fight, line_interval=fight.line_interval * 0.65)
        if self.rule == "slow_attacks":
            return replace(fight, attack_interval=fight.attack_interval * 1.5)
        return fight  # double_gravity: el x2 lo aplica la escena al Golpe

    def modified_spec(self):
        return self.spawn_fight().as_level_spec()


def spec(number: int) -> LevelSpec | None:
    return next((s for s in LEVELS if s.number == number), None)


@dataclass(frozen=True)
class DamagePacket:
    """Un proyectil que la escena puede animar sin adivinar.

    ``gem_type`` None en los golpes planos de rayo/corazón. ``raw`` es
    antes del cristal; lo que entró va en AppliedDamage.
    """

    gem_type: int | None
    kind: str
    source: str   # gems | laneClear | heartBlast
    raw: int


@dataclass
class MatchEffects:
    packets: tuple = ()
    heal: int = 0
    sun_heal: int = 0
    kuku_charge: int = 0
    heart_charge: int = 0
    gravity_charge: int = 0
    ability_charge: int = 0
    gems: int = 0
    # 0.7.0, SOL: soles cobrados (0 o 1). Si > 0 la escena limpia TODA la
    # oscuridad; el tablero ya soltó TODO el lodo en apply_match_step.
    sun_cleared: int = 0

    @property
    def clears_darkness(self) -> bool:
        return self.sun_cleared > 0

    @property
    def raw_damage(self) -> int:
        return sum(p.raw for p in self.packets)

    @staticmethod
    def compute(cleared_types, lane_clears: int, heart_blasts: int,
                chain: int, gravity_hit: bool,
                gravity_multiplier_tenths_value: int = 10,
                cemi_count: int = 0, sun_count: int = 0, green_heal_runs: int = 0,
                ability_gain_percent: int = 100) -> "MatchEffects":
        """Un escalón entero.

        ``cleared_types``: tipo de CADA gema cobrada (match + barridas +
        explotadas, sin repetir; eso ya lo garantiza MatchStep). Todas
        pegan su base y dan su efecto; la cadena multiplica el escalón
        entero (daño, escudo, cura, cargas y golpes planos). En un Golpe
        de Gravedad cada gema suma +4, TODO el daño es de gravedad y el
        multiplicador de amatista (décimas, hacia arriba por paquete) se
        aplica al daño, no a escudo/cura/cargas. Fuera del Golpe, el
        guanín es piercing, el rayo plano es normal y el corazón de 5+
        atraviesa como el Corazón. Sin gemas no hay efectos ni planos.
        """
        types = list(cleared_types)
        if not types:
            return MatchEffects()
        k = max(1, chain)
        counts = {t: types.count(t) for t in range(5)}
        tenths = gravity_multiplier_tenths_value if gravity_hit else 10

        def scaled(raw: int) -> int:
            return (raw * k * tenths + 9) // 10 if raw > 0 else 0

        packets = []
        for t in range(5):
            if counts[t] == 0:
                continue
            per_gem = DAMAGE_PER_GEM[t] + (GRAVITY_HIT_PER_GEM if gravity_hit else 0)
            kind = GRAVITY if gravity_hit else (PIERCING if t == 3 else NORMAL)
            src = "greenHeal" if (t == 2 and green_heal_runs > 0) else GEMS
            packets.append(DamagePacket(t, kind, src, scaled(counts[t] * per_gem)))
        if cemi_count > 0:
            # 0.6.0, CEMÍ: 40 perforante fijo por cemí, sin cadena ni multiplicador.
            packets.append(DamagePacket(5, PIERCING, GEMS, cemi_count * CEMI_DAMAGE))
        sun_cleared = 0
        if sun_count > 0:
            # 0.7.0, SOL: 25 perforante fijo por sol (William lo bajó de 45),
            # sin cadena ni multiplicador. La limpieza es sun_cleared.
            packets.append(DamagePacket(6, PIERCING, GEMS, sun_count * SUN_DAMAGE))
            sun_cleared = sun_count
        if lane_clears > 0:
            packets.append(DamagePacket(
                None, GRAVITY if gravity_hit else NORMAL, LANE,
                scaled(lane_clears * LANE_CLEAR_DAMAGE)))
        if heart_blasts > 0:
            packets.append(DamagePacket(
                None, GRAVITY if gravity_hit else HEART, BLAST,
                scaled(heart_blasts * HEART_BLAST_DAMAGE)))
        # 0.6.0: el AZUL ya no da escudo; la VERDE da 1 escudo por cada 3
        # verdes y 1 carga de Corazón por cada 3 verdes; YA NO CURA (heal=0).
        # 0.7.0: el SOL da +1 escudo por sol (tope 5 en apply).
        ability_base = (len(types) * SUPER_CHARGE_PER_GEM
                        + counts[1] * SUPER_BLUE_EXTRA_PER_GEM
                        + lane_clears * SUPER_LANE_CHARGE
                        + heart_blasts * SUPER_BLAST_CHARGE
                        + (k - 1) * SUPER_CHAIN_BONUS
                        + (SUPER_GRAVITY_BONUS if gravity_hit else 0))
        return MatchEffects(
            packets=tuple(packets),
            heal=green_heal_runs,
            sun_heal=sun_count * SUN_HEAL,
            kuku_charge=(counts[1] + counts[2]) * KUKU_CHARGE_PER_GEM * k,
            heart_charge=(counts[3] * CHARGE_PER_GEM * k
                          + cemi_count * CEMI_HEART_CHARGE),
            gravity_charge=counts[4] * CHARGE_PER_GEM * k,
            # Parte 1: sin barra de habilidades; azul solo pega 3.
            ability_charge=(ability_base * max(0, ability_gain_percent) // 100
                            if PARTE090_SUPERS else 0),
            gems=len(types),
            sun_cleared=sun_cleared,
        )

    @staticmethod
    def compute_step(step, chain: int, gravity_hit: bool,
                     gravity_multiplier_tenths_value: int = 10,
                     ability_gain_percent: int = 100) -> "MatchEffects":
        return MatchEffects.compute(
            [c.gem.type for c in step.cleared], step.lane_clears,
            step.heart_blasts, chain, gravity_hit,
            gravity_multiplier_tenths_value, step.cemi_cleared,
            step.sun_cleared,
            green_heal_runs=sum(1 for r in step.runs
                                if r.type == 2 and len(r.cells) >= 4),
            ability_gain_percent=ability_gain_percent)


@dataclass(frozen=True)
class AppliedDamage:
    packet: DamagePacket
    after_crystal: int   # lo que el cristal dejó pasar (sin tope de vida)
    dealt: int           # lo que de verdad bajó la barra


@dataclass
class AppliedEffects:
    damage: tuple = ()   # AppliedDamage en orden de paquetes
    healed: int = 0
    sun_healed: int = 0
    sun_ability_gained: int = 0
    kuku_charge_gained: int = 0
    heart_charge_gained: int = 0
    gravity_charge_gained: int = 0
    ability_charge_gained: int = 0

    @property
    def damage_dealt(self) -> int:
        return sum(d.dealt for d in self.damage)


@dataclass(frozen=True)
class GravityCascade:
    """Resguardo del multiplicador al empezar un giro (ver CombatState)."""

    multiplier_tenths: int
    reserved_charge: int


@dataclass(frozen=True)
class AutoHeartEvent:
    raw_damage: int
    damage_dealt: int
    charge_remaining: int


@dataclass
class ShadowGroup:
    """0.6.0: HP repartido entre las sombras; el daño pega a la primera
    viva y el exceso de un paquete no se derrama."""
    hp: list

    @property
    def total(self) -> int:
        return sum(self.hp)

    @property
    def liberated(self) -> bool:
        return self.total <= 0

    @property
    def alive_count(self) -> int:
        return sum(1 for h in self.hp if h > 0)

    def hurt(self, raw: int, kind: str, boss_shield: bool) -> int:
        for i, h in enumerate(self.hp):
            if h > 0:
                dealt = min(max(0, h), damage_taken(raw, kind, boss_shield))
                self.hp[i] -= dealt
                return dealt
        return 0


@dataclass
class CombatState:
    level: LevelSpec
    player_hp: int = PLAYER_MAX_HP
    player_max_hp: int = PLAYER_MAX_HP
    kuku_charge: int = 0
    enemy_hp: int = 0
    heart_charge: int = 0      # SIN tope: el excedente no se pierde
    gravity_charge: int = 0    # tope 9 (x2.5)
    ability_charge: int = 0
    ability_gain_percent: int = 100
    shadow_group: object = None  # ShadowGroup solo en peleas de sombras

    def __post_init__(self):
        self.enemy_hp = self.level.enemy_hp

    @classmethod
    def from_shadow(cls, fight: "ShadowFight") -> "CombatState":
        st = cls(fight.as_level_spec())
        st.shadow_group = ShadowGroup(list(fight.hp_per_shadow))
        return st

    def restore_full_hearts(self) -> None:
        """0.6.0: al ganar un nivel se restauran los 10 corazones."""
        self.player_hp = self.player_max_hp

    @property
    def enemy_max_hp(self):
        return self.level.enemy_hp

    @property
    def boss_shield(self):
        return self.level.boss_shield

    @property
    def enemy_liberated(self):
        return self.enemy_hp <= 0

    @property
    def player_down(self):
        return self.player_hp <= 0

    @property
    def heart_ready(self):
        return self.heart_charge >= HEART_COST and not self.enemy_liberated

    @property
    def pending_multiplier_tenths(self):
        return gravity_multiplier_tenths(self.gravity_charge)

    @property
    def crystal_stage(self):
        return crystal_stage(self.enemy_hp, self.enemy_max_hp)

    @property
    def enemy_hp_bar(self):
        """0.7.2: barra por cuartos del total (grupo en sombras)."""
        return enemy_hp_bar(self.enemy_hp, self.enemy_max_hp)

    def hurt_enemy(self, raw: int, kind: str) -> int:
        if self.shadow_group is not None:
            dealt = self.shadow_group.hurt(raw, kind, self.boss_shield)
            self.enemy_hp = self.shadow_group.total
            return dealt
        dealt = min(max(0, self.enemy_hp), damage_taken(raw, kind, self.boss_shield))
        self.enemy_hp -= dealt
        return dealt

    def apply(self, fx: MatchEffects) -> AppliedEffects:
        applied = []
        healed = 0
        for packet in fx.packets:
            if packet.source == "greenHeal" and self.player_hp < self.player_max_hp:
                cura = min(fx.heal, self.player_max_hp - self.player_hp)
                self.player_hp += cura
                healed += cura
                applied.append(AppliedDamage(packet, 0, 0))
                continue
            after = damage_taken(packet.raw, packet.kind, self.boss_shield)
            applied.append(AppliedDamage(packet, after,
                                         self.hurt_enemy(packet.raw, packet.kind)))
        done = AppliedEffects(damage=tuple(applied))
        done.healed = healed
        for _ in range(max(0, fx.sun_heal)):
            if self.player_hp < self.player_max_hp:
                self.player_hp += 1
                done.sun_healed += 1
                done.healed += 1
            else:
                antes = self.ability_charge
                self.ability_charge = min(
                    SUPER_MAX_CHARGE,
                    self.ability_charge + SUN_ABILITY_WHEN_FULL)
                done.sun_ability_gained += self.ability_charge - antes
        antes = self.kuku_charge
        self.kuku_charge = min(KUKU_MAX_CHARGE,
                               self.kuku_charge + max(0, fx.kuku_charge))
        done.kuku_charge_gained = self.kuku_charge - antes
        before = self.heart_charge
        self.heart_charge += max(0, fx.heart_charge)  # excedente intacto
        done.heart_charge_gained = self.heart_charge - before
        before = self.gravity_charge
        self.gravity_charge = min(GRAVITY_CHARGE_MAX,
                                  self.gravity_charge + max(0, fx.gravity_charge))
        done.gravity_charge_gained = self.gravity_charge - before
        before = self.ability_charge
        self.ability_charge = min(SUPER_MAX_CHARGE,
                                  self.ability_charge + max(0, fx.ability_charge))
        done.ability_charge_gained = self.ability_charge - before
        return done

    def hurt_player(self, amount: int) -> int:
        hp_lost = min(self.player_hp, max(0, amount))
        self.player_hp -= hp_lost
        return hp_lost

    @property
    def kuku_ready(self):
        return self.kuku_charge >= KUKU_MAX_CHARGE and not self.enemy_liberated

    def spend_kuku(self) -> bool:
        if not self.kuku_ready:
            return False
        self.kuku_charge = 0
        return True

    # -- Corazón automático --
    def take_auto_heart(self) -> AutoHeartEvent | None:
        """Dispara UN Corazón si la carga da y el animal sigue poseído.

        Cuándo lo llama la escena (contrato): solo con el tablero ya
        asentado y sin matches — al cerrar una cascada entera, nunca
        entre escalones —, en bucle: disparar, romper rocas + soltar
        raíces, asentar, resolver la cascada que deje (causa power,
        cadena desde 1) y volver a preguntar. Termina siempre: cada
        disparo gasta 6 cargas y, con los relojes parados, las cargas
        nuevas solo pueden salir de las gemas finitas que quedan.
        El excedente se queda; si el golpe libera, no se dispara otro.
        """
        if not self.heart_ready:
            return None
        self.heart_charge -= HEART_COST
        return AutoHeartEvent(HEART_DAMAGE,
                              self.hurt_enemy(HEART_DAMAGE, HEART),
                              self.heart_charge)

    # -- Multiplicador de gravedad automático --
    def begin_gravity_cascade(self) -> GravityCascade:
        """Al girar, antes de resolver: aparta las cargas del umbral.

        Con menos de 3 no hay paso y no se aparta nada (las cargas
        parciales no se pierden por girar). La amatista que caiga DURANTE
        esta cascada carga el multiplicador siguiente, no este.
        """
        reserved = gravity_multiplier_cost(self.gravity_charge)
        self.gravity_charge -= reserved
        return GravityCascade(gravity_multiplier_tenths(reserved), reserved)

    def end_gravity_cascade(self, cascade: GravityCascade, matched: bool) -> None:
        """Cobró algo = gastado. Giró en vacío = se devuelve entero."""
        if not matched:
            self.gravity_charge = min(GRAVITY_CHARGE_MAX,
                                      self.gravity_charge + cascade.reserved_charge)


@dataclass
class BestiaryEntry:
    level: int
    name: str
    trick_line: str
    fragment_line: str
    next_hint: str
    corrupt_image: str = ""   # poseída (siempre visible)
    healthy_image: str = ""   # sana (solo tras liberar; antes, candado)
    # 0.6.0, LÍNEA DE INFO (verificada en la web 2026-12-11): un dato
    # REAL y sencillo por animal. Solo existe en la entrada, y la
    # entrada solo existe tras liberar (bestiary_entry -> None antes),
    # así que la escena NO la enseña antes de liberar al animal.
    info_line: str = ""

    @staticmethod
    def images_for(level: int):
        return {1: ("bestiario-juey", "juey-sano"),
                2: ("bestiario-guaba", "guaba-sana"),
                3: ("bestiario-culebron", "culebron-sano"),
                4: ("bestiario-mucaro", "mucaro-sano")}.get(
            level, ("bestiario-sapo", "sapo-sano"))

    @staticmethod
    def info_line_for(level: int) -> str:
        return {1: "Cangrejo de tierra que vive en cuevas que excava "
                   "en la costa y sale de noche a comer.",
                2: "Araña látigo inofensiva, sin veneno, que vive en "
                   "cuevas y palpa la oscuridad con sus patas largas.",
                3: "Boa endémica de Puerto Rico que crece hasta casi "
                   "2 metros y caza por constricción, sin veneno.",
                4: "El único búho endémico de Puerto Rico; caza de "
                   "noche y su nombre significa «pies desnudos».",
                5: "El único sapo nativo de Puerto Rico, en peligro "
                   "de extinción, con crestas marcadas sobre los ojos."}.get(level, "")

    SUN_LINE = "El sol viejo de la isla limpia la oscuridad."

    @staticmethod
    def big_node_art(level: int, liberated: bool):
        """0.7.0, EL BOSS TE MIRA (solo la sugerencia 3): corrupto en
        sombra con ojos violetas antes de liberar; sano después.
        Devuelve (imagen, tratamiento). Sin texto extra. La pelea final
        contra El Quebrantador y el resumen de la isla NO van en este build."""
        corrupt, healthy = BestiaryEntry.images_for(level)
        return (healthy, "sano") if liberated else (corrupt, "sombra-ojos-violetas")

    @staticmethod
    def trick_line_for(level: int) -> str:
        return {1: "Tira rocas.",
                2: "Enreda gemas en raíces.",
                3: "Vira la gravedad y se esconde tras un cristal.",
                4: "Apaga la luz.",
                5: "Embarra gemas de lodo."}.get(level, "")

    @staticmethod
    def next_hint_after(level: int) -> str:
        return {1: "Algo se enreda entre las raíces, esperando.",
                2: "Algo respira hondo dentro de la cueva.",
                3: "De noche, unos ojos se abren en el árbol hueco.",
                4: "Bajo el lodo, algo espera con la boca llena de barro."}.get(
            level, "El corazón late entero. Borikén respira.")


@dataclass
class RetryContext:
    """Reintento rápido (0.7.0): nodo + dificultad + diario, sin mapa."""
    node: int
    difficulty: str  # normal | hard | chaos
    is_daily: bool = False


@dataclass
class SegmentState:
    """Estado de un TRAMO para su nodo grande del mapa (0.7.0)."""
    segment: int
    locked: bool
    shadows_done: int  # 0..10
    boss_ready: bool
    boss_done: bool
    available_node: object = None  # nodo que brilla y pulsa (None si completo)


@dataclass
class GameProgress:
    """0.7.0: UN SOLO CAMINO (nodos 1..55), CHECKS por dificultad, Caos,
    mapa agrupado en 5 tramos. Sin estrellas: ni en lógica ni en textos.
    Migración 0.6.0: un jefe liberado sin sus spawns es el bug, no el
    jugador: se conceden los 10 spawns de su tramo + el nodo jefe."""
    liberated: set = field(default_factory=set)
    hard_liberated: set = field(default_factory=set)
    chaos_liberated: set = field(default_factory=set)  # 0.7.0
    daily_done: set = field(default_factory=set)  # "yyyy-MM-dd"
    nodes_liberated: set = field(default_factory=set)       # 1..55, Normal
    nodes_hard_liberated: set = field(default_factory=set)  # 1..55, Hard
    nodes_chaos_liberated: set = field(default_factory=set)  # 1..55, Caos
    shadows_liberated: int = 0  # 0..50
    LEVEL_COUNT = 5
    NODE_COUNT = 55

    def __post_init__(self):
        self.liberated = {n for n in self.liberated if 1 <= n <= self.LEVEL_COUNT}
        self.hard_liberated = {n for n in self.hard_liberated if 1 <= n <= self.LEVEL_COUNT}
        self.chaos_liberated = {n for n in self.chaos_liberated if 1 <= n <= self.LEVEL_COUNT}
        self.nodes_liberated = {n for n in self.nodes_liberated if 1 <= n <= self.NODE_COUNT}
        self.nodes_hard_liberated = {n for n in self.nodes_hard_liberated if 1 <= n <= self.NODE_COUNT}
        self.nodes_chaos_liberated = {n for n in self.nodes_chaos_liberated if 1 <= n <= self.NODE_COUNT}
        self.shadows_liberated = max(0, min(50, self.shadows_liberated))
        # 0.7.1, REPARACIÓN EN AMBOS SENTIDOS (idempotente, no borra
        # nada): nodo jefe liberado sin su espejo de jefe -> el espejo
        # se rellena antes de conceder tramos (el contador de
        # fragmentos lee `liberated`).
        for level in range(1, self.LEVEL_COUNT + 1):
            boss = AdventureLoop.boss_node(level)
            if boss in self.nodes_liberated:
                self.liberated.add(level)
            if boss in self.nodes_hard_liberated:
                self.hard_liberated.add(level)
            if boss in self.nodes_chaos_liberated:
                self.chaos_liberated.add(level)
        # MIGRACIÓN 0.6.0 (idempotente): jefe liberado -> todo su tramo.
        for level in list(self.liberated):
            boss = AdventureLoop.boss_node(level)
            if boss is not None:
                self.nodes_liberated |= set(range((level - 1) * 11 + 1, boss + 1))
        for level in list(self.hard_liberated):
            boss = AdventureLoop.boss_node(level)
            if boss is not None:
                self.nodes_hard_liberated |= set(range((level - 1) * 11 + 1, boss + 1))
        for level in list(self.chaos_liberated):
            boss = AdventureLoop.boss_node(level)
            if boss is not None:
                self.nodes_chaos_liberated |= set(range((level - 1) * 11 + 1, boss + 1))

    # -- Checks (0.7.0, en vez de estrellas) --
    def checks_for(self, node: int):
        return (node in self.nodes_liberated,
                node in self.nodes_hard_liberated,
                node in self.nodes_chaos_liberated)

    @staticmethod
    def check_color_name(difficulty: str) -> str:
        return "verde"  # 0.9.3: tercer check verde como los demás

    def check_mark(self, node: int, difficulty: str):
        done = {"normal": node in self.nodes_liberated,
                "hard": node in self.nodes_hard_liberated,
                "chaos": node in self.nodes_chaos_liberated}[difficulty]
        return (done, self.check_color_name(difficulty))

    # -- Desbloqueo por jefe (delega al nodo jefe) --
    def can_play(self, level: int) -> bool:
        node = AdventureLoop.boss_node(level)
        return node is not None and self.can_play_node(node, "normal")

    def is_liberated(self, level: int) -> bool:
        # 0.7.0: liberado si está en `liberated` O su nodo jefe en nodos.
        node = AdventureLoop.boss_node(level)
        return level in self.liberated or (node is not None and node in self.nodes_liberated)

    @property
    def all_liberated(self) -> bool:
        return len(self.liberated) >= self.LEVEL_COUNT

    def liberate(self, level: int) -> bool:
        node = AdventureLoop.boss_node(level)
        return node is not None and self.liberate_node(node, "normal")

    def can_play_hard(self, level: int) -> bool:
        node = AdventureLoop.boss_node(level)
        return node is not None and self.can_play_node(node, "hard")

    def is_hard_liberated(self, level: int) -> bool:
        node = AdventureLoop.boss_node(level)
        return level in self.hard_liberated or (node is not None and node in self.nodes_hard_liberated)

    def liberate_hard(self, level: int) -> bool:
        node = AdventureLoop.boss_node(level)
        return node is not None and self.liberate_node(node, "hard")

    def can_play_chaos(self, level: int) -> bool:
        node = AdventureLoop.boss_node(level)
        return node is not None and self.can_play_node(node, "chaos")

    def is_chaos_liberated(self, level: int) -> bool:
        node = AdventureLoop.boss_node(level)
        return level in self.chaos_liberated or (node is not None and node in self.nodes_chaos_liberated)

    def liberate_chaos(self, level: int) -> bool:
        node = AdventureLoop.boss_node(level)
        return node is not None and self.liberate_node(node, "chaos")

    def bestiary_unlocked(self, level: int) -> bool:
        node = AdventureLoop.boss_node(level)
        return node is not None and node in self.nodes_liberated

    def bestiary_entry(self, level: int):
        if not self.bestiary_unlocked(level):
            return None
        level_spec = spec(level)
        if level_spec is None:
            return None
        corrupt, healthy = BestiaryEntry.images_for(level)
        return BestiaryEntry(level, level_spec.enemy,
                             BestiaryEntry.trick_line_for(level),
                             f"Fragmento {level} de 5",
                             BestiaryEntry.next_hint_after(level),
                             corrupt, healthy,
                             BestiaryEntry.info_line_for(level))

    def big_node_art(self, level: int):
        """Arte del nodo grande (0.7.0, el boss te mira)."""
        return BestiaryEntry.big_node_art(level, self.is_liberated(level))

    def auto_liberation(self, level: int):
        """Liberación automática: sin selección; directo al Bestiario."""
        if not self.is_liberated(level):
            return None
        return self.bestiary_entry(level)

    # -- Nodos 0.7.0 (LA progresión) --
    def _set_for(self, difficulty: str) -> set:
        return {"normal": self.nodes_liberated,
                "hard": self.nodes_hard_liberated,
                "chaos": self.nodes_chaos_liberated}[difficulty]

    def can_play_node(self, node: int, difficulty: str = "normal") -> bool:
        """Normal: 1 siempre; cada nodo abre el siguiente. Hard: solo si
        ese nodo se completó en Normal. Caos: solo si se completó en Hard.
        El boss solo se abre al completar sus 10 spawns (cadena)."""
        if not (1 <= node <= self.NODE_COUNT):
            return False
        if difficulty == "normal":
            return (node == 1 or (node - 1) in self.nodes_liberated
                    or node in self.nodes_liberated)
        if difficulty == "hard":
            return node in self.nodes_liberated or node in self.nodes_hard_liberated
        return node in self.nodes_hard_liberated or node in self.nodes_chaos_liberated

    def is_node_liberated(self, node: int) -> bool:
        return node in self.nodes_liberated

    def can_play_hard_node(self, node: int) -> bool:
        return self.can_play_node(node, "hard")

    def is_node_hard_liberated(self, node: int) -> bool:
        return node in self.nodes_hard_liberated

    def can_play_chaos_node(self, node: int) -> bool:
        return self.can_play_node(node, "chaos")

    def is_node_chaos_liberated(self, node: int) -> bool:
        return node in self.nodes_chaos_liberated

    def playable_difficulties(self, node: int):
        return [d for d in ("normal", "hard", "chaos")
                if self.can_play_node(node, d)]

    def first_incomplete_node(self) -> int:
        for n in range(1, self.NODE_COUNT + 1):
            if n not in self.nodes_liberated:
                return n
        return self.NODE_COUNT

    def playable_nodes(self, difficulty: str = "normal"):
        """0.7.1: nodos jugables (desbloqueados o rejuego). En Normal
        nunca es vacío: el nodo 1 siempre está."""
        return [n for n in range(1, self.NODE_COUNT + 1)
                if self.can_play_node(n, difficulty)]

    def next_playable_node(self) -> int:
        """0.7.1, GARANTÍA ANTI-BLOQUEO: el primer incompleto siempre
        se puede jugar en Normal (el 1 por regla; n > 1 porque el
        n-1 consta liberado; todo liberado -> rejuego del 55)."""
        return self.first_incomplete_node()

    # -- Tramos agrupados 0.7.0 (5 nodos grandes) --
    def is_segment_open(self, segment: int, difficulty: str = "normal") -> bool:
        if not (0 <= segment <= 4):
            return False
        if segment == 0:
            return True
        return segment * 11 in self._set_for(difficulty)

    def segment_spawn_count(self, segment: int, difficulty: str = "normal") -> int:
        if not (0 <= segment <= 4):
            return 0
        owned = self._set_for(difficulty)
        return sum(1 for n in AdventureLoop.spawn_nodes_in_segment(segment)
                   if n in owned)

    # 0.8.3: sin segment_shadows_text (fuera contadores por animal;
    # el conteo segment_spawn_count sigue, solo no se pinta).

    def can_challenge_boss(self, level: int, difficulty: str = "normal") -> bool:
        boss = AdventureLoop.boss_node(level)
        if boss is None:
            return False
        return (self.segment_spawn_count(level - 1, difficulty) == 10
                and self.can_play_node(boss, difficulty))

    def available_node(self, in_segment: int, difficulty: str = "normal"):
        """Nodo que brilla y pulsa en el tramo (None si completo/cerrado)."""
        if not (0 <= in_segment <= 4):
            return None
        if not self.is_segment_open(in_segment, difficulty):
            return None
        nodes = (AdventureLoop.spawn_nodes_in_segment(in_segment)
                 + [AdventureLoop.boss_node_in_segment(in_segment)])
        for n in nodes:
            if (self.can_play_node(n, difficulty)
                    and not self.check_mark(n, difficulty)[0]):
                return n
        return None

    def segment_state(self, segment: int) -> SegmentState:
        return SegmentState(
            segment, not self.is_segment_open(segment, "normal"),
            self.segment_spawn_count(segment, "normal"),
            self.can_challenge_boss(segment + 1, "normal"),
            self.is_liberated(segment + 1),
            self.available_node(segment, "normal"))

    def liberate_node(self, node: int, difficulty: str = "normal") -> bool:
        if not (1 <= node <= self.NODE_COUNT):
            return False
        owned = self._set_for(difficulty)
        if node in owned:
            return False
        owned.add(node)
        if AdventureLoop.is_boss_node(node):
            level = AdventureLoop.boss_level(node)
            {"normal": self.liberated, "hard": self.hard_liberated,
             "chaos": self.chaos_liberated}[difficulty].add(level)
        return True

    def liberate_hard_node(self, node: int) -> bool:
        return self.liberate_node(node, "hard")

    def liberate_chaos_node(self, node: int) -> bool:
        return self.liberate_node(node, "chaos")

    def victory_destination(self, node: int) -> str:
        """boss -> ('bestiary', nivel); spawn con siguiente -> ('next', n);
        último -> ('map', None)."""
        if not (1 <= node <= self.NODE_COUNT):
            return ("map", None)
        if AdventureLoop.is_boss_node(node):
            return ("journalAnimal", AdventureLoop.boss_level(node))
        if node < self.NODE_COUNT and self.can_play_node(node + 1):
            return ("next", node + 1)
        return ("map", None)

    @staticmethod
    def retry_context(node: int, difficulty: str, is_daily: bool) -> RetryContext:
        return RetryContext(node, difficulty, is_daily)

    def add_shadows_liberated(self, count: int) -> int:
        self.shadows_liberated = max(0, min(50, self.shadows_liberated + max(0, count)))
        return self.shadows_liberated

    # 0.8.7: sin shadows_freed_text (victoria limpia).

    @property
    def all_nodes_liberated(self) -> bool:
        return len(self.nodes_liberated) >= self.NODE_COUNT

    def with_dev_unlock_all(self, on: bool):
        """0.9.5 overlay dev no destructivo: copia con todo abierto;
        el progreso real no se toca."""
        from copy import deepcopy
        if not on:
            return self
        p = deepcopy(self)
        nodos = set(range(1, self.NODE_COUNT + 1))
        jefes = set(range(1, self.LEVEL_COUNT + 1))
        p.nodes_liberated = set(nodos)
        p.nodes_hard_liberated = set(nodos)
        p.nodes_chaos_liberated = set(nodos)
        p.liberated = set(jefes)
        p.hard_liberated = set(jefes)
        p.chaos_liberated = set(jefes)
        p.shadows_liberated = 50
        return p


# --- Claves de UserDefaults y borrado (0.6.0) ---
class GameKeys:
    LIBERATED = "borikenLiberados"
    HARD_LIBERATED = "borikenHardLiberados"
    CHAOS_LIBERATED = "borikenCaosLiberados"  # 0.7.0, NUEVA
    # LEGADO 0.7.0: la clave vieja de estrellas. YA NO SE LEE NI SE ESCRIBE;
    # se conserva SOLO para borrarla. Si existe, se ignora: no borra progreso.
    LEGACY_STARS = "borikenEstrellas"
    DAILY = "borikenDaily"
    NODES = "borikenNodos"
    NODES_HARD = "borikenNodosHard"
    NODES_CHAOS = "borikenNodosCaos"  # 0.7.0, NUEVA
    SHADOWS = "borikenSombras"
    MINA_RECORD = "record"
    MINA_RECORD_CHAIN = "recordCadena"
    SOUND = "sonido"
    HAPTICS = "vibracion"
    SENSITIVITY = "sensibilidadAlta"
    DEVELOPER_UNLOCKED = "borikenDevUnlocked"
    DEVELOPER_UNLOCK_ALL = "borikenDevUnlockAll"  # 0.9.5 overlay
    DEVELOPER_FULL_BARS = "borikenDevFullBars"  # 0.9.6 sugerencia 2
    AMULET = "borikenAmuleto090"
    TUTORIAL_SEEN = "borikenTutorial090"
    TUTORIAL_REPLAY = "borikenTutorialRepetir090"
    LANGUAGE = "borikenIdioma"      # 0.8.0: idioma elegido (es/en)
    RESET_080 = "borikenReseteo080"  # 0.8.0: marca del reseteo único
    # Progreso (9 claves). 0.8.2: ya no hay borrado normal en Ajustes;
    # la lista se conserva porque Reset080 la usa de base.
    NORMAL_WIPE_KEYS = [LIBERATED, HARD_LIBERATED, CHAOS_LIBERATED,
                        LEGACY_STARS, DAILY,
                        NODES, NODES_HARD, NODES_CHAOS, SHADOWS]
    # Borrado de desarrollador: TODO (17 claves), incluido récord,
    # ajustes, idioma y marca del reseteo 0.8.0.
    ALL_KEYS = [LIBERATED, HARD_LIBERATED, CHAOS_LIBERATED,
                LEGACY_STARS, DAILY,
                NODES, NODES_HARD, NODES_CHAOS, SHADOWS,
                MINA_RECORD, MINA_RECORD_CHAIN,
                SOUND, HAPTICS, SENSITIVITY, DEVELOPER_UNLOCKED,
                DEVELOPER_UNLOCK_ALL, DEVELOPER_FULL_BARS,
                LANGUAGE, RESET_080, AMULET,
                TUTORIAL_SEEN, TUTORIAL_REPLAY]


@dataclass
class DeveloperLock:
    """Opción Desarrollador: se desbloquea tecleando el código en Ajustes.
    El código solo vive aquí, en el Swift y en las pruebas: nunca en un
    texto visible del juego ni en el README."""
    CODE = "2860"
    CODE_LENGTH = 4
    unlocked: bool = False
    buffer: str = ""

    def enter_digit(self, digit: str) -> bool:
        if self.unlocked or not digit.isdigit() or len(digit) != 1:
            return self.unlocked
        self.buffer += digit
        if len(self.buffer) < self.CODE_LENGTH:
            return False
        ok = self.buffer == self.CODE
        self.buffer = ""
        if ok:
            self.unlocked = True
        return ok

    def enter_digits(self, digits: str) -> bool:
        ok = False
        for d in digits:
            ok = self.enter_digit(d) or ok
        return ok

    def lock(self) -> None:
        self.unlocked = False
        self.buffer = ""


class DeveloperWipe:
    # 0.8.2: único borrado, confirmación doble corta dentro del botón,
    # sin nota inferior en Ajustes.
    CONFIRMATION_TEXT = "¿Seguro? Toca otra vez"
    CONFIRMATION_TEXT_EN = "Sure? Tap again"
    KEYS_TO_DELETE = GameKeys.ALL_KEYS

    @staticmethod
    def wipe(store: dict) -> list:
        """Borra TODAS las claves del juego de un almacén (dict que espeja
        UserDefaults) y devuelve las claves borradas."""
        deleted = [k for k in GameKeys.ALL_KEYS if k in store]
        for k in deleted:
            del store[k]
        return deleted


class LanguageStore:
    """0.8.0: idioma elegido. Espeja Localization.swift sobre un dict
    que hace de UserDefaults. Ausente o inválido = hay que elegir."""
    KEY = GameKeys.LANGUAGE
    LANGUAGES = ("es", "en")

    @staticmethod
    def chosen(store: dict):
        raw = store.get(LanguageStore.KEY)
        return raw if raw in LanguageStore.LANGUAGES else None

    @staticmethod
    def needs_choice(store: dict) -> bool:
        return LanguageStore.chosen(store) is None

    @staticmethod
    def save(store: dict, language: str) -> None:
        assert language in LanguageStore.LANGUAGES
        store[LanguageStore.KEY] = language

    @staticmethod
    def current(store: dict) -> str:
        return LanguageStore.chosen(store) or "es"


class Reset080:
    """0.8.0: reseteo único de progreso al abrir la 0.8.0 por primera
    vez. Borra progreso (11 claves) e idioma; conserva sonido,
    vibración, sensibilidad y desbloqueo de Desarrollador; pone la
    marca para no repetirse. Espeja CombatLogic.Reset080."""
    PROGRESS_KEYS = GameKeys.NORMAL_WIPE_KEYS + [GameKeys.MINA_RECORD,
                                                 GameKeys.MINA_RECORD_CHAIN]
    PRESERVED_KEYS = [GameKeys.SOUND, GameKeys.HAPTICS,
                      GameKeys.SENSITIVITY, GameKeys.DEVELOPER_UNLOCKED]

    @staticmethod
    def should_reset(store: dict) -> bool:
        return store.get(GameKeys.RESET_080) is not True

    @staticmethod
    def apply_if_needed(store: dict) -> bool:
        if not Reset080.should_reset(store):
            return False
        for key in Reset080.PROGRESS_KEYS:
            store.pop(key, None)
        store.pop(GameKeys.LANGUAGE, None)
        store[GameKeys.RESET_080] = True
        return True


class CheckStyle:
    """0.8.0: completado verde (Normal/Hard), Caos verde con filo violeta, vacío gris."""
    GREEN_RGB = (0.22, 0.78, 0.38)
    GOLD_RGB = (1.0, 0.82, 0.35)  # 0.9.0: Caos solo dorado
    EMPTY_RGB = (0.45, 0.45, 0.50)

    @staticmethod
    def asset_name(done: bool, difficulty: str) -> str:
        if not done:
            return "check-vacio"
        return "check-verde"

    @staticmethod
    def tint_rgb(done: bool, difficulty: str):
        if not done:
            return CheckStyle.EMPTY_RGB
        return CheckStyle.GREEN_RGB

    @staticmethod
    def color_name(done: bool, difficulty: str) -> str:
        if not done:
            return "vacio"
        return GameProgress.check_color_name(difficulty)


class SplashSol:
    """0.8.2: splash del sol dorado con una pasada de brillo que lo
    cruza de izquierda a derecha. Fuera Kukú del splash (sigue en el
    juego) y sin co-quí en el splash. Saltable tocando, total 2.70 s.
    0.8.3 (añadido de William): brillo SOLO sobre el disco del sol,
    sin banda sobre el texto VANKONIG STUDIOS (SHINE_ON_NAME=False).
    Espeja CombatLogic.SplashSol."""
    TOTAL_SECONDS = 2.70
    SKIPPABLE_BY_TAP = True
    FADE_IN_SECONDS = 0.25
    FADE_OUT_START_SECONDS = 2.35
    FADE_OUT_SECONDS = 0.35
    SHINE_START_SECONDS = 0.45
    SHINE_DURATION_SECONDS = 1.10
    SHINE_FROM_X_FRACTION = -0.15
    SHINE_TO_X_FRACTION = 1.15
    SHINE_WIDTH_FRACTION = 0.22
    SHINE_ANGLE_DEGREES = -18.0
    SHINE_PEAK_ALPHA = 0.55
    SHINE_ON_NAME = False  # 0.8.3: sin brillo sobre VANKONIG STUDIOS
    BACKGROUND_ASSET = "splash-sol"
    SUN_CENTER_X_FRACTION = 0.503
    SUN_CENTER_Y_FROM_TOP_FRACTION = 0.430
    SUN_DISC_RADIUS_FRACTION_OF_WIDTH = 0.178
    SUN_FULL_RADIUS_FRACTION_OF_WIDTH = 0.336

    @property
    def shine_end_seconds(self):
        return self.SHINE_START_SECONDS + self.SHINE_DURATION_SECONDS

    @staticmethod
    def layout(player_w: float, player_h: float) -> dict:
        return {
            "shine_from_x": (SplashSol.SHINE_FROM_X_FRACTION - 0.5) * player_w,
            "shine_to_x": (SplashSol.SHINE_TO_X_FRACTION - 0.5) * player_w,
            "shine_width": SplashSol.SHINE_WIDTH_FRACTION * player_w,
            "sun_center_x": (SplashSol.SUN_CENTER_X_FRACTION - 0.5) * player_w,
            "sun_center_y": ((0.5 - SplashSol.SUN_CENTER_Y_FROM_TOP_FRACTION)
                             * player_h),
            "sun_disc_radius": (SplashSol.SUN_DISC_RADIUS_FRACTION_OF_WIDTH
                                * player_w),
            "sun_full_radius": (SplashSol.SUN_FULL_RADIUS_FRACTION_OF_WIDTH
                                * player_w),
        }

    @staticmethod
    def shine_progress(at_seconds: float) -> float:
        end = SplashSol.SHINE_START_SECONDS + SplashSol.SHINE_DURATION_SECONDS
        if at_seconds <= SplashSol.SHINE_START_SECONDS:
            return 0.0
        if at_seconds >= end:
            return 1.0
        return ((at_seconds - SplashSol.SHINE_START_SECONDS)
                / SplashSol.SHINE_DURATION_SECONDS)


class ButtonStoneSound:
    """0.8.0: sonido de botón de piedra (button-stone.wav)."""
    RESOURCE_NAME = "button-stone"
    VOLUME = 0.55



class LockedStoneSound:
    """0.8.3: golpe sordo de piedra para nodo/boss/tramo bloqueado
    (locked-stone.wav), distinto de button-stone y denied. Respeta
    SoundEngine.enabled como todo sonido."""
    RESOURCE_NAME = "locked-stone"
    VOLUME = 0.6

# --- 0.9.0 «Caona despierta» (espejo de CombatLogic.swift) ---
# Partes 1+2+3 encendidas (0.9.2), igual que Parte090.
PARTE090_SUPERS = True         # Parte 2 (0.9.1)
PARTE090_AMULETS = True        # Parte 2 (0.9.1)
PARTE090_JOURNAL = True        # Parte 3 (0.9.2)
PARTE090_TUTORIAL = True       # Parte 3 (0.9.2)
PARTE090_MUSIC = True          # Parte 3 (0.9.2)
PARTE090_SHADOW_TRICKS = True  # Parte 3 (0.9.2)
SUPER_MAX_CHARGE = 90
SUPER_HALF_CHARGE = 45
SUPER_CHARGE_PER_GEM = 2
SUPER_BLUE_EXTRA_PER_GEM = 2
SUPER_LANE_CHARGE = 6
SUPER_BLAST_CHARGE = 12
SUPER_CHAIN_BONUS = 6
SUPER_GRAVITY_BONUS = 8
SUPER_HOLD_SECONDS = 0.35
SUPER_FOUR_SKIES_TURNS = 4
SUPER_FOUR_SKIES_INTERVAL = 0.95


def super_freeze_seconds(difficulty: str) -> float:
    return 7.0 if difficulty == "normal" else 5.0


def super_spend_kind(charge: int, held: bool):
    if held:
        return "fourSkies" if charge >= SUPER_MAX_CHARGE else None
    if SUPER_HALF_CHARGE <= charge < SUPER_MAX_CHARGE:
        return "freeze"
    return None


# 0.9.6 sugerencia 2: barras llenas dev (DeveloperFullBars096).
def dev_full_bars_at_fight_start(combat, enabled: bool):
    if enabled:
        combat.ability_charge = SUPER_MAX_CHARGE
        combat.kuku_charge = KUKU_MAX_CHARGE
    return combat


def dev_charge_after_spend(spent: str, enabled: bool):
    if not enabled:
        return None
    if spent == "fourSkies":
        return SUPER_HALF_CHARGE
    if spent == "freeze":
        return SUPER_MAX_CHARGE
    return None


AMULET_MAX_PER_FIGHT = 1  # 0.9.6: solo 1 por pelea, sellado al empezar
AMULET_ANIMALS_NEEDED = {"heart": 1, "ability": 2, "slowLines": 3}
AMULET_START_HEART = 1
AMULET_ABILITY_GAIN_PERCENT = 125
AMULET_LINE_FACTOR = 1.12

SPECIAL_CHANCE_EACH = 0.18


def special_rolls(cemi_roll: float, sun_roll: float):
    """0.9.5: 18% cada una, independientes; pueden coexistir."""
    return (cemi_roll < SPECIAL_CHANCE_EACH,
            sun_roll < SPECIAL_CHANCE_EACH)


ANTI_VOID_THRESHOLD = 15
LINE_WARNING_SECONDS = 1.0


def line_is_warning(remaining: float) -> bool:
    return 0 < remaining <= LINE_WARNING_SECONDS


def anti_void_timer(timer: float, interval: float, playable_gems: int) -> float:
    if playable_gems > ANTI_VOID_THRESHOLD:
        return timer
    return max(timer, interval - LINE_WARNING_SECONDS)


def shadow_trick_for_node(node: int):
    if not (1 <= node <= 55) or AdventureLoop.is_boss_node(node) or node % 2:
        return None
    return ("stealAbility", "darkenRow", "dropRock")[node % 3]


def shadow_trick_interval(difficulty: str) -> float:
    return {"normal": 15.0, "hard": 12.0, "chaos": 10.0}[difficulty]


MUSIC_TRACKS = ("musica-vereda", "musica-ceiba", "musica-cueva",
                "musica-mucaro", "musica-sapo")


def music_track(segment: int) -> str:
    return MUSIC_TRACKS[max(0, min(4, segment))]


def music_is_intense(enemy_hp: int, max_hp: int, is_boss: bool) -> bool:
    return bool(is_boss and max_hp > 0 and 0 < enemy_hp
                and enemy_hp / max_hp < 0.25)


TUTORIAL_STEPS = {
    1: ("swap", "rotate", "matchDamage", "lineWarning", "pause"),
    2: ("gemRed", "gemBlue", "gemGreen", "gemGold", "gemViolet",
        "heartAuto", "multiplier", "cemiSun"),
    3: ("amulet", "lives", "superHalf", "superFull", "kuku"),
}


def tutorial_eligible(node, difficulty, is_daily, animals_freed,
                      nodes_liberated, replay) -> bool:
    if node not in TUTORIAL_STEPS or difficulty != "normal" or is_daily:
        return False
    if replay:
        return True
    return animals_freed == 0 and set(nodes_liberated) <= {1, 2}


JOURNAL_CHARACTERS = ("caona", "kuku", "quebrantador", "sombras")
JOURNAL_ANIMAL_PAGES = 5
JOURNAL_GEM_PAGES = ("red", "blue", "green", "gold", "violet", "cemi", "sun")
JOURNAL_STORY_PAGES = 1  # 0.9.6: una sola area vacia
JOURNAL_SECTION_STARTS = (0, 4, 9, 16)
JOURNAL_PAGE_COUNT = 17


def journal_section(page: int) -> int:
    s = 0
    for i, start in enumerate(JOURNAL_SECTION_STARTS):
        if page >= start:
            s = i
    return s


def journal_animal_page(level: int) -> int:
    return JOURNAL_SECTION_STARTS[1] + max(0, min(4, level - 1))



def journal_story_unlocked(index: int, animals_freed: int) -> bool:
    # 0.9.6: Historia es una sola area vacia, siempre visible;
    # ya no hay entradas 1-5 que desbloquear por animales.
    return index == 0
