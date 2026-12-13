#!/usr/bin/env python3
"""Borikén 0.7.2: HP largos (desviación del x4), Caos ganable, barra
por cuartos y no-regresión de desbloqueo/progresión.

William pidió vida x4 ("una batalla dura muy poco"). El modelo
(tools/balance_072.py, 80 partidas/celda, pareado) dice que x4 ciego
rompe el juego: jefes Normal el medio 245/400 -> 20/400, Hard el
bueno 204/400 -> 2/400. La desviación mínima aplicada y probada aquí:

  - Jefes Normal/Hard x1.2 (mayor multiplicador uniforme con el medio
    ganando la mayoría en Normal: 208/400; x1.25 ya da 198/400).
  - Sombras Normal x3 (medio 261/400), Hard x2 sobre su HP 0.7.1
    (= x4 del base 0.7.1; bueno 297/400).
  - Caos re-escalado con el modelo: jefes 400/375/450/400/325 y
    sombras 240/300/360/360/360. HP nominal Caos < Hard pero > Normal;
    dificultad EFECTIVA > Hard (línea/ataque/truco/gracia más rápidos
    y, en el modelo, el bueno gana menos en Caos que en Hard en cada
    jefe y cada tramo). Los 1500-2400 de la 0.7.1 eran bueno 1/400.

También: barra de HP por cuartos (EnemyHPBar, contrato en
tools/INTEGRACION-072.md), primer nodo desbloqueado en progreso
nuevo/migrado/borrado y progresión secuencial 1->55 intacta.
Guardia Swift<->espejo para los HP y la barra (la divergencia que
causó el bloqueo de la 0.7.0 no se repite en silencio).

Uso: python3 tools/test_072.py
"""
from __future__ import annotations

import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import combat_logic_mirror as C  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
SWIFT = (ROOT / "ProyectoGravedad" / "CombatLogic.swift").read_text()
PROJECT_YML = (ROOT / "project.yml").read_text()

_passed = 0
_failed: list[str] = []


def check(name: str, ok: bool) -> None:
    global _passed
    if ok:
        _passed += 1
        print(f"  PASA  {name}")
    else:
        _failed.append(name)
        print(f"  FALLA {name}")


# HP exactos 0.7.1 (referencia) y 0.7.2 (aplicados).
OLD_BOSS = {"normal": (200, 270, 340, 330, 260),
            "hard": (500, 420, 520, 400, 350),
            "chaos": (1500, 1800, 2000, 2200, 2400)}
NEW_BOSS = {"normal": (228, 309, 390, 375, 294),  # 0.8.8: -5%
            "hard": (600, 505, 625, 480, 420),
            "chaos": (400, 375, 450, 400, 325)}
OLD_SHADOW = {"normal": (60, 80, 100, 100, 100),
              "hard": (120, 160, 200, 200, 200),
              "chaos": (180, 240, 300, 300, 300)}
NEW_SHADOW = {"normal": (180, 240, 300, 300, 300),
              "hard": (240, 320, 400, 400, 400),
              "chaos": (240, 300, 360, 360, 360)}
NODES = (1, 12, 23, 34, 45)


def boss_hp(diff: str) -> tuple:
    fn = {"normal": C.spec, "hard": C.hard_spec,
          "chaos": C.chaos_spec}[diff]
    return tuple(fn(n).enemy_hp for n in range(1, 6))


def shadow_hp(diff: str) -> tuple:
    return tuple(C.ShadowFight.for_node_difficulty(n, diff, 1).total_hp
                 for n in NODES)


