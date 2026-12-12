#!/usr/bin/env python3
"""Borikén 0.7.2 — maquetas (NO capturas): intro nueva y barra por cuartos.

    python3 tools/preview_072.py

Espeja el Swift de esta versión:
  intro:   intro-0.7.2.png a pantalla completa (título ya pintado en
           el arte), sin panel, sin título en fuente, sin fragmentos;
           PRESS START discreto en el tercio inferior (y=-0.345*844,
           sobre las escaleras, sin tapar la amatista ni el título) y
           "0.7.2" en una esquinita abajo a la derecha. Tocar en
           cualquier parte lleva al menú (eso no se ve en la maqueta).
  combate: tarjeta del enemigo con la barra de vida con marcas en
           75/50/25% (blancas las que faltan por cruzar, oro tenue la
           ya cruzada) y el cristal agrietado en su etapa (cracks2,
           PARTIDO); debajo, los 4 cuartos de la barra con su etapa
           de grieta, para ver el sistema entero de un vistazo. Los
           números de HP de la maqueta son ilustrativos.
"""

import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import preview_040
from preview_040 import Lienzo, ORO, ORO_LUZ, TINTA, CRISTAL, ROJO, S
from layout_040 import layout, enemy_vertical_inside

ROOT = Path(__file__).parent.parent
PW, PH = 390, 844


def marcas_cuartos(lz, cx, cy, w, h, fraccion):
    """Las 3 rayitas de HUDPill.setQuarterMarks: 25/50/75% del
    interior (w-4), 2 pt de ancho, alto interior (h-4)."""
    iw, ih = w - 4, h - 4
    for i in (1, 2, 3):
        umbral = i / 4
        color = (206, 164, 92, 140) if fraccion <= umbral else (255, 255, 255, 230)
        x = cx - iw / 2 + iw * umbral
        lz.d.rectangle(lz.rect(x, cy, 2, ih), fill=color)


def barra_enemigo(lz, cx, cy, w, h, fraccion, texto, pt=13):
    lz.pildora(cx, cy, w, h, fraccion, ROJO, texto, pt=pt)
    marcas_cuartos(lz, cx, cy, w, h, fraccion)
    # El número va encima de las marcas en el juego (z 4 > 3.5).
    if texto:
        lz.texto(texto, cx, cy, pt, color=(255, 255, 255, 255))


def intro():
    lz = Lienzo(PW, PH, "intro-0.7.2")
    # makeButton: pildora de piedra, radio = alto/2, filo de oro.
    by = -PH * 0.345
    lz.d.rounded_rectangle(lz.rect(0, by - 3, 232, 52), radius=26 * S,
                           fill=(0, 0, 0, 140))
    lz.d.rounded_rectangle(lz.rect(0, by, 232, 52), radius=26 * S,
                           fill=(26, 23, 41, 245),
                           outline=(255, 209, 89, 217), width=int(1.8 * S))
    lz.d.rounded_rectangle(lz.rect(0, by, 225, 45), radius=22 * S,
                           outline=(255, 255, 255, 33), width=S)
    lz.texto("PRESS START", 0, by, 23, color=ORO_LUZ)
    lz.texto("0.7.2", PW / 2 - 32, -PH / 2 + 24, 11,
             color=ORO_LUZ[:3] + (204,), bold=False)
    # Isla dinámica e indicador, donde van de verdad.
    lz.d.rounded_rectangle(lz.rect(0, PH / 2 - 29.5, 126, 37),
                           radius=18 * S, fill=(0, 0, 0, 255))
    lz.d.rounded_rectangle(lz.rect(0, -PH / 2 + 8, 139, 5),
                           radius=2 * S, fill=(255, 255, 255, 200))
    return lz.img


def combate():
    L = layout(PW, PH, 59, 34, "down")
    lz = Lienzo(PW, PH, "bg_n2")
    preview_040.tablero(lz, L, [6, 5, 7, 5, 6, 4], raices={(1, 3), (4, 2)})

    # Tarjeta del enemigo, como en el juego (layout_040): guabá al
    # 45% — cruzó el 75 y el 50, le queda el 25 —, cristal PARTIDO.
    _, cy, cw, ch = L["enemy"]
    lz.tarjeta(0, cy, cw, ch)
    e = enemy_vertical_inside(cw, ch)
    lz.medallon(e["portrait_x"], cy, e["portrait"])
    lz.texto("Guabá de las Raíces", e["col_x"], cy + e["name_y"], 18,
             color=ORO_LUZ)
    barra_enemigo(lz, e["col_x"], cy + e["hp_y"], e["col_w"], 24,
                  0.45, "450 / 1000")
    lz.texto("PARTIDO · ataca en 4 s", e["col_x"], cy + e["status_y"], 13,
             color=CRISTAL, bold=False)

    # Los 4 cuartos en el hueco de la tarjeta del jugador (2x2), sin
    # tapar el tablero: cada barra con sus marcas y su etapa.
    _, py, pw2, ph2 = L["player_card"]
    lz.tarjeta(0, py, pw2, ph2)
    lz.texto("EL CRISTAL, POR CUARTOS", 0, py + ph2 / 2 - 15, 13,
             color=ORO_LUZ)
    etapas = [
        (1.00, "100% · FRAGMENTO"),
        (0.74, "74% · RAJADO"),
        (0.49, "49% · PARTIDO"),
        (0.24, "24% · \u00a1SE SUELTA!"),
    ]
    for i, (fraccion, etiqueta) in enumerate(etapas):
        cx = -pw2 / 4 if i % 2 == 0 else pw2 / 4
        cy = py + 4 if i < 2 else py - 38
        lz.texto(etiqueta, cx, cy + 15, 11.5, color=TINTA, bold=False)
        barra_enemigo(lz, cx, cy - 4, 164, 18, fraccion,
                      f"{int(fraccion * 1000)} / 1000", pt=10.5)

    lz.d.rounded_rectangle(lz.rect(0, PH / 2 - 29.5, 126, 37),
                           radius=18 * S, fill=(0, 0, 0, 255))
    lz.d.rounded_rectangle(lz.rect(0, -PH / 2 + 8, 139, 5),
                           radius=2 * S, fill=(255, 255, 255, 200))
    return lz.img


if __name__ == "__main__":
    for nombre, hacer in (("preview-072-intro.png", intro),
                          ("preview-072-combate.png", combate)):
        img = hacer()
        img.convert("RGB").save(ROOT / nombre)
        print(f"{nombre}: {img.width}x{img.height} px (maqueta, {S}x)")
