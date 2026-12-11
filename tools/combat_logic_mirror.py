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
PLAYER_MAX_HP = 10  # 0.6.0: 10 CORAZONES ROJOS (el nombre se queda por la escena)
SHIELD_MAX = 5  # 0.6.0 (William): máximo 5 escudos; cada uno absorbe 1 golpe

# Daño base por gema cobrada, sea match, barrida por el rayo o explotada.
DAMAGE_PER_GEM = {0: 7, 1: 3, 2: 3, 3: 5, 4: 4}
GREEN_GEMS_PER_SHIELD = 3     # 1 escudo por cada 3 verdes (cadena incluida)
GREEN_GEMS_PER_HEART_CHARGE = 3  # 1 carga de Corazón por cada 3 verdes
CEMI_DAMAGE = 40  # 0.6.0: William la bajó de 60; fijo, sin cadena ni multiplicador
CEMI_HEART_CHARGE = 2
CHARGE_PER_GEM = 1              # guanín y amatista, 1 por gema

GRAVITY_HIT_PER_GEM = 4         # extra por CADA gema en un Golpe
LANE_CLEAR_DAMAGE = 12          # golpe plano del rayo, además de su lane
HEART_BLAST_DAMAGE = 36         # golpe plano del corazón de 5+, además del 3x3

HEART_COST = 6                  # cargas de guanín; se dispara SOLO
HEART_DAMAGE = 38               # atraviesa el cristal; rompe rocas y raíces

# Amatista: 3 cargas = x1.5, 6 = x2, 9 = x2.5 (tope). Se gastan solo las
# del umbral alcanzado, y solo si el Golpe cobra algo.
GRAVITY_CHARGE_MAX = 9
GRAVITY_MULTIPLIER_STEPS = ((9, 25), (6, 20), (3, 15))  # (cargas, décimas)

EXPELLED_DAMAGE = 1             # 0.6.0: 1 CORAZÓN por gema expulsada (era 4 de 100)
LINE_GRACE_SECONDS = 3.0        # gracia Normal tras girar (era 3.5)
HARD_LINE_GRACE_SECONDS = 2.5   # gracia Hard tras girar
TURN_TRANSITION_SECONDS = 0.42  # giro fluido visual, 0.35-0.5 s, easing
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
MINA_LINE_START = 6.0           # 0.6.0: era 7.0
MINA_LINE_FLOOR = 3.0           # 0.5.0: era 3.5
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
    freed_line: str = ""
    trick: object = None  # BossTrick; None = .none (los 3 primeros jefes)

    def __post_init__(self):
        if self.trick is None:
            object.__setattr__(self, "trick", BossTrick.none())

    @property
    def mystery_line(self) -> str:
        return self.tutorial[0] if self.tutorial else ""

# HP del modelo de tools/balance_040.py (tablero real, jugador imperfecto):
# jugador medio ~1 min / ~1.5 / ~2 min girando bien. Ver la tabla allí.
# 0.5.0: líneas 5.5/5.0/4.5 s (eran 7.5/7.0/6.5); una sola línea de
# misterio por nivel, sin párrafos; el truco se descubre jugando.
LEVELS = [
    LevelSpec(1, "La Vereda Mojada", "Juey Enredado", 200, 12.0, 1, 2, 0, 4.5, 0, False,
              "normal", LINE_GRACE_SECONDS, ("Algo brilla bajo el agua.",),
              "El juey se sacude el cristal y se va de lado, libre."),
    LevelSpec(2, "Las Raíces de la Ceiba", "Guabá de las Raíces", 270, 11.0, 1, 0, 4, 4.0, 0, False,
              "normal", LINE_GRACE_SECONDS, ("Las raíces se mueven solas.",),
              "La guabá se pierde entre las raíces de la ceiba, libre."),
    LevelSpec(3, "La Boca de la Cueva", "El Culebrón", 340, 11.0, 1, 0, 0, 3.5, 20.0, True,
              "normal", LINE_GRACE_SECONDS, ("Algo respira dentro de la cueva.",),
              "El culebrón suelta el fragmento y duerme en la cueva, libre."),
    LevelSpec(4, "El Árbol Hueco", "Múcaro", 330, 10.0, 1, 0, 0, 3.5, 0, False,
              "normal", LINE_GRACE_SECONDS, ("Algo parpadea en la oscuridad.",),
              "El múcaro abre los ojos, libre, y la noche se aclara.",
              BossTrick.darkness(25.0, 4.0)),
    LevelSpec(5, "La Charca Escondida", "Sapo Concho", 260, 10.0, 1, 0, 0, 3.5, 0, False,
              "normal", LINE_GRACE_SECONDS, ("Algo se mueve bajo el lodo.",),
              "El sapo concho se hunde en la charca, libre, sin dejar rastro.",
              BossTrick.mud(20.0, 3)),
]

