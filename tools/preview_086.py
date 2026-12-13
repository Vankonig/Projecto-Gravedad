#!/usr/bin/env python3
"""Borikén 0.8.6 — maquetas (NO capturas).

    python3 tools/preview_086.py

Dificultad ES y EN: título «Sombras»/«Shadows» centrado dentro
del recuadro, Hard y Caos más oscuros SIN candado (ejemplo: nodo
sin Normal ganado). Combate: pausa tableta rectangular de piedra
sin círculo ni anillo.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from preview_080 import (Lienzo, checks3, isla, lamina_gravedades,
                         marco, panel, S, CRISTAL, ORO, ORO_LUZ, TINTA,
                         ROOT)
from preview_084 import boton084
import preview_085 as p085
import preview_083 as p083


def dificultad(idioma="es"):
    en = idioma == "en"
    lz = Lienzo("fondo-menu-noche")
    panel(lz, 500)
    marco(lz, "sombra-spawn", 1, 0, 176, 58)
    # 0.8.6: solo «Sombras»/«Shadows», centrado, 23 pt.
    lz.texto("Shadows" if en else "Sombras", 0, 116, 23, color=ORO)
    lz.texto("Node 1 · Stretch 1" if en else "Nodo 1 · Tramo 1",
             0, 90, 15.5, color=TINTA, serif=False, bold=False)
    checks3(lz, ["vacio", "vacio", "vacio"], 0, 64, lado=20, gap=8)
    # Normal accesible; Hard/Caos oscuros sin candado (alfa 0,55).
    # Filo en su color: verde / rojo / dorado con violeta dentro.
    def boton_dif(texto, y, filo, alfa=1.0, color=ORO_LUZ, violeta=False):
        from PIL import Image, ImageDraw
        capa = Image.new("RGBA", lz.img.size, (0, 0, 0, 0))
        lc = Lienzo.__new__(Lienzo); lc.img = capa
        lc.d = ImageDraw.Draw(capa)
        x0, y0 = lc.xy(-124, y + 26); x1, y1 = lc.xy(124, y - 26)
        lc.d.rounded_rectangle([x0, y0, x1, y1], radius=12 * S,
                               fill=(53, 47, 38, 250), outline=filo,
                               width=int(2.2 * S))
        if violeta:
            ix0, iy0 = lc.xy(-120, y + 22); ix1, iy1 = lc.xy(120, y - 22)
            lc.d.rounded_rectangle([ix0, iy0, ix1, iy1], radius=9 * S,
                                   outline=(168, 92, 255, 242),
                                   width=int(1.8 * S))
        lc.texto(texto, 0, y, 20, color=color)
        if alfa < 1.0:
            capa.putalpha(capa.getchannel("A").point(
                lambda a: int(a * alfa)))
        lz.img.alpha_composite(capa)
        lz.d = ImageDraw.Draw(lz.img)
    boton_dif("NORMAL", 18, (97, 217, 92, 255))
    boton_dif("HARD", -42, (235, 76, 61, 255), alfa=0.55)
    boton_dif("CHAOS" if en else "CAOS", -102, ORO, alfa=0.55,
              color=CRISTAL, violeta=True)
    lz.texto("Hard unlocks when you complete this node on Normal."
             if en else
             "Hard se desbloquea al completar este nodo en Normal.",
             0, -148, 14.5, color=TINTA, serif=False, bold=False,
             wrap=248)
    boton084(lz, "Back" if en else "Atrás", 0, -198, w=160, h=48,
             pt=17)
    isla(lz)
    return lz.img


def pausa_tableta(lz, x, y):
    """Pausa 0.8.6: tableta 52x44, esquinas radio 8, filo oro."""
    x0, y0 = lz.xy(x - 26, y + 22)
    x1, y1 = lz.xy(x + 26, y - 22)
    lz.d.rounded_rectangle([x0, y0, x1, y1], radius=8 * S,
                           fill=(53, 47, 38, 250), outline=ORO,
                           width=int(2.6 * S))
    ix0, iy0 = lz.xy(x - 22, y + 18)
    ix1, iy1 = lz.xy(x + 22, y - 18)
    lz.d.rounded_rectangle([ix0, iy0, ix1, iy1], radius=5 * S,
                           outline=(ORO[0], ORO[1], ORO[2], 97),
                           width=S)
    for dx in (-8, 3):  # glifo ❚❚ como dos barras doradas
        gx0, gy0 = lz.xy(x + dx, y + 9)
        gx1, gy1 = lz.xy(x + dx + 5, y - 9)
        lz.d.rounded_rectangle([gx0, gy0, gx1, gy1], radius=2 * S,
                               outline=ORO_LUZ, width=int(1.8 * S))


def combate():
    img = p085.combate()
    # Tapa el medallón circular 085 con la tableta 086 en su sitio
    # (149,-293): primero un parche del fondo de la tarjeta.
    from PIL import Image, ImageDraw
    lz = Lienzo.__new__(Lienzo)
    lz.img = img.convert("RGBA")
    lz.d = ImageDraw.Draw(lz.img)
    cx, cy = lz.xy(149, -293)
    lz.d.rectangle([cx - 27 * S, cy - 27 * S, cx + 27 * S,
                    cy + 27 * S], fill=(24, 20, 16, 255))
    pausa_tableta(lz, 149, -293)
    return lz.img


if __name__ == "__main__":
    pantallas = [("dificultad", dificultad("es")),
                 ("dificultad-en", dificultad("en")),
                 ("combate", combate())]
    for nombre, img in pantallas:
        img.convert("RGB").save(ROOT / f"preview-086-{nombre}.png")
        hoja = (p083.lamina_combate(img) if nombre == "combate"
                else lamina_gravedades(img, False))
        hoja.convert("RGB").save(
            ROOT / f"preview-086-{nombre}-gravedades.png")
        print(f"preview-086-{nombre}.png + lámina (maqueta)")
