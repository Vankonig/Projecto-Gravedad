#!/usr/bin/env python3
"""Borikén 0.8.7 — maquetas (NO capturas).

    python3 tools/preview_087.py

Victoria limpia de sombra (ES) y de boss (EN): solo Completed,
check verde grande, retrato+corazón centrados, fragmento en boss
y botones; Map/Replay en piedra monumental como Next node.
Combate: pausa iluminada y centrada en su espacio HUD.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from preview_080 import (Lienzo, asset, check, font, isla,
                         lamina_gravedades, marco, panel, S, ORO,
                         ORO_LUZ, TINTA, ROOT)
import preview_085 as p085
import preview_083 as p083

VERDE = (97, 217, 92, 255)


def boton087(lz, texto, x, y, w=248, h=52, pt=18, activo=False,
             util=None):
    """Botón monumental 0.8.7: textura boton-piedra entera a
    w x h (como el centerRect de SpriteKit, que mapea fracciones:
    a 120 pt los extremos tallados quedan en ~20 pt por lado).
    Texto centrado, auto-ajustado a `util` pt útiles con suelo
    de 15 pt reales, como makeButton."""
    im = asset("boton-piedra-activo" if activo else "boton-piedra")
    lz.paste(im, x, y, w, h)
    if util is None:
        util = w - 70
    f = font(pt)
    ancho = lz.d.textlength(texto, font=f) / S
    if ancho > util:
        pt = max(15.0, pt * util / ancho)
    lz.texto(texto, x, y, pt, color=ORO_LUZ)


def victoria(idioma="es", boss=False):
    en = idioma == "en"
    lz = Lienzo("fondo-menu-noche")
    panel(lz, 510)
    # VictoryLayout087: título 192, check 128, retrato+corazón 12
    # (conjunto -116...116), fragmento -78 solo boss, primario
    # -134, pareja Mapa/Rejugar -196. Sin textos sobrantes.
    lz.texto("Completed!" if en else "¡Completado!", 0, 192, 32,
             color=VERDE)
    check(lz, "verde", 0, 128, 80)
    marco(lz, "juey-sano" if boss else "sombra-spawn", 1, -45, 12, 84)
    lz.paste(asset("heart"), 80, 12, 72, 72)
    if boss:
        lz.texto("Fragment 1 of 5" if en else "Fragmento 1 de 5",
                 0, -78, 16, color=ORO, serif=False)
    boton087(lz, ("See it in the Bestiary ›" if en
                  else "Ver en el Bestiario ›") if boss
             else ("Next node ›" if en else "Siguiente nodo ›"),
             0, -134, activo=True)
    # Pareja en piedra monumental, texto auto-ajustado a 72 útiles.
    boton087(lz, "Map" if en else "Mapa", -64, -196, w=120, pt=17,
             util=72)
    boton087(lz, "Replay" if en else "Rejugar", 64, -196, w=120,
             pt=17, util=72)
    isla(lz)
    return lz.img


def pausa087(lz, x, y):
    """Pausa 0.8.7 iluminada: tableta 52x44 piedra clara
    (96,80,58), filo de oro vivo 3,2, filo interior 0,75 y
    barras ❚❚ sólidas de oro brillante centradas (6x20)."""
    x0, y0 = lz.xy(x - 26, y + 22)
    x1, y1 = lz.xy(x + 26, y - 22)
    lz.d.rounded_rectangle([x0, y0, x1, y1], radius=8 * S,
                           fill=(96, 80, 58, 255), outline=ORO,
                           width=int(3.2 * S))
    ix0, iy0 = lz.xy(x - 22, y + 18)
    ix1, iy1 = lz.xy(x + 22, y - 18)
    lz.d.rounded_rectangle([ix0, iy0, ix1, iy1], radius=5 * S,
                           outline=(ORO[0], ORO[1], ORO[2], 191),
                           width=int(1.4 * S))
    for dx in (-9, 3):  # barras 6 de ancho, centros x=±6
        gx0, gy0 = lz.xy(x + dx, y + 10)
        gx1, gy1 = lz.xy(x + dx + 6, y - 10)
        lz.d.rounded_rectangle([gx0, gy0, gx1, gy1], radius=2 * S,
                               fill=(255, 214, 92, 255),
                               outline=(96, 72, 34, 255), width=S)


def combate():
    img = p085.combate()
    # Tapa la pausa 085/086 con la iluminada 087 en su espacio:
    # tarjeta del jugador cy=-321, alto 104; pausa centrada en la
    # mitad superior: y=-321+26=-295, x=149 (margen derecho 12).
    from PIL import Image, ImageDraw
    lz = Lienzo.__new__(Lienzo)
    lz.img = img.convert("RGBA")
    lz.d = ImageDraw.Draw(lz.img)
    cx, cy = lz.xy(149, -293)
    # Parche solo dentro de la tarjeta (borde de arriba y=-269).
    lz.d.rectangle([cx - 27 * S, cy - 24 * S, cx + 27 * S,
                    cy + 24 * S], fill=(24, 20, 16, 255))
    pausa087(lz, 149, -295)
    return lz.img


if __name__ == "__main__":
    pantallas = [("victoria", victoria("es")),
                 ("victoria-boss", victoria("en", boss=True)),
                 ("combate", combate())]
    for nombre, img in pantallas:
        img.convert("RGB").save(ROOT / f"preview-087-{nombre}.png")
        hoja = (p083.lamina_combate(img) if nombre == "combate"
                else lamina_gravedades(img, False))
        hoja.convert("RGB").save(
            ROOT / f"preview-087-{nombre}-gravedades.png")
        print(f"preview-087-{nombre}.png + lámina (maqueta)")