HARD_HP = {1: 500, 2: 420, 3: 520, 4: 400, 5: 350}
STAR_TARGETS = {  # objetivo de tiempo para estrellas, por dificultad
    "normal": {1: 60.0, 2: 90.0, 3: 120.0, 4: 150.0, 5: 180.0},
    "hard": {1: 120.0, 2: 150.0, 3: 180.0, 4: 210.0, 5: 240.0},
}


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
    hard_line = {4: 3.0, 5: 2.5}.get(number, base.line_interval - 1.0)
    return replace(base, enemy_hp=HARD_HP[number],
                   attack_interval=base.attack_interval - 1.5,
                   attack_damage=1,
                   rocks_per_attack=base.rocks_per_attack + 1,
                   roots_per_attack=base.roots_per_attack + 2,
                   line_interval=hard_line,
                   boss_turn_interval=15.0 if base.boss_turn_interval else 0,
                   difficulty="hard", grace_seconds=HARD_LINE_GRACE_SECONDS,
                   trick=hard_trick)


def star_target_seconds(level: int, hard: bool) -> float:
    return STAR_TARGETS["hard" if hard else "normal"][level]


def stars_for(player_hp: int, seconds: float, level: int, hard: bool) -> int:
    # 0.6.0: player_hp son CORAZONES (0..10): 3 con 7+, 2 con 4+.
    target = star_target_seconds(level, hard)
    if player_hp >= 7 and seconds <= target * 1.15:
        return 3
    if player_hp >= 4 and seconds <= target * 1.6:
        return 2
    return 1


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


@dataclass(frozen=True)
class ShadowFight:
    """Pelea contra Sombras del Quebrantador (0.6.0)."""
    node: int
    segment: int
    hard: bool
    group_size: int
    hp_per_shadow: tuple
    line_interval: float
    attack_interval: float
    attack_damage: int = 1

    HP_BY_SEGMENT = (60, 80, 100, 100, 100)
    LINE_BY_SEGMENT = (4.5, 4.25, 4.0, 3.75, 3.5)

    @property
    def total_hp(self) -> int:
        return sum(self.hp_per_shadow)

    @staticmethod
    def split_hp(total: int, count: int) -> tuple:
        if count <= 0:
            return ()
        base, rest = total // count, total % count
        return tuple(base + 1 if i < rest else base for i in range(count))

    @staticmethod
    def group_size_for(node: int, hard: bool, roll: float) -> int:
        if not (1 <= node <= AdventureLoop.NODE_COUNT):
            return 1
        if hard:
            return 3 if roll < 0.30 else 2 if roll < 0.65 else 1
        return 2 if roll < 0.35 else 1

    @staticmethod
    def for_node(node: int, hard: bool, group_size: int) -> "ShadowFight":
        seg = AdventureLoop.segment(node)
        total = ShadowFight.HP_BY_SEGMENT[seg] * (2 if hard else 1)
        size = max(1, min(3 if hard else 2, group_size))
        return ShadowFight(node, seg, hard, size,
                           ShadowFight.split_hp(total, size),
                           ShadowFight.LINE_BY_SEGMENT[seg] - (0.5 if hard else 0),
                           10.5 if hard else 12.0, 1)

    def as_level_spec(self) -> LevelSpec:
        return LevelSpec(100 + self.node, "Aventura",
                         "Sombras del Quebrantador" if self.group_size > 1
                         else "Sombra del Quebrantador",
                         self.total_hp, self.attack_interval, self.attack_damage,
                         0, 0, self.line_interval, 0, False,
                         "hard" if self.hard else "normal",
                         HARD_LINE_GRACE_SECONDS if self.hard else LINE_GRACE_SECONDS,
                         ("Sombras en la oscuridad.",),
                         "Las sombras se deshacen en luz, libres." if self.group_size > 1
                         else "La sombra se deshace en luz, libre.")


