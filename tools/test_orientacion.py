#!/usr/bin/env python3
"""Prueba de orientación de gemas (Borikén 0.3.0, el arreglo estrella).

Uso:  python3 tools/test_orientacion.py

William: «si caen pero no cambian de dirección en base a la dirección del
celular». La caída ya era correcta; el sprite miraba siempre para el mismo
lado del aparato. Esto verifica la tabla de orientación SIN copiar los
ángulos a mano: los lee de `hudAngle` en GameScene.swift y los vectores de
gravedad de `Gravity.dx/dy` en BoardLogic.swift, así que si alguien toca
el Swift y rompe el signo, esta prueba lo caza.

Convenciones (las del código real, no de memoria):
  · SpriteKit es y-up; `zRotation` positivo gira ANTIHORARIO en pantalla.
  · El tablero vive en coordenadas del aparato: x a la derecha, y arriba
    (cellCenter: y mayor = más arriba). No hay eje invertido escondido.
  · El arte nace derecho con gravedad hacia abajo: la punta de la gota de
    crisocola y el vértice del triángulo de guanín apuntan a +y local; la
    base del triángulo mira a -y local.
  · Un vector local (x, y) rotado θ queda en (x·cosθ - y·sinθ, x·sinθ + y·cosθ).

Lo que se comprueba:
  1. `uprightAngle` ES `hudAngle` (un solo sistema de ángulos).
  2. En las 4 gravedades, el arriba local == -gravedad (punta contra la
     caída) y la base == +gravedad (base hacia el suelo).
  3. El eje local Y (el del squash & stretch) es paralelo a la gravedad y
     el X perpendicular: el aplastado va a lo largo de la caída siempre.
  4. Las 16 transiciones ruedan por el camino corto (|Δ| <= 180°, el 180
     exacto siempre +180) y aterrizan en el ángulo exacto.
  5. El ease-out con overshoot vale 0 en t=0, 1 exacto en t=1 y se pasa
     solo un pelo (nada de gemas dando la vuelta).
  6. Los tiempos de caída: aceleración real (t²), duración según la raíz
     de la distancia, y una cascada típica NO más lenta que en la 0.2.0.
"""

import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCENE = (ROOT / "ProyectoGravedad" / "GameScene.swift").read_text()
BOARD = (ROOT / "ProyectoGravedad" / "BoardLogic.swift").read_text()

_passed = 0
_failed = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global _passed, _failed
    if cond:
        _passed += 1
        print(f"  PASA  {name}")
    else:
        _failed += 1
        print(f"  FALLA {name}" + (f"\n          {detail}" if detail else ""))


def leer_angulos_del_swift() -> dict[str, float]:
    """hudAngle: case .down: return 0 / .right: .pi/2 / .up: .pi / .left: -.pi/2"""
    cuerpo = SCENE[SCENE.index("func hudAngle"):]
    cuerpo = cuerpo[: cuerpo.index("\n    }")]
    valores = {"0": 0.0, ".pi / 2": math.pi / 2, ".pi": math.pi,
               "-.pi / 2": -math.pi / 2, "-.pi": -math.pi}
    out = {}
    for caso, expr in re.findall(r"case \.(\w+): return ([^\n]+)", cuerpo):
        expr = expr.strip()
        assert expr in valores, f"expresión de ángulo no reconocida: {expr!r}"
        out[caso] = valores[expr]
    assert set(out) == {"down", "right", "up", "left"}, out
    return out


def leer_gravedad_del_swift() -> dict[str, tuple[int, int]]:
    """Gravity.dx / .dy de BoardLogic.swift, caso por caso."""
    def eje(nombre: str) -> dict[str, int]:
        cuerpo = BOARD[BOARD.index(f"var {nombre}: Int"):]
        cuerpo = cuerpo[: cuerpo.index("\n    }")]
        out = {}
        for casos, valor in re.findall(r"case ([^:]+): return (-?\d+)", cuerpo):
            for c in re.findall(r"\.(\w+)", casos):
                out[c] = int(valor)
        return out
    dx, dy = eje("dx"), eje("dy")
    return {g: (dx[g], dy[g]) for g in ("down", "right", "up", "left")}


def rotar(v: tuple[float, float], t: float) -> tuple[float, float]:
    return (v[0] * math.cos(t) - v[1] * math.sin(t),
            v[0] * math.sin(t) + v[1] * math.cos(t))


def cerca(a, b, eps=1e-9) -> bool:
    return abs(a[0] - b[0]) < eps and abs(a[1] - b[1]) < eps


def delta_corto(desde: float, hasta: float) -> float:
    """Espejo exacto de shortestAngleDelta en GameScene.swift."""
    d = hasta - desde
    while d > math.pi:
        d -= 2 * math.pi
    while d <= -math.pi:
        d += 2 * math.pi
    return d


NOMBRE = {"down": "abajo", "right": "derecha", "up": "arriba", "left": "izquierda"}


