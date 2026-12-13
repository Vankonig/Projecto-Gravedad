#!/usr/bin/env python3
"""Modelo de balance de Borikén 0.7.0 — tablero real, jugador imperfecto.

Uso:  python3 tools/balance_060.py [partidas_por_celda] [semilla]

Cambios 0.6.0 respecto a la 0.5.0: 10 corazones (expulsada y ataque = 1
corazón), verde = escudo con tope 5 (1 por cada 3 verdes) + carga de
Corazón, azul sin escudo, cemí (40 perforante, comodín, máx 1 en tablero,
1 por pelea en spawns / 2 en bosses, se va con la línea), 2 jefes nuevos
(Múcaro: oscuridad, solo visual en el modelo; Sapo: lodo que bloquea
swaps), loop de 55 con sombras en grupo (parejas en Normal, tríos en
Hard) y líneas 4.5/4.0/3.5/3.5/3.5 s en Normal. Si un nivel se vuelve
imposible, la perilla es el HP del enemigo, NUNCA el tiempo de línea.

Cambios 0.7.0 respecto a la 0.6.0: dificultad CAOS por nodo (HP
1500/1800/2000/2200/2400, líneas 2.5/2.0/2.0/2.0/2.0 s, trucos 10-12 s,
grupos de sombras de 3-4 con HP x3, línea 2.5 s), Piedra del Sol (tipo 6:
25 perforante — William lo bajó de 45 — + 1 escudo, limpia todo el lodo
y la oscuridad, máx 1 en tablero, 1 por pelea en spawns / 2 en bosses,
nunca con la cemí) y CHECKS en vez de estrellas (el modelo no cambia:
completar es ganar).


No es una hoja de «daño por minuto» con números inventados: juega sobre
los espejos de verdad (board_logic_mirror + combat_logic_mirror), con el
tablero 6x8, las 4 líneas de arranque sin matches, líneas que empujan y
expulsan, gracia tras girar, rocas, raíces, el viraje forzado del culebrón
(con su ventana de 6 s sin ataques), cascadas, rayos de 4/cruce, corazones
de 5+, Corazón automático y multiplicador de amatista. Las frecuencias de
4/5, cadenas y desbordes SALEN del tablero, no se suponen.

Lo que sí es supuesto —y está aquí, a la vista, en PROFILES— es la mano:

    lento   piensa 6.5 s por acción, ve el match el 72% de las veces,
            elige al azar entre los que hay, se le ocurre girar el 35%
    medio   4.6 s, ve el 88%, elige el mejor de una muestra de 4,
            gira en mente el 65%
    bueno   3.4 s, ve el 97%, elige el mejor de 10, gira en mente el 90%

«Pensar» corre con los relojes del juego; la animación (~0.35 s de swap,
~0.45 s por escalón, giro con recargo físico) suma tiempo real pero para
los relojes, igual que en la escena. El bot valora solo el PRIMER escalón
de cada jugada (nadie ve la cascada entera) y solo gira +-90 grados. Si no
ve match, acomoda la pila, gira a ciegas o espera la línea, como una
persona. Aun así ve TODOS los swaps candidatos antes de «no verlos»: es
más ordenado que una mano de verdad, así que las duraciones de aquí son
un suelo razonable, no una promesa. El playtest de William manda.

Objetivos pedidos: juey ~60 s, guabá ~90 s, culebrón ~120 s para el
jugador medio girando bien, y perder posible si se duerme (fila dormido).
"""

from __future__ import annotations

import random
import statistics
import sys
from dataclasses import dataclass, replace

import combat_logic_mirror as C
from board_logic_mirror import CLOCKWISE_ORDER, Board, Gravity, lanes

PROFILES = {
    #          pensar  ve    muestra  piensa-en-girar
    "lento": dict(think=6.5, see=0.72, sample=1, rotate=0.35),
    "medio": dict(think=4.6, see=0.88, sample=4, rotate=0.65),
    "bueno": dict(think=3.4, see=0.97, sample=10, rotate=0.90),
}
TARGETS = {1: 60, 2: 90, 3: 120, 4: 150, 5: 180}
HARD_TARGETS = {1: 120, 2: 150, 3: 180, 4: 210, 5: 240}  # objetivo Hard en manos buenas
SPAWN_TARGETS = {0: 30, 1: 35, 2: 40, 3: 40, 4: 45}  # pelea de spawn: 30-45 s
MAX_SECONDS = 600


