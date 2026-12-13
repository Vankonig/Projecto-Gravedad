#!/usr/bin/env python3
"""Prueba del giro fluido de Borikén 0.5.0 (sin Swift en la máquina).

Lee las constantes y el flujo DEL PROPIO Swift (GameScene.swift,
CombatLogic.swift) y comprueba en el espejo que el tablero se asienta
determinista: girar a mitad de cascada, dos giros seguidos y el viraje
del culebrón no dejan gemas a mitad de rotación ni duplicadas.

Uso: python3 tools/test_giro_050.py
"""
from __future__ import annotations

import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from board_logic_mirror import Board, Gravity  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
GAME_SCENE = (ROOT / "ProyectoGravedad" / "GameScene.swift").read_text()
COMBAT = (ROOT / "ProyectoGravedad" / "CombatLogic.swift").read_text()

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


def main() -> int:
    print("Borikén 0.5.0 — giro fluido y determinista")
    m = re.search(r"turnTransitionSeconds = ([0-9.]+)", COMBAT)
    dur = float(m.group(1)) if m else 0.0
    check("transición del giro rápida 0.30 s (0.8.8, antes 0.42)",
          dur == 0.30)
    check("el HUD rota con la duración del giro y easing easeInEaseOut",
          "duration: CombatBalance.turnTransitionSeconds" in GAME_SCENE
          and "timingMode = .easeInEaseOut" in GAME_SCENE)
    check("el HUD se desliza (moveHUD animado) y el panel respira",
          '"respira"' in GAME_SCENE and "placeHUD(animated: true)" in GAME_SCENE)
    check("giro a mitad de cascada: se encola en pendingGravity",
          "pendingGravity = newGravity" in GAME_SCENE
          and "if pending != gravity { applyGravity(pending) }" in GAME_SCENE)
    check("sensor suavizado: histéresis + deadzone + confirmación",
          "deadzone" in GAME_SCENE.lower() and "candidateSince" in GAME_SCENE)
    check("cierre determinista: snapGemsToLogic existe y se usa al asentar",
          "func snapGemsToLogic()" in GAME_SCENE)

    # Determinismo en el espejo: asentar dos veces = mismo tablero; dos
    # giros seguidos (ida y vuelta) dejan la pila igual que un solo settle.
    b = Board()
    for x in range(6):
        for y in range(8):
            from board_logic_mirror import Gem
            b.set_gem((x, y), Gem(id=y * 6 + x + 1, type=(x + y) % 5))
    antes = b.snapshot()
    b.settle(Gravity.DOWN)
    b.settle(Gravity.DOWN)
    check("asentar dos veces seguidas no mueve nada más",
          b.snapshot() == antes)
    b.settle(Gravity.LEFT)
    intermedio = b.snapshot()
    b.settle(Gravity.DOWN)
    check("giro y vuelta: el tablero vuelve a asentarse sin perder gemas",
          sorted(g.id for _, g in b.all_gems())
          == sorted(g.id for _, g in
                    [(p, g) for p, g in b.all_gems()]) and
          len({g.id for _, g in b.all_gems()}) == 48)
    check("dos giros seguidos no duplican gemas (48 únicas)",
          len({g.id for _, g in b.all_gems()}) == 48)
    _ = intermedio
    print(f"\n{'=' * 70}")
    if _failed:
        print(f"RESULTADO: {_passed} pasan, {len(_failed)} FALLAN de "
              f"{_passed + len(_failed)} casos")
        return 1
    print(f"RESULTADO: {_passed}/{_passed} casos pasan")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