@dataclass(frozen=True)
class DailyChallenge:
    """0.6.0: spawn aleatorio del loop con regla rara por fecha."""
    node: int
    rule: str  # rapid_lines | double_gravity | slow_attacks

    @property
    def level(self) -> int:
        return AdventureLoop.boss_level(self.node)

    @property
    def rule_text(self) -> str:
        return {"rapid_lines": "Líneas rapidísimas hoy",
                "double_gravity": "Golpes de Gravedad ×2 hoy",
                "slow_attacks": "La sombra ataca más despacio hoy"}[self.rule]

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
    shield: int = 0
    heal: int = 0
    heart_charge: int = 0
    gravity_charge: int = 0
    gems: int = 0

    @property
    def raw_damage(self) -> int:
        return sum(p.raw for p in self.packets)

    @staticmethod
    def compute(cleared_types, lane_clears: int, heart_blasts: int,
                chain: int, gravity_hit: bool,
                gravity_multiplier_tenths_value: int = 10,
                cemi_count: int = 0) -> "MatchEffects":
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
            packets.append(DamagePacket(t, kind, GEMS, scaled(counts[t] * per_gem)))
        if cemi_count > 0:
            # 0.6.0, CEMÍ: 40 perforante fijo por cemí, sin cadena ni multiplicador.
            packets.append(DamagePacket(5, PIERCING, GEMS, cemi_count * CEMI_DAMAGE))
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
        return MatchEffects(
            packets=tuple(packets),
            shield=(counts[2] * k) // GREEN_GEMS_PER_SHIELD,
            heal=0,
            heart_charge=(counts[3] * CHARGE_PER_GEM * k
                          + (counts[2] * k) // GREEN_GEMS_PER_HEART_CHARGE
                          + cemi_count * CEMI_HEART_CHARGE),
            gravity_charge=counts[4] * CHARGE_PER_GEM * k,
            gems=len(types),
        )

    @staticmethod
    def compute_step(step, chain: int, gravity_hit: bool,
                     gravity_multiplier_tenths_value: int = 10) -> "MatchEffects":
        return MatchEffects.compute(
            [c.gem.type for c in step.cleared], step.lane_clears,
            step.heart_blasts, chain, gravity_hit,
            gravity_multiplier_tenths_value, step.cemi_cleared)


@dataclass(frozen=True)
class AppliedDamage:
    packet: DamagePacket
    after_crystal: int   # lo que el cristal dejó pasar (sin tope de vida)
    dealt: int           # lo que de verdad bajó la barra


