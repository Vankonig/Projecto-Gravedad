#!/usr/bin/env python3
"""Borikén 0.8.8 — maquetas (NO capturas).

    python3 tools/preview_088.py

Previa Sombras y previa Juey centradas, sin encabezado de tramo
ni info de velocidad; Bestiario centrado sin solapes; combate
HUD sin texto de segundos (anillo visual de ataque).
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from preview_080 import (Lienzo, asset, isla, lamina_gravedades,
                         marco, panel, S, ORO, ORO_LUZ, TINTA, ROOT)
import preview_083 as p083
import preview_087 as p087

CRISTAL = (178, 132, 255, 255)


def previa(nombre, imagen, nivel, misterio, sol=False):
    lz = Lienzo("fondo-menu-noche")
    panel(lz, 510)
    # LevelIntroLayout088: nombre 198, portrait 106, misterio
    # -16, sol -60 (nodo 1), start -128, back -190. Sin lugar,
    # sin HP/ataca cada/línea cada.
    lz.texto(nombre, 0, 198, 26, color=ORO)
    marco(lz, imagen, nivel, 0, 106, 92)
    lz.texto(misterio, 0, -16, 17, color=TINTA, serif=False,
             bold=False, wrap=248)
    if sol:
        lz.paste(asset("gema-sol"), -104, -60, 36, 36)
        lz.texto("El sol viejo de la isla limpia la oscuridad.",
                 22, -60, 13.5, color=ORO, serif=False, bold=False,
                 wrap=192)
    p087.boton087(lz, "A LIBERARLO", 0, -128, h=54, pt=20,
                  activo=True)
    p087.boton087(lz, "Atrás", 0, -190, w=150, h=48, pt=17)
    isla(lz)
    return lz.img


def bestiario():
    lz = Lienzo("fondo-menu-noche")
    panel(lz, 510)
    # BestiaryLayout088: título 196, página 170, retratos 112,
    # nombre 36, fragmento 12, dato -20, truco -62, pista -94,
    # sol -132, fragmentos -160, nav -196.
    lz.texto("BESTIARIO", 0, 196, 30, color=ORO)
    lz.texto("1 / 5", 0, 170, 15, color=TINTA, serif=False,
             bold=False)
    marco(lz, "enemy1", 1, -62, 112, 72)
    marco(lz, "juey-sano", 1, 62, 112, 72)
    lz.texto("Juey Enredado", 0, 36, 22, color=ORO)
    lz.texto("Fragmento 1 de 5", 0, 14, 15, color=ORO,
             serif=False, bold=False)
    lz.texto("Cangrejo de tierra que vive en cuevas que excava "
             "en la costa y sale de noche a comer.",
             0, -22, 14.5, color=TINTA, serif=False, bold=False,
             wrap=248)
    lz.texto("Tira rocas.", 0, -66, 14.5, color=TINTA,
             serif=False, bold=False, wrap=248)
    lz.texto("Algo se enreda entre las raíces, esperando.",
             0, -102, 13.5, color=CRISTAL, serif=False,
             bold=False, wrap=248)
    lz.paste(asset("gema-sol-grande"), -106, -138, 36, 36)
    lz.texto("El sol viejo de la isla limpia la oscuridad.",
             18, -138, 13.5, color=ORO, serif=False, bold=False,
             wrap=196)
    lz.texto("Fragmentos  1 de 5", 0, -164, 14, color=TINTA,
             serif=False, bold=False)
    p087.boton087(lz, "Atrás", 0, -198, w=128, h=50, pt=17,
                  util=72)
    isla(lz)
    return lz.img


def combate():
    img = p087.combate()
    # Tapa la fila «Ataca en 4 s · raíces» de la maqueta 085:
    # en la 0.8.8 el HUD no lleva texto de segundos; el anillo
    # alrededor del portrait es el aviso.
    from PIL import ImageDraw
    lz = Lienzo.__new__(Lienzo)
    lz.img = img.convert("RGBA")
    lz.d = ImageDraw.Draw(lz.img)
    cx, cy = lz.xy(51.5, 295)
    lz.d.rectangle([cx - 120 * S, cy - 11 * S, cx + 120 * S,
                    cy + 11 * S], fill=(24, 20, 16, 255))
    return lz.img


if __name__ == "__main__":
    pantallas = [
        ("previa-sombras",
         previa("Sombras", "sombra-spawn", 1,
                "Sombras en la oscuridad.", sol=True)),
        ("previa-juey",
         previa("Juey Enredado", "enemy1", 1,
                "Algo brilla bajo el agua.")),
        ("bestiario", bestiario()),
        ("combate", combate()),
    ]
    for nombre, img in pantallas:
        img.convert("RGB").save(ROOT / f"preview-088-{nombre}.png")
        hoja = (p083.lamina_combate(img) if nombre == "combate"
                else lamina_gravedades(img, False))
        hoja.convert("RGB").save(
            ROOT / f"preview-088-{nombre}-gravedades.png")
        print(f"preview-088-{nombre}.png + lámina (maqueta)")