@dataclass
class Result:
    outcome: str          # liberado | caido | techo
    seconds: float        # tiempo real, animaciones incluidas
    player_hp: int
    enemy_hp: int
    actions: int = 0
    matches: int = 0      # cascadas que cobraron algo
    turns: int = 0        # giros del jugador
    gravity_hits: int = 0
    lane_clears: int = 0
    blasts: int = 0
    hearts: int = 0
    multiplier_hits: int = 0
    chains2: int = 0      # escalones de cadena x2+
    expelled: int = 0
    gems_cleared: int = 0
    suns: int = 0  # 0.7.0: soles cobrados (limpieza, no daño)


def line_types(rng: random.Random, count: int) -> list[int]:
    """Como randomLineTypes de la escena: sin 3 iguales seguidas."""
    out: list[int] = []
    while len(out) < count:
        t = rng.randrange(5)
        if len(out) >= 2 and out[-1] == t and out[-2] == t:
            continue
        out.append(t)
    return out


class Game:
    def __init__(self, spec, rng: random.Random, profile: dict | None,
                 shadow=None):
        # spec = LevelSpec (jefe) o ShadowFight (spawn); shadow != None
        # marca pelea de sombras en grupo.
        self.spec, self.rng, self.profile = spec, rng, profile
        self.shadow = shadow
        if shadow is not None:
            self.state = C.CombatState.from_shadow(shadow)
            self.is_boss_fight = False
        else:
            self.state = C.CombatState(spec)
            self.is_boss_fight = True
        self.base = Gravity.DOWN       # gravedad del jugador
        self.boss_offset = 0
        self.boss_direction = 1
        self.boss_window = 0.0
        self.line_timer = self.attack_timer = self.boss_timer = 0.0
        self.trick_timer = 0.0
        self.cemi_lines = 0  # líneas jugadas (la 1ª nunca siembra cemí)
        self.tricks = 0
        self.grace_used = False
        self.real = 0.0
        self.next_id = 1
        self.r = Result("techo", 0.0, C.PLAYER_MAX_HP,
                      shadow.total_hp if shadow is not None else spec.enemy_hp)
        for _ in range(200):
            self.board = Board()
            self.next_id = 1
            for _ in range(4):
                self._insert_line_raw(Gravity.DOWN)
            if not self.board.find_matches():
                break
        self.board.begin_fight(is_boss=self.is_boss_fight)

    # -- números unificados jefe/spawn (ShadowFight no tiene todos los campos) --
    @property
    def line_seconds(self) -> float:
        return self.shadow.line_interval if self.shadow is not None else self.spec.line_interval

    @property
    def attack_seconds(self) -> float:
        return self.shadow.attack_interval if self.shadow is not None else self.spec.attack_interval

    @property
    def grace_seconds(self) -> float:
        if self.shadow is not None:
            if self.shadow.chaos:
                return C.CHAOS_LINE_GRACE_SECONDS
            return C.HARD_LINE_GRACE_SECONDS if self.shadow.hard else C.LINE_GRACE_SECONDS
        return self.spec.grace_seconds

    # -- gravedad y tablero --
    @property
    def gravity(self) -> Gravity:
        i = CLOCKWISE_ORDER.index(self.base)
        return CLOCKWISE_ORDER[(i + self.boss_offset) % 4]

    def _insert_line_raw(self, gravity):
        count = len(lanes(gravity))
        result = self.board.insert_line(gravity, line_types(self.rng, count),
                                        self.next_id)
        self.next_id += count
        return result

    def resolve(self, gravity_hit: bool, tenths: int = 10) -> bool:
        """Cascada entera + Corazones automáticos al cerrarla (el contrato)."""
        matched_any = self._cascade(gravity_hit, tenths)
        while True:
            event = self.state.take_auto_heart()
            if event is None:
                return matched_any
            self.r.hearts += 1
            self.real += 0.55                       # animación del Corazón
            self.board.break_all_rocks()
            self.board.release_all_roots()
            self.board.release_all_mud()
            self.board.settle(self.gravity)
            self._cascade(False, 10)                # causa power, cadena 1

    def _cascade(self, gravity_hit: bool, tenths: int) -> bool:
        chain, matched = 1, False
        while True:
            step = self.board.find_match_step(self.gravity)
            if step.is_empty:
                return matched
            matched = True
            self.r.lane_clears += step.lane_clears
            self.r.blasts += step.heart_blasts
            self.r.suns += step.sun_cleared
            self.r.gems_cleared += len(step.cleared)
            self.r.chains2 += chain >= 2
            self.state.apply(C.MatchEffects.compute_step(
                step, chain, gravity_hit, tenths))
            self.board.apply_match_step(step)
            self.board.release_mud_adjacent(step.cleared_positions)
            self.board.settle(self.gravity)
            self.real += 0.45
            chain += 1

    def turn_to(self, effective: Gravity) -> None:
        """Giro efectivo (jugador, jefe o vuelta): gracia, raíces, Golpe."""
        if effective is self.gravity:
            return
        i = CLOCKWISE_ORDER.index(effective)
        self.base = CLOCKWISE_ORDER[(i - self.boss_offset) % 4]
        if not self.grace_used:
            self.grace_used = True
            interval = C.line_interval(self.line_seconds,
                                       self.gravity.is_vertical)
            self.line_timer = min(self.line_timer,
                                  max(0.0, interval - self.grace_seconds))
        self.board.on_gravity_changed()
        cascade = self.state.begin_gravity_cascade()
        self.board.settle(self.gravity)
        self.real += 0.55
        matched = self.resolve(True, cascade.multiplier_tenths)
        self.state.end_gravity_cascade(cascade, matched)
        self.r.gravity_hits += matched
        self.r.multiplier_hits += bool(matched and cascade.reserved_charge)
        self.r.matches += matched

    # -- relojes --
    def advance(self, seconds: float) -> None:
        """Tiempo activo: líneas, ataques y jefe vencen en orden."""
        left = seconds
        while left > 1e-9 and not self.over:
            interval = C.line_interval(self.line_seconds,
                                       self.gravity.is_vertical)
            # 0.9.0 anti-vacío
            self.line_timer = C.anti_void_timer(
                self.line_timer, interval, self.board.playable_gem_count())
            if getattr(self, "freeze_left", 0) > 0:
                step = min(left, self.freeze_left)
                self.freeze_left -= step
                self.real += step
                left -= step
                continue
            waits = [("linea", interval - self.line_timer)]
            if self.boss_window > 0:
                waits.append(("vuelta", self.boss_window))
            else:
                waits.append(("ataque", self.attack_seconds - self.attack_timer))
                if getattr(self.spec, "boss_turn_interval", 0):
                    waits.append(("jefe", self.spec.boss_turn_interval - self.boss_timer))
                trick = self._trick()
                if trick[0] != "none":
                    waits.append(("truco", trick[1] - self.trick_timer))
                if (C.PARTE090_SHADOW_TRICKS and self.shadow is not None
                        and C.shadow_trick_for_node(self.shadow.node)):
                    waits.append(("strick", C.shadow_trick_interval(
                        self.shadow.difficulty) - getattr(self, "strick_timer", 0.0)))
            event, wait = min(waits, key=lambda w: w[1])
            step = min(left, max(0.0, wait))
            self.real += step
            left -= step
            self.line_timer += step
            if self.boss_window > 0:
                self.boss_window -= step
            else:
                self.attack_timer += step
                self.boss_timer += step
                self.trick_timer += step
                self.strick_timer = getattr(self, "strick_timer", 0.0) + step
            if step < wait - 1e-9:
                break
            if event == "linea":
                self.new_line()
            elif event == "strick":
                self.strick_timer = 0.0
                kind = C.shadow_trick_for_node(self.shadow.node)
                if kind == "stealAbility":
                    self.state.ability_charge = max(
                        0, self.state.ability_charge - 15)
                elif kind == "dropRock":
                    open_lanes = [i for i, lane in enumerate(lanes(self.gravity))
                                  if any(self.board.gem_at(p) is None for p in lane)]
                    if open_lanes:
                        self.rng.shuffle(open_lanes)
                        placed = self.board.add_rocks(self.gravity, open_lanes[:1],
                                                      C.MAX_ROCKS, self.next_id)
                        self.next_id += len(placed)
                # darkenRow: visual, sin efecto en lógica
            elif event == "truco":
                self.trick_timer = 0.0
                self.do_trick()
            elif event == "ataque":
                self.attack()
            elif event == "jefe":
                self.boss_timer = 0.0
                self.boss_offset = self.boss_direction
                self.boss_direction = -self.boss_direction
                self.boss_window = C.BOSS_TURN_WINDOW_SECONDS
                self._boss_turned()
            else:
                self.boss_window = 0.0
                self.boss_offset = 0
                self._boss_turned()

    def _boss_turned(self) -> None:
        # El offset ya cambió: misma ceremonia que un giro, sin tocar base.
        if not self.grace_used:
            self.grace_used = True
            interval = C.line_interval(self.line_seconds,
                                       self.gravity.is_vertical)
            self.line_timer = min(self.line_timer,
                                  max(0.0, interval - self.grace_seconds))
        self.board.on_gravity_changed()
        cascade = self.state.begin_gravity_cascade()
        self.board.settle(self.gravity)
        self.real += 0.55
        matched = self.resolve(True, cascade.multiplier_tenths)
        self.state.end_gravity_cascade(cascade, matched)
        self.r.gravity_hits += matched
        self.r.multiplier_hits += bool(matched and cascade.reserved_charge)
        self.r.matches += matched

    def _trick(self):
        """(kind, intervalo) del truco del jefe actual; ('none', 0) si no hay."""
        if self.shadow is not None:
            return ("none", 0.0)
        t = self.spec.trick
        if t.kind == "darkness":
            return ("darkness", t.interval)
        if t.kind == "mud":
            return ("mud", t.interval)
        return ("none", 0.0)

    def do_trick(self) -> None:
        kind, _ = self._trick()
        self.tricks += 1
        if kind == "darkness":
            return  # la oscuridad es visual: el tablero sigue jugable
        if kind == "mud":
            ids = [g.id for _, g in self.board.all_gems()
                   if not g.is_rock and not self.board.is_muddy(g.id)]
            self.rng.shuffle(ids)
            self.board.mud_gems(ids[:self.spec.trick.count],
                                8, 8)

    def new_line(self) -> None:
        self.line_timer = 0.0
        self.grace_used = False
        self.cemi_lines += 1
        result = self._insert_line_raw(self.gravity)
        # 0.9.0: Cemí y Sol mismo 18% a partir de la 2ª línea.
        roll = C.special_roll(self.rng.random()) if self.cemi_lines >= 2 else None
        if roll == "cemi":
            lane = self.rng.randrange(len(lanes(self.gravity)))
            placed = self.board.spawn_cemi(self.gravity, lane, False, self.next_id)
            if placed is not None:
                self.next_id += 1
        elif roll == "sun":
            lane = self.rng.randrange(len(lanes(self.gravity)))
            placed = self.board.spawn_sun(self.gravity, lane, False, self.next_id)
            if placed is not None:
                self.next_id += 1
        out = [e for e in result.expelled if not e[1].is_rock]
        self.r.expelled += len(out)
        if out:
            self.state.hurt_player(len(out) * C.EXPELLED_DAMAGE)
        self.real += 0.30
        self.r.matches += self.resolve(False)

    def attack(self) -> None:
        self.attack_timer = 0.0
        self.state.hurt_player(self.spec.attack_damage)
        self.real += 0.40
        if getattr(self.spec, "rocks_per_attack", 0):
            open_lanes = [i for i, lane in enumerate(lanes(self.gravity))
                          if any(self.board.gem_at(p) is None for p in lane)]
            self.rng.shuffle(open_lanes)
            placed = self.board.add_rocks(
                self.gravity, open_lanes[:self.spec.rocks_per_attack],
                C.MAX_ROCKS, self.next_id)
            self.next_id += len(placed)
        if getattr(self.spec, "roots_per_attack", 0):
            ids = [g.id for _, g in self.board.all_gems()
                   if not g.is_rock and not self.board.is_rooted(g.id)]
            self.rng.shuffle(ids)
            self.board.root_gems(ids[:self.spec.roots_per_attack],
                                 C.MAX_ROOTED, C.MIN_FREE_GEMS)

    @property
    def over(self) -> bool:
        return self.state.enemy_liberated or self.state.player_down

    # -- la mano --
    def _score(self, step, gravity_hit: bool) -> float:
        fx = C.MatchEffects.compute_step(
            step, 1, gravity_hit,
            self.state.pending_multiplier_tenths if gravity_hit else 10)
        dealt = sum(C.damage_taken(p.raw, p.kind, self.state.boss_shield)
                    for p in fx.packets)
        # Daño manda; escudo/cura/cargas y despejar la pila también tiran.
        need = 1.5 if self.state.player_hp <= 3 else 0.5  # corazones, no 100 HP
        return (dealt + need * (fx.sun_heal + fx.heal)
                + 2.0 * (fx.heart_charge + fx.gravity_charge)
                + 1.5 * len(step.cleared) + self.rng.gauss(0, 4))

    def candidates(self):
        g = self.gravity
        if g.is_vertical:
            pairs = [((x, y), (x + 1, y)) for y in range(8) for x in range(5)]
        else:
            pairs = [((x, y), (x, y + 1)) for x in range(6) for y in range(7)]
        swaps = []
        for a, b in pairs:
            if self.board.gem_at(a) is None and self.board.gem_at(b) is None:
                continue
            if not self.board.can_swap(a, b, g):
                continue
            trial = self.board.copy()
            trial.swap(a, b)
            trial.settle(g)
            step = trial.find_match_step(g)
            if not step.is_empty:
                swaps.append((self._score(step, False), ("swap", a, b)))
        turns = []
        i = CLOCKWISE_ORDER.index(g)
        for d in (1, -1):                       # +-90: lo que hace una mano
            target = CLOCKWISE_ORDER[(i + d) % 4]
            trial = self.board.copy()
            trial.on_gravity_changed()
            trial.settle(target)
            step = trial.find_match_step(target)
            if not step.is_empty:
                # Girar el teléfono cuesta un pelo más que un dedo.
                turns.append((self._score(step, True) - 3.0, ("turn", target)))
        return swaps, turns

    def act(self) -> None:
        p = self.profile
        self.r.actions += 1
        # 0.9.1 Parte 2: supers vivos en el modelo (Quieto a mitad
        # si aprieta, Cuatro Cielos con barra llena; la azul carga).
        # Amuletos fuera del modelo (default ninguno) y trucos de
        # sombra dormidos (Parte 3), como en el juego.
        if self.state.kuku_ready and self.state.spend_kuku():
            self.attack_timer = max(0.0, self.attack_timer
                                    - C.KUKU_DELAY_SECONDS)
            self.line_timer = max(0.0, self.line_timer
                                  - C.KUKU_DELAY_SECONDS)
        if C.PARTE090_SUPERS and self.state.ability_charge >= C.SUPER_MAX_CHARGE:
            self.state.ability_charge -= C.SUPER_MAX_CHARGE
            self.r.turns += 4
            for _ in range(4):
                if self.over:
                    break
                i = CLOCKWISE_ORDER.index(self.gravity)
                self.turn_to(CLOCKWISE_ORDER[(i + 1) % 4])
                self.real += 0.4
            return
        if (C.PARTE090_SUPERS
                and C.SUPER_HALF_CHARGE <= self.state.ability_charge < C.SUPER_MAX_CHARGE
                and (self.state.player_hp <= 2
                     or self.attack_seconds - self.attack_timer < 3.0)):
            self.state.ability_charge -= C.SUPER_HALF_CHARGE
            diff = self.shadow.difficulty if self.shadow else self.spec.difficulty
            self.freeze_left = C.super_freeze_seconds(diff)
        swaps, turns = self.candidates()
        pool = list(swaps)
        if turns and (not swaps or self.rng.random() < p["rotate"]):
            pool += turns
        if pool and self.rng.random() < p["see"]:
            sample = self.rng.sample(pool, min(len(pool), p["sample"]))
            move = max(sample, key=lambda c: c[0])[1]
            if move[0] == "swap":
                self.board.swap(move[1], move[2])
                self.board.settle(self.gravity)
                self.real += 0.35
                self.r.matches += self.resolve(False)
            else:
                self.r.turns += 1
                self.real += 0.5                # virar el aparato de verdad
                self.turn_to(move[1])
            return
        # No vio nada (o no hay): acomodar, girar a ciegas o esperar.
        roll = self.rng.random()
        g = self.gravity
        if roll < 0.55:
            pairs = [((x, y), (x + 1, y)) for y in range(8) for x in range(5)] \
                if g.is_vertical else \
                [((x, y), (x, y + 1)) for x in range(6) for y in range(7)]
            legal = [(a, b) for a, b in pairs
                     if self.board.can_swap(a, b, g)
                     and (self.board.gem_at(a) or self.board.gem_at(b))]
            if legal:
                a, b = self.rng.choice(legal)
                self.board.swap(a, b)
                self.board.settle(g)
                self.real += 0.35
                self.r.matches += self.resolve(False)
        elif roll < 0.85:
            i = CLOCKWISE_ORDER.index(g)
            self.r.turns += 1
            self.real += 0.5
            self.turn_to(CLOCKWISE_ORDER[(i + self.rng.choice((1, -1))) % 4])
        else:
            self.advance(2.0)

    def play(self) -> Result:
        while not self.over and self.real < MAX_SECONDS:
            if self.profile is None:            # dormido: ni un dedo
                self.advance(5.0)
                continue
            think = max(1.2, self.rng.gauss(self.profile["think"],
                                            self.profile["think"] * 0.28))
            self.advance(think)
            if not self.over:
                self.act()
        self.r.seconds = self.real
        self.r.player_hp = self.state.player_hp
        self.r.enemy_hp = self.state.enemy_hp
        self.r.outcome = ("liberado" if self.state.enemy_liberated
                          else "caido" if self.state.player_down else "techo")
        return self.r