@dataclass
class AppliedEffects:
    damage: tuple = ()   # AppliedDamage en orden de paquetes
    shield_gained: int = 0
    healed: int = 0
    heart_charge_gained: int = 0
    gravity_charge_gained: int = 0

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
    shield: int = 0
    enemy_hp: int = 0
    heart_charge: int = 0      # SIN tope: el excedente no se pierde
    gravity_charge: int = 0    # tope 9 (x2.5)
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
        self.player_hp = PLAYER_MAX_HP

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
        for packet in fx.packets:  # colores 0..4 y luego planos, siempre
            after = damage_taken(packet.raw, packet.kind, self.boss_shield)
            applied.append(AppliedDamage(packet, after,
                                         self.hurt_enemy(packet.raw, packet.kind)))
        done = AppliedEffects(damage=tuple(applied))
        before = self.shield
        self.shield = min(SHIELD_MAX, self.shield + max(0, fx.shield))
        done.shield_gained = self.shield - before
        before = self.player_hp
        self.player_hp = min(PLAYER_MAX_HP, self.player_hp + max(0, fx.heal))
        done.healed = self.player_hp - before
        before = self.heart_charge
        self.heart_charge += max(0, fx.heart_charge)  # excedente intacto
        done.heart_charge_gained = self.heart_charge - before
        before = self.gravity_charge
        self.gravity_charge = min(GRAVITY_CHARGE_MAX,
                                  self.gravity_charge + max(0, fx.gravity_charge))
        done.gravity_charge_gained = self.gravity_charge - before
        return done

    def hurt_player(self, amount: int) -> tuple[int, int]:
        total = max(0, amount)
        absorbed = min(self.shield, total)
        self.shield -= absorbed
        hp_lost = min(self.player_hp, total - absorbed)
        self.player_hp -= hp_lost
        return absorbed, hp_lost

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
class GameProgress:
    liberated: set = field(default_factory=set)
    hard_liberated: set = field(default_factory=set)
    stars: dict = field(default_factory=dict)  # "nivel-dificultad" y "nN-dificultad"
    daily_done: set = field(default_factory=set)  # "yyyy-MM-dd"
    nodes_liberated: set = field(default_factory=set)       # 1..55, Normal
    nodes_hard_liberated: set = field(default_factory=set)  # 1..55, Hard
    shadows_liberated: int = 0  # 0..50
    LEVEL_COUNT = 5
    NODE_COUNT = 55

    def __post_init__(self):
        self.liberated = {n for n in self.liberated if 1 <= n <= self.LEVEL_COUNT}
        self.hard_liberated = {n for n in self.hard_liberated if 1 <= n <= self.LEVEL_COUNT}
        self.stars = {k: v for k, v in self.stars.items() if 1 <= v <= 3}
        self.nodes_liberated = {n for n in self.nodes_liberated if 1 <= n <= self.NODE_COUNT}
        self.nodes_hard_liberated = {n for n in self.nodes_hard_liberated if 1 <= n <= self.NODE_COUNT}
        self.shadows_liberated = max(0, min(50, self.shadows_liberated))

    @staticmethod
    def star_key(level: int, hard: bool) -> str:
        return f"{level}-{'hard' if hard else 'normal'}"

    def stars_for(self, level: int, hard: bool) -> int:
        return self.stars.get(self.star_key(level, hard), 0)

    def record_stars(self, level: int, hard: bool, new_stars: int) -> None:
        key = self.star_key(level, hard)
        self.stars[key] = max(self.stars.get(key, 0), min(3, max(1, new_stars)))

    def can_play(self, level: int) -> bool:
        if not (1 <= level <= self.LEVEL_COUNT):
            return False
        return level == 1 or (level - 1) in self.liberated

    def is_liberated(self, level: int) -> bool:
        return level in self.liberated

    @property
    def all_liberated(self) -> bool:
        return len(self.liberated) >= self.LEVEL_COUNT

    def liberate(self, level: int) -> bool:
        if not (1 <= level <= self.LEVEL_COUNT) or level in self.liberated:
            return False
        self.liberated.add(level)
        return True

    def can_play_hard(self, level: int) -> bool:
        """Hard SOLO si ese nivel ya se completó en Normal."""
        if not (1 <= level <= self.LEVEL_COUNT):
            return False
        return level in self.liberated

    def is_hard_liberated(self, level: int) -> bool:
        return level in self.hard_liberated

    def liberate_hard(self, level: int) -> bool:
        if not (1 <= level <= self.LEVEL_COUNT) or level in self.hard_liberated:
            return False
        self.hard_liberated.add(level)
        return True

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

    # -- Nodos 0.6.0 --
    def can_play_node(self, node: int) -> bool:
        if not (1 <= node <= self.NODE_COUNT):
            return False
        return node == 1 or (node - 1) in self.nodes_liberated

    def is_node_liberated(self, node: int) -> bool:
        return node in self.nodes_liberated

    def can_play_hard_node(self, node: int) -> bool:
        if not (1 <= node <= self.NODE_COUNT):
            return False
        return node in self.nodes_liberated

    def is_node_hard_liberated(self, node: int) -> bool:
        return node in self.nodes_hard_liberated

    def liberate_node(self, node: int) -> bool:
        if not (1 <= node <= self.NODE_COUNT) or node in self.nodes_liberated:
            return False
        self.nodes_liberated.add(node)
        if AdventureLoop.is_boss_node(node):
            self.liberated.add(AdventureLoop.boss_level(node))
        return True

    def liberate_hard_node(self, node: int) -> bool:
        if not (1 <= node <= self.NODE_COUNT) or node in self.nodes_hard_liberated:
            return False
        self.nodes_hard_liberated.add(node)
        if AdventureLoop.is_boss_node(node):
            self.hard_liberated.add(AdventureLoop.boss_level(node))
        return True

    @staticmethod
    def node_star_key(node: int, hard: bool) -> str:
        return f"n{node}-{'hard' if hard else 'normal'}"

    def node_stars_for(self, node: int, hard: bool) -> int:
        return self.stars.get(self.node_star_key(node, hard), 0)

    def record_node_stars(self, node: int, hard: bool, new_stars: int) -> None:
        key = self.node_star_key(node, hard)
        self.stars[key] = max(self.stars.get(key, 0), min(3, max(1, new_stars)))

    def add_shadows_liberated(self, count: int) -> int:
        self.shadows_liberated = max(0, min(50, self.shadows_liberated + max(0, count)))
        return self.shadows_liberated

    @property
    def shadows_freed_text(self) -> str:
        return f"Sombras liberadas: {self.shadows_liberated}/50"

    @property
    def all_nodes_liberated(self) -> bool:
        return len(self.nodes_liberated) >= self.NODE_COUNT


