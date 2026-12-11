"""Espejo en Python de ``CombatLogic.swift`` (Borikén 0.4.0).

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

Colores: 0 roja pega duro · 1 azul escudo y pega · 2 verde cura y pega ·
3 guanín pega atravesando el cristal y carga el Corazón · 4 amatista pega
y carga el multiplicador de gravedad.
"""

from __future__ import annotations

from dataclasses import dataclass, field

# --- CombatBalance (TODOS los números; espejo exacto del Swift) ---
PLAYER_MAX_HP = 100
SHIELD_MAX = 40

# Daño base por gema cobrada, sea match, barrida por el rayo o explotada.
DAMAGE_PER_GEM = {0: 7, 1: 3, 2: 3, 3: 5, 4: 4}
SHIELD_PER_BLUE_GEM = 4
HEAL_PER_GREEN_GEM = 3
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

EXPELLED_DAMAGE = 4             # era 6: líneas más rápidas, ritmo no castigo
LINE_GRACE_SECONDS = 3.5        # gracia tras girar, una por ciclo (era 4.0)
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
MINA_LINE_START = 8.0           # era 9.0
MINA_LINE_FLOOR = 3.5           # intacto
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


# HP del modelo de tools/balance_040.py (tablero real, jugador imperfecto):
# jugador medio ~1 min / ~1.5 / ~2 min girando bien. Ver la tabla allí.
LEVELS = [
    LevelSpec(1, "La Vereda Mojada", "Juey Enredado", 200, 12.0, 8, 2, 0, 7.5, 0, False),
    LevelSpec(2, "Las Raíces de la Ceiba", "Guabá de las Raíces", 325, 11.0, 10, 0, 4, 7.0, 0, False),
    LevelSpec(3, "La Boca de la Cueva", "El Culebrón", 480, 11.0, 12, 0, 0, 6.5, 20.0, True),
]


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
                gravity_multiplier_tenths_value: int = 10) -> "MatchEffects":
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
        if lane_clears > 0:
            packets.append(DamagePacket(
                None, GRAVITY if gravity_hit else NORMAL, LANE,
                scaled(lane_clears * LANE_CLEAR_DAMAGE)))
        if heart_blasts > 0:
            packets.append(DamagePacket(
                None, GRAVITY if gravity_hit else HEART, BLAST,
                scaled(heart_blasts * HEART_BLAST_DAMAGE)))
        return MatchEffects(
            packets=tuple(packets),
            shield=counts[1] * SHIELD_PER_BLUE_GEM * k,
            heal=counts[2] * HEAL_PER_GREEN_GEM * k,
            heart_charge=counts[3] * CHARGE_PER_GEM * k,
            gravity_charge=counts[4] * CHARGE_PER_GEM * k,
            gems=len(types),
        )

    @staticmethod
    def compute_step(step, chain: int, gravity_hit: bool,
                     gravity_multiplier_tenths_value: int = 10) -> "MatchEffects":
        return MatchEffects.compute(
            [c.gem.type for c in step.cleared], step.lane_clears,
            step.heart_blasts, chain, gravity_hit,
            gravity_multiplier_tenths_value)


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
class CombatState:
    level: LevelSpec
    player_hp: int = PLAYER_MAX_HP
    shield: int = 0
    enemy_hp: int = 0
    heart_charge: int = 0      # SIN tope: el excedente no se pierde
    gravity_charge: int = 0    # tope 9 (x2.5)

    def __post_init__(self):
        self.enemy_hp = self.level.enemy_hp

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
class GameProgress:
    liberated: set = field(default_factory=set)
    LEVEL_COUNT = 3

    def __post_init__(self):
        self.liberated = {n for n in self.liberated if 1 <= n <= self.LEVEL_COUNT}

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