def main() -> int:
    angulos = leer_angulos_del_swift()
    gravedad = leer_gravedad_del_swift()
    print("Borikén 0.3.0 — orientación de gemas (ángulos leídos del Swift)\n")
    print("  gravedad (aparato)   zRotation    arriba local ->   base ->")
    for g in ("down", "right", "up", "left"):
        t = angulos[g]
        arriba = tuple(round(v) for v in rotar((0, 1), t))
        base = tuple(round(v) for v in rotar((0, -1), t))
        grados = f"{math.degrees(t):+.0f}°".replace("+0°", "  0°")
        print(f"  {NOMBRE[g]:<10} {str(gravedad[g]):<8} {grados:>6}      "
              f"{str(arriba):<16} {base}")
    print()

    check("uprightAngle ES hudAngle (un solo sistema de ángulos)",
          "func uprightAngle(_ g: Gravity) -> CGFloat { hudAngle(g) }" in SCENE)
    check("las gemas nacen derechas (ensureNode)",
          "node.zRotation = uprightAngle(gravity)   // nace derecha" in SCENE)
    check("cierre determinista presente (snapGemsToLogic tras cada sync)",
          SCENE.count("snapGemsToLogic()") >= 2)
    check("splash ACTIVO en la 0.5.0 (William lo pidió de vuelta), con su función entera",
          "static let splashVankonigActivo = true" in
          (ROOT / "ProyectoGravedad" / "GameSceneMenus.swift").read_text()
          and "func showSplash()" in
          (ROOT / "ProyectoGravedad" / "GameSceneMenus.swift").read_text())

    for g in ("down", "right", "up", "left"):
        t, gv = angulos[g], gravedad[g]
        contra = (-gv[0], -gv[1])
        check(f"gravedad {NOMBRE[g]}: punta de la gota contra la caída",
              cerca(rotar((0, 1), t), contra), f"θ={t}, arriba={rotar((0,1),t)}")
        check(f"gravedad {NOMBRE[g]}: base del triángulo hacia el suelo",
              cerca(rotar((0, -1), t), gv))
        # Squash: Y local paralelo a la gravedad, X perpendicular.
        y_local, x_local = rotar((0, 1), t), rotar((1, 0), t)
        check(f"gravedad {NOMBRE[g]}: squash a lo largo de la gravedad",
              abs(y_local[0] * gv[1] - y_local[1] * gv[0]) < 1e-9
              and abs(x_local[0] * gv[0] + x_local[1] * gv[1]) < 1e-9)
        check(f"gravedad {NOMBRE[g]}: el HUD se lee derecho con el MISMO θ",
              cerca(rotar((0, 1), t), contra))

    ok = True
    detalle = ""
    for a in angulos:
        for b in angulos:
            d = delta_corto(angulos[a], angulos[b])
            if abs(d) > math.pi + 1e-9:
                ok, detalle = False, f"{a}->{b}: {math.degrees(d)}° no es el camino corto"
            if abs(abs(d) - math.pi) < 1e-9 and d < 0:
                ok, detalle = False, f"{a}->{b}: el 180 exacto salió negativo"
            final = rotar((0, 1), angulos[a] + d)
            if not cerca(final, (-gravedad[b][0], -gravedad[b][1]), 1e-9):
                ok, detalle = False, f"{a}->{b}: aterriza torcida {final}"
            if a == b and d != 0:
                ok, detalle = False, f"{a}->{b}: rueda sin que nadie vire"
    check("16 transiciones: camino corto, 180 consistente, aterrizaje exacto", ok, detalle)

    # Giros seguidos en el mismo sentido no acumulan vueltas: el ángulo
    # guardado siempre es el de la tabla (snap), así que Δ nunca crece.
    t = angulos["down"]
    for g in ["right", "up", "left", "down"] * 6:
        d = delta_corto(t, angulos[g])
        assert abs(d) <= math.pi / 2 + 1e-9
        t = angulos[g]
    check("24 cuartos de vuelta seguidos: nunca acumula rotación", True)

    def ease_out_back(x: float, s: float = 1.15) -> float:
        u = x - 1
        return 1 + (s + 1) * u ** 3 + s * u ** 2
    pico = max(ease_out_back(i / 1000) for i in range(1001))
    check("overshoot sutil: 0 en 0, 1 exacto en 1, pico < 1.06",
          abs(ease_out_back(0)) < 1e-12 and ease_out_back(1) == 1.0 and 1.0 < pico < 1.06,
          f"pico={pico:.4f}")

    # Tiempos: espejo de la fórmula de syncGemNodes contra la de la 0.2.0.
    def viaje_030(celdas: float, duracion: float) -> float:
        base = (0.085 + 0.10 * math.sqrt(max(0.25, celdas))) * (duracion / 0.22)
        return min(0.52, max(0.13, base))

    def total_030(celdas, duracion, stagger=0.055):
        return stagger + viaje_030(celdas, duracion) + 0.165

    def total_020(celdas, duracion, stagger=0.11):
        return stagger + duracion + celdas * 0.045 + 0.16

    for celdas, dur, que in [(1, 0.20, "cascada 1 celda"), (3, 0.20, "cascada 3"),
                             (6, 0.30, "giro 6 celdas"), (1, 0.24, "línea"),
                             (2, 0.18, "caída tras swap")]:
        a, b = total_030(celdas, dur), total_020(celdas, dur)
        check(f"{que}: 0.3.0 {a:.2f} s <= 0.2.0 {b:.2f} s (peor stagger en ambas)",
              a <= b + 1e-9)
    check("caída con aceleración: el doble de distancia NO es el doble de tiempo",
          viaje_030(4, 0.20) < 1.6 * viaje_030(1, 0.20))
    check("tope de viaje: nada pasa de 0.52 s ni la entrada del tablero",
          viaje_030(12, 0.42) == 0.52)

    print(f"\n{'=' * 70}")
    if _failed:
        print(f"RESULTADO: {_passed} pasan, {_failed} FALLAN")
        return 1
    print(f"RESULTADO: {_passed}/{_passed} casos pasan")
    return 0


if __name__ == "__main__":
    sys.exit(main())