# --- Claves de UserDefaults y borrado (0.6.0) ---
class GameKeys:
    LIBERATED = "borikenLiberados"
    HARD_LIBERATED = "borikenHardLiberados"
    STARS = "borikenEstrellas"
    DAILY = "borikenDaily"
    NODES = "borikenNodos"
    NODES_HARD = "borikenNodosHard"
    SHADOWS = "borikenSombras"
    MINA_RECORD = "record"
    MINA_RECORD_CHAIN = "recordCadena"
    SOUND = "sonido"
    HAPTICS = "vibracion"
    SENSITIVITY = "sensibilidadAlta"
    DEVELOPER_UNLOCKED = "borikenDevUnlocked"
    # Borrado normal: progreso, sin récord de Mina ni ajustes.
    NORMAL_WIPE_KEYS = [LIBERATED, HARD_LIBERATED, STARS, DAILY,
                        NODES, NODES_HARD, SHADOWS]
    # Borrado de desarrollador: TODO, incluido récord y ajustes.
    ALL_KEYS = [LIBERATED, HARD_LIBERATED, STARS, DAILY,
                NODES, NODES_HARD, SHADOWS,
                MINA_RECORD, MINA_RECORD_CHAIN,
                SOUND, HAPTICS, SENSITIVITY, DEVELOPER_UNLOCKED]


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
    CONFIRMATION_TEXT = ("¿Seguro? Se borra todo: niveles, estrellas, fragmentos, "
                         "Bestiario y récord de Mina Libre")
    KEYS_TO_DELETE = GameKeys.ALL_KEYS

    @staticmethod
    def wipe(store: dict) -> list:
        """Borra TODAS las claves del juego de un almacén (dict que espeja
        UserDefaults) y devuelve las claves borradas."""
        deleted = [k for k in GameKeys.ALL_KEYS if k in store]
        for k in deleted:
            del store[k]
        return deleted