def run(spec, profile_name: str, games: int, seed: int, shadow=None) -> list[Result]:
    out = []
    tag = shadow.node if shadow is not None else spec.number
    for i in range(games):
        rng = random.Random(f"{seed}-{tag}-{profile_name}-{i}")
        out.append(Game(spec, rng, PROFILES.get(profile_name), shadow).play())
    return out


def run_shadow(node: int, hard: bool, group_size: int, profile_name: str,
               games: int, seed: int, difficulty: str | None = None) -> list[Result]:
    if difficulty is not None:
        fight = C.ShadowFight.for_node_difficulty(node, difficulty, group_size)
    else:
        fight = C.ShadowFight.for_node(node, hard, group_size)
    return run(fight, profile_name, games, seed, shadow=fight)


def summarize(name: str, results: list[Result]) -> str:
    wins = [r for r in results if r.outcome == "liberado"]
    losses = [r for r in results if r.outcome == "caido"]
    def med(rows, attr):
        return statistics.median(getattr(r, attr) for r in rows) if rows else float("nan")
    def per_min(attr):
        rows = wins or results
        return statistics.median(getattr(r, attr) * 60 / max(1, r.seconds)
                                 for r in rows)
    line = (f"  {name:<8} gana {len(wins):>3}/{len(results)}"
            f"  pierde {len(losses):>3}")
    if wins:
        times = sorted(r.seconds for r in wins)
        line += (f"  victoria mediana {med(wins, 'seconds'):6.1f} s"
                 f"  (p25 {times[len(times)//4]:.0f} / p75 {times[3*len(times)//4]:.0f})"
                 f"  vida al salir {med(wins, 'player_hp'):.0f}")
    if losses:
        line += f"  derrota mediana {med(losses, 'seconds'):.0f} s"
    line += (f"\n           matches/min {per_min('matches'):.1f}"
             f" · giros/min {per_min('turns'):.1f}"
             f" · Golpes/min {per_min('gravity_hits'):.1f}"
             f" · rayos/partida {med(wins or results, 'lane_clears'):.0f}"
             f" · corazones-5 {statistics.mean(r.blasts for r in wins or results):.2f}"
             f" · Corazones {statistics.mean(r.hearts for r in wins or results):.2f}"
             f" · soles/partida {statistics.mean(r.suns for r in wins or results):.2f}"
             f" · Golpes x1.5+ {med(wins or results, 'multiplier_hits'):.0f}"
             f" · cadenas x2+ {med(wins or results, 'chains2'):.0f}"
             f" · expulsadas {med(wins or results, 'expelled'):.0f}")
    return line


