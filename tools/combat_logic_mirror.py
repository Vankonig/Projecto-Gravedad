"""Espejo en Python de ``CombatLogic.swift`` (Borikén: El Corazón Roto).

SINCRONÍA: mismos números y mismas reglas que el Swift, función por
función. Si cambia un número de balance en un sitio, cambia en el otro en
el mismo commit y se corre ``python3 tools/test_logic.py``. La definición
precisa de Golpe de Gravedad, el recorte de la gema especial de 4+ y el
porqué de cada número están comentados en CombatLogic.swift; aquí no se
repiten para que no diverjan dos explicaciones.

Colores: 0 roja daño · 1 azul escudo · 2 verde cura · 3 dorada carga del
Corazón · 4 violeta carga de Gravedad.
"""

from __future__ import annotations

from dataclasses import dataclass, field

# --- CombatBalance ---
PLAYER_MAX_HP = 100
SHIELD_MAX = 40
DAMAGE_PER_RED_GEM = 6
SHIELD_PER_BLUE_GEM = 4
HEAL_PER_GREEN_GEM = 3
CHARGE_PER_GEM = 1
GRAVITY_HIT_PER_GEM = 4
HEART_COST = 9
HEART_DAMAGE = 42
GRAVITY_POWER_COST = 8
GRAVITY_POWER_SHIELD = 10
GRAVITY_CHARGED_MULTIPLIER = 2
EXPELLED_DAMAGE = 6
MAX_ROCKS = 6
MAX_ROOTED = 8
MIN_FREE_GEMS = 8
BOSS_NORMAL_PERCENT = 40
BOSS_GRAVITY_MULTIPLIER = 2
TELEGRAPH_SECONDS = 2.5
BOSS_TURN_WARNING_SECONDS = 3.0
BOSS_TURN_WINDOW_SECONDS = 6.0

NORMAL, GRAVITY, HEART = "normal", "gravity", "heart"


def damage_taken(raw: int, kind: str, boss_shield: bool) -> int:
    if raw <= 0:
        return 0
    if not boss_shield:
        return raw
    if kind == NORMAL:
        return max(1, (raw * BOSS_NORMAL_PERCENT + 99) // 100)
    if kind == GRAVITY:
        return raw * BOSS_GRAVITY_MULTIPLIER
    return raw  # el Corazón atraviesa el cristal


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


LEVELS = [
    LevelSpec(1, "La Vereda Mojada", "Juey Enredado", 150, 12.0, 8, 2, 0, 10.0, 0, False),
    LevelSpec(2, "Las Raíces de la Ceiba", "Guabá de las Raíces", 200, 11.0, 10, 0, 4, 9.5, 0, False),
    LevelSpec(3, "La Boca de la Cueva", "El Culebrón", 280, 11.0, 12, 0, 0, 9.0, 20.0, True),
]


def spec(number: int) -> LevelSpec | None:
    return next((s for s in LEVELS if s.number == number), None)


@dataclass
class MatchEffects:
    damage: int = 0
    damage_kind: str = NORMAL
    shield: int = 0
    heal: int = 0
    heart_charge: int = 0
    gravity_charge: int = 0
    gems: int = 0

    @staticmethod
    def units(count: int) -> int:
        return count + max(0, count - 3)

    @staticmethod
    def compute(counts_by_type: dict, chain: int, gravity_hit: bool,
                gravity_charged: bool) -> "MatchEffects":
        k = max(1, chain)
        u = MatchEffects.units
        fx = MatchEffects(
            damage=u(counts_by_type.get(0, 0)) * DAMAGE_PER_RED_GEM * k,
            shield=u(counts_by_type.get(1, 0)) * SHIELD_PER_BLUE_GEM * k,
            heal=u(counts_by_type.get(2, 0)) * HEAL_PER_GREEN_GEM * k,
            heart_charge=u(counts_by_type.get(3, 0)) * CHARGE_PER_GEM * k,
            gravity_charge=u(counts_by_type.get(4, 0)) * CHARGE_PER_GEM * k,
            gems=sum(counts_by_type.values()),
        )
        if gravity_hit and fx.gems > 0:
            fx.damage += fx.gems * GRAVITY_HIT_PER_GEM * k
            fx.damage_kind = GRAVITY
            if gravity_charged:
                fx.damage *= GRAVITY_CHARGED_MULTIPLIER
        return fx


@dataclass
class AppliedEffects:
    damage_dealt: int = 0
    damage_kind: str = NORMAL
    shield_gained: int = 0
    healed: int = 0
    heart_charge_gained: int = 0
    gravity_charge_gained: int = 0


@dataclass
class CombatState:
    level: LevelSpec
    player_hp: int = PLAYER_MAX_HP
    shield: int = 0
    enemy_hp: int = 0
    heart_charge: int = 0
    gravity_charge: int = 0
    gravity_charged: bool = False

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
        return self.heart_charge >= HEART_COST

    @property
    def gravity_power_ready(self):
        return self.gravity_charge >= GRAVITY_POWER_COST and not self.gravity_charged

    def hurt_enemy(self, raw: int, kind: str) -> int:
        dealt = min(max(0, self.enemy_hp), damage_taken(raw, kind, self.boss_shield))
        self.enemy_hp -= dealt
        return dealt

    def apply(self, fx: MatchEffects) -> AppliedEffects:
        done = AppliedEffects(damage_kind=fx.damage_kind)
        done.damage_dealt = self.hurt_enemy(fx.damage, fx.damage_kind)
        before = self.shield
        self.shield = min(SHIELD_MAX, self.shield + max(0, fx.shield))
        done.shield_gained = self.shield - before
        before = self.player_hp
        self.player_hp = min(PLAYER_MAX_HP, self.player_hp + max(0, fx.heal))
        done.healed = self.player_hp - before
        before = self.heart_charge
        self.heart_charge = min(HEART_COST, self.heart_charge + max(0, fx.heart_charge))
        done.heart_charge_gained = self.heart_charge - before
        before = self.gravity_charge
        self.gravity_charge = min(GRAVITY_POWER_COST,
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

    def use_heart(self) -> int | None:
        if not self.heart_ready:
            return None
        self.heart_charge = 0
        return self.hurt_enemy(HEART_DAMAGE, HEART)

    def use_gravity_power(self) -> bool:
        if not self.gravity_power_ready:
            return False
        self.gravity_charge = 0
        self.gravity_charged = True
        self.shield = min(SHIELD_MAX, self.shield + GRAVITY_POWER_SHIELD)
        return True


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