def main() -> int:
    print("Borikén 0.7.2 — HP, Caos, barra por cuartos, progresión")

    # --- Versión ---
    check("versión 0.8.8 build 20 en project.yml",
          'MARKETING_VERSION: "0.8.8"' in PROJECT_YML
          and 'CURRENT_PROJECT_VERSION: "20"' in PROJECT_YML)
    check("bundle intacto com.vankonig.proyectogravedad",
          "PRODUCT_BUNDLE_IDENTIFIER: com.vankonig.proyectogravedad"
          in PROJECT_YML)

    # --- HP exactos y multiplicadores (desviación documentada) ---
    for diff in ("normal", "hard", "chaos"):
        check(f"jefes {diff}: HP exactos {NEW_BOSS[diff]}",
              boss_hp(diff) == NEW_BOSS[diff])
        check(f"sombras {diff}: HP total exactos {NEW_SHADOW[diff]}",
              shadow_hp(diff) == NEW_SHADOW[diff])
    check("jefes Hard = x1.2 de 0.7.1; Normal x1.2 -5% (0.8.8), NO x4",
          all(abs(new - old * 1.2) <= 5
              for old, new in zip(OLD_BOSS["hard"], NEW_BOSS["hard"]))
          and all(abs(new - old * 1.2 * 0.95) <= 5
                  for old, new in zip(OLD_BOSS["normal"],
                                      NEW_BOSS["normal"])))
    check("sombras Normal = x3 exacto de 0.7.1",
          all(new == old * 3 for old, new in
              zip(OLD_SHADOW["normal"], NEW_SHADOW["normal"])))
    check("sombras Hard = x2 exacto de su 0.7.1 (= x4 del base 0.7.1)",
          all(new == old * 2 for old, new in
              zip(OLD_SHADOW["hard"], NEW_SHADOW["hard"]))
          and all(new == old * 4 for old, new in
                  zip(OLD_SHADOW["normal"], NEW_SHADOW["hard"])))
    check("todo enemigo Normal/Hard dura más que en 0.7.1 (HP mayor)",
          all(new > old for diff in ("normal", "hard")
              for old, new in zip(OLD_BOSS[diff], NEW_BOSS[diff]))
          and all(new > old for diff in ("normal", "hard")
                  for old, new in zip(OLD_SHADOW[diff],
                                      NEW_SHADOW[diff])))

    # --- Caos: efectivo > Hard, nominal entre Normal y Hard ---
    check("HP Caos jefes: mayor que Normal y menor que Hard, en los 5",
          all(n < c < h for n, c, h in zip(NEW_BOSS["normal"],
                                           NEW_BOSS["chaos"],
                                           NEW_BOSS["hard"])))
    check("HP Caos sombras: mayor que Normal en los 5 tramos",
          all(c > n for n, c in zip(NEW_SHADOW["normal"],
                                    NEW_SHADOW["chaos"])))
    check("Caos jefes: línea, ataque y gracia más rápidos que Hard (x5)",
          all(C.chaos_spec(n).line_interval < C.hard_spec(n).line_interval
              and C.chaos_spec(n).attack_interval
              < C.hard_spec(n).attack_interval
              and C.chaos_spec(n).grace_seconds
              < C.hard_spec(n).grace_seconds
              for n in range(1, 6)))
    check("Caos jefes: truco/viraje más seguido que Hard (3, 4 y 5)",
          C.chaos_spec(3).boss_turn_interval
          < C.hard_spec(3).boss_turn_interval
          and C.chaos_spec(4).trick.interval
          < C.hard_spec(4).trick.interval
          and C.chaos_spec(5).trick.interval
          < C.hard_spec(5).trick.interval)
    check("Caos sombras: línea 2.5 y ataque 9.0, más rápidos que Hard",
          all(C.ShadowFight.for_node_difficulty(n, "chaos", 3).line_interval
              < C.ShadowFight.for_node_difficulty(n, "hard", 3).line_interval
              and C.ShadowFight.for_node_difficulty(n, "chaos", 3).attack_interval
              < C.ShadowFight.for_node_difficulty(n, "hard", 3).attack_interval
              for n in NODES))
    check("orden HP sombras: Normal < Hard en los 5 tramos",
          all(n < h for n, h in zip(NEW_SHADOW["normal"],
                                    NEW_SHADOW["hard"])))
    check("reparto de grupo suma el total en toda dificultad/grupo",
          all(sum(C.ShadowFight.for_node_difficulty(
                  node, diff, gs).hp_per_shadow)
              == C.ShadowFight.for_node_difficulty(
                  node, diff, gs).total_hp
              for diff in ("normal", "hard", "chaos")
              for node in NODES for gs in (1, 2, 3, 4)))

    # --- Barra por cuartos ---
    bar = C.enemy_hp_bar(800, 800)
    check("barra llena: fracción 1, 1000‰, 4 cuartos, intacta",
          (bar.fraction, bar.permille, bar.quarters_remaining,
           bar.quarters_lost, bar.stage)
          == (1.0, 1000, 4, 0, "intact")
          and bar.quarter_marks_hp == (600, 400, 200))
    bordes = [(601, 4, "intact"), (600, 3, "cracked"),
              (401, 3, "cracked"), (400, 2, "fractured"),
              (201, 2, "fractured"), (200, 1, "shattering"),
              (1, 1, "shattering"), (0, 0, "liberated")]
    check("cuarto se pierde EN el borde exacto (75/50/25%), grieta a juego",
          all((C.enemy_hp_bar(hp, 800).quarters_remaining,
               C.enemy_hp_bar(hp, 800).stage) == (q, st)
              for hp, q, st in bordes))
    check("fracción y permille recortados (hp>max, hp<0)",
          (C.enemy_hp_bar(900, 800).fraction,
           C.enemy_hp_bar(900, 800).permille,
           C.enemy_hp_bar(-5, 800).fraction,
           C.enemy_hp_bar(-5, 800).quarters_remaining)
          == (1.0, 1000, 0.0, 0))
    check("marcas de cuarto con división entera (max 410 -> 307/205/102)",
          C.enemy_hp_bar(410, 410).quarter_marks_hp == (307, 205, 102))
    check("cuartos y etapa nunca se contradicen (barrido hp 0..625)",
          all({4: "intact", 3: "cracked", 2: "fractured",
               1: "shattering", 0: "liberated"}[
                   C.enemy_hp_bar(hp, 625).quarters_remaining]
              == C.enemy_hp_bar(hp, 625).stage
              for hp in range(626)))
    check("caso degenerado max<=0 no rompe (vivo=4 cuartos, muerto=0)",
          (C.enemy_hp_bar(5, 0).quarters_remaining,
           C.enemy_hp_bar(0, 0).quarters_remaining) == (4, 0))
    st = C.CombatState(C.chaos_spec(3))
    check("CombatState.enemy_hp_bar: jefe Caos lleno (450, 4 cuartos)",
          (st.enemy_hp_bar.hp, st.enemy_hp_bar.max_hp,
           st.enemy_hp_bar.quarters_remaining) == (450, 450, 4))
    st.hurt_enemy(225, "piercing")
    check("tras 225 perforante: 225/450 = 50%, 2 cuartos, fractured",
          (st.enemy_hp, st.enemy_hp_bar.fraction,
           st.enemy_hp_bar.quarters_remaining, st.crystal_stage)
          == (225, 0.5, 2, "fractured"))
    sts = C.CombatState.from_shadow(
        C.ShadowFight.for_node_difficulty(45, "chaos", 4))
    check("barra de sombras = total del grupo (360, 4 cuartos)",
          (sts.enemy_hp_bar.max_hp, sts.enemy_hp_bar.quarters_remaining)
          == (360, 4))

    # --- Guardia Swift <-> espejo ---
    check("Swift: HP jefes Normal 228/309/390/375/294",
          all(f"enemyHP: {hp}," in SWIFT for hp in NEW_BOSS["normal"]))
    check("Swift: HP Hard 600/505/625/480/420 y Caos 400/375/450/400/325",
          "[1: 600, 2: 505, 3: 625, 4: 480, 5: 420]" in SWIFT
          and "[1: 400, 2: 375, 3: 450, 4: 400, 5: 325]" in SWIFT)
    check("Swift: tablas de sombras 180../240../240.. por dificultad",
          "hpBySegment = [180, 240, 300, 300, 300]" in SWIFT
          and "hpHardBySegment = [240, 320, 400, 400, 400]" in SWIFT
          and "hpChaosBySegment = [240, 300, 360, 360, 360]" in SWIFT)
    check("Swift: EnemyHPBar + enemyHPBarFor + CombatState.enemyHPBar",
          "struct EnemyHPBar" in SWIFT
          and "func enemyHPBarFor(hp: Int, maxHP: Int)" in SWIFT
          and "var enemyHPBar: EnemyHPBar" in SWIFT)
    check("gracia sombras Caos 2.0 s en Swift y espejo (no 3.0)",
          "chaos ? CombatBalance.chaosLineGraceSeconds" in SWIFT
          and C.ShadowFight.for_node_difficulty(
              1, "chaos", 3).as_level_spec().grace_seconds == 2.0)
    check("Swift: sin HP viejos de jefe (1500/1800/2000/2200/2400)",
          not re.search(r"enemyHP: \[1: 1500", SWIFT))

    # --- Primer nodo: nuevo / migrado / borrado (no regresión 0.7.1) ---
    for nombre, prog in (
            ("nuevo", C.GameProgress()),
            ("migrado jefe viejo", C.GameProgress(liberated={1})),
            ("migrado nodo jefe", C.GameProgress(nodes_liberated={11})),
            ("borrado total", C.GameProgress())):
        check(f"{nombre}: nodo 1 jugable y nunca cero nodos en Normal",
              prog.can_play_node(1, "normal")
              and len(prog.playable_nodes("normal")) >= 1
              and prog.can_play_node(prog.next_playable_node(), "normal"))
    check("primer nodo por tramo 1/12/23/34/45 (clamp a 0, no a 1)",
          [C.AdventureLoop.first_node(s) for s in range(5)]
          == [1, 12, 23, 34, 45]
          and "max(0, min(4, segment)) * 11 + 1" in SWIFT)

    # --- Progresión 1->55 intacta ---
    prog = C.GameProgress()
    ok = True
    for node in range(1, 56):
        ok = ok and prog.can_play_node(node, "normal")
        ok = ok and prog.next_playable_node() == node
        if node < 55:
            ok = ok and not prog.can_play_node(node + 1, "normal")
        ok = ok and prog.liberate_node(node, "normal")
    check("progresión secuencial 1->55: cada nodo abre solo el siguiente",
          ok and prog.all_nodes_liberated
          and prog.liberated == {1, 2, 3, 4, 5})
    check("Hard/Caos por nodo: Hard tras Normal, Caos tras Hard",
          all(prog.can_play_node(n, "hard") for n in range(1, 56))
          and not any(C.GameProgress().can_play_node(n, "chaos")
                      for n in range(1, 56)))

    print(f"\n{_passed} pasan, {len(_failed)} fallan")
    if _failed:
        print("FALLAN:", *_failed, sep="\n  ")
    return 1 if _failed else 0


if __name__ == "__main__":
    sys.exit(main())