def main() -> int:
    games = int(sys.argv[1]) if len(sys.argv) > 1 else 80
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 20261211
    print(f"Borikén 0.7.0 — {games} partidas por celda, semilla {seed}")
    print("Líneas Normal 4.5/4.0/3.5/3.5/3.5 s, Hard 3.5/3.0/2.5/3.0/2.5 s, "
          "Caos 2.5/2.0/2.0/2.0/2.0 s; gracia 3.0/2.5/2.0 s; Mina 6.0->3.0 s; "
          "10 corazones; escudo tope 5; cemí 40; sol 25 + 1 escudo.")
    print("Daño/gema", C.DAMAGE_PER_GEM, "· Golpe +", C.GRAVITY_HIT_PER_GEM,
          "· rayo +", C.LANE_CLEAR_DAMAGE, "· 5+ +", C.HEART_BLAST_DAMAGE,
          "· Corazón", C.HEART_DAMAGE, "/", C.HEART_COST,
          "· cristal", f"{C.BOSS_NORMAL_PERCENT}%/{C.BOSS_GRAVITY_PERCENT}%",
          "· expulsada", C.EXPELLED_DAMAGE, "corazón · cemí", C.CEMI_DAMAGE,
          "· sol", C.SUN_DAMAGE, "+1 escudo")
    for spec in C.LEVELS:
        print(f"\n{spec.number}. {spec.place} — {spec.enemy}: HP {spec.enemy_hp},"
              f" ataca {spec.attack_damage} corazón cada {spec.attack_interval:g} s,"
              f" línea {spec.line_interval:g} s"
              f" (lateral {C.line_interval(spec.line_interval, False):g} s),"
              f" objetivo medio ~{TARGETS[spec.number]} s")
        for name in ("lento", "medio", "bueno", "dormido"):
            print(summarize(name, run(spec, name, games, seed)))
    for spec in (C.hard_spec(n) for n in (1, 2, 3, 4, 5)):
        print(f"\nHARD {spec.number}. {spec.place} — {spec.enemy}: HP {spec.enemy_hp},"
              f" ataca {spec.attack_damage} corazón cada {spec.attack_interval:g} s,"
              f" línea {spec.line_interval:g} s"
              f" (lateral {C.line_interval(spec.line_interval, False):g} s),"
              f" objetivo bueno ~{HARD_TARGETS[spec.number]} s")
        for name in ("medio", "bueno", "dormido"):
            print(summarize(name, run(spec, name, games, seed)))
    for seg, node in ((0, 1), (1, 12), (2, 23), (3, 34), (4, 45)):
        f0 = C.ShadowFight.for_node(node, False, 1)
        print(f"\nSPAWN tramo {seg} (nodo {node}): HP {f0.total_hp},"
              f" línea {f0.line_interval:g} s, objetivo ~{SPAWN_TARGETS[seg]} s")
        for gs, name in ((1, "medio"), (2, "medio"), (1, "bueno"), (2, "bueno")):
            print(summarize(f"Normal x{gs} {name}",
                            run_shadow(node, False, gs, name, games, seed)))
        f1 = C.ShadowFight.for_node(node, True, 1)
        print(f"SPAWN HARD tramo {seg} (nodo {node}): HP {f1.total_hp},"
              f" línea {f1.line_interval:g} s")
        for gs, name in ((1, "medio"), (2, "medio"), (3, "medio"),
                          (1, "bueno"), (2, "bueno"), (3, "bueno")):
            print(summarize(f"Hard x{gs} {name}",
                            run_shadow(node, True, gs, name, games, seed)))
    for spec in (C.chaos_spec(n) for n in (1, 2, 3, 4, 5)):
        print(f"\nCAOS {spec.number}. {spec.place} — {spec.enemy}: HP {spec.enemy_hp},"
              f" ataca {spec.attack_damage} corazón cada {spec.attack_interval:g} s,"
              f" línea {spec.line_interval:g} s"
              f" (lateral {C.line_interval(spec.line_interval, False):g} s),"
              f" objetivo: solo el bueno, con suerte")
        for name in ("medio", "bueno", "dormido"):
            print(summarize(name, run(spec, name, games, seed)))
    for seg, node in ((0, 1), (1, 12), (2, 23), (3, 34), (4, 45)):
        f2 = C.ShadowFight.for_node_difficulty(node, "chaos", 1)
        print(f"\nSPAWN CAOS tramo {seg} (nodo {node}): HP {f2.total_hp},"
              f" línea {f2.line_interval:g} s, grupos de 3-4")
        for gs, name in ((3, "medio"), (4, "medio"),
                          (3, "bueno"), (4, "bueno")):
            print(summarize(f"Caos x{gs} {name}",
                            run_shadow(node, False, gs, name, games, seed,
                                       difficulty="chaos")))
    print("\nMina Libre: línea "
          + " · ".join(f"{t}s->{C.mina_line_interval(t, True):.2f}s"
                       for t in (0, 60, 120, 180, 240, 600))
          + " (vertical; lateral x1.5). 0.6.0: 6.0 - t/60, suelo 3.0.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
