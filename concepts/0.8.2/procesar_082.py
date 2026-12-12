#!/usr/bin/env python3
"""Borikén 0.8.2 — procesa el splash sol escogido a 1170x2532.

Fuente 1152x2048 (9:16). Como splash-fondo 0.8.1: escala a ancho
1170 (1170x2080, sin deformar) y extiende arriba 190 px y abajo
262 px con espejo desenfocado oscurecido que se funde a negro en
el borde exterior (el fondo ya es casi negro: extensión invisible,
sin recortar sol ni texto). Salida: splash-sol.png + check anotado
con las cajas medidas (disco, rayos, texto).
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "splash-sol-escogido.webp")
W, H, TOP = 1170, 2532, 190

# Medido sobre la fuente (fracciones; verificado a ojo + grounding):
DISCO = (0.325, 0.330, 0.680, 0.534)   # disco + aro, sin rayos
RAYOS = (0.166, 0.238, 0.838, 0.622)   # sol completo con puntas
TEXTO = (0.096, 0.625, 0.904, 0.746)   # VANKONIG + STUDIOS + reglas


def a_final(caja, scaled_h):
    x0, y0, x1, y1 = caja
    return (x0, (TOP + scaled_h * y0) / H, x1, (TOP + scaled_h * y1) / H)


def main():
    src = Image.open(SRC).convert("RGB")
    scaled = src.resize((W, round(src.height * W / src.width)),
                        Image.LANCZOS)  # 1170x2080
    bot = H - scaled.height - TOP
    canvas = Image.new("RGB", (W, H), (0, 0, 0))

    def extension(franja, hacia_arriba):
        ext = franja.transpose(Image.FLIP_TOP_BOTTOM)
        ext = ImageEnhance.Brightness(
            ext.filter(ImageFilter.GaussianBlur(8))).enhance(0.7)
        arr = np.asarray(ext).astype(np.float32)
        n = arr.shape[0]
        # fundido a negro hacia el borde exterior
        for i in range(n):
            t = i / max(1, n - 1)          # 0 junto a la costura
            # costura: abajo en la extensión superior, arriba en la inferior
            arr[i] *= (1 - 0.85 * (1 - t)) if hacia_arriba else (1 - 0.85 * t)
        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

    canvas.paste(extension(scaled.crop((0, 0, W, TOP)), True), (0, 0))
    canvas.paste(scaled, (0, TOP))
    canvas.paste(extension(
        scaled.crop((0, scaled.height - bot, W, scaled.height)), False),
        (0, TOP + scaled.height))
    canvas.save(os.path.join(BASE, "splash-sol.png"), optimize=True)

    sh = scaled.height
    for nombre, caja in [("disco", DISCO), ("rayos", RAYOS),
                         ("texto", TEXTO)]:
        f = a_final(caja, sh)
        cx, cy = (f[0] + f[2]) / 2, (f[1] + f[3]) / 2
        rx, ry = (f[2] - f[0]) / 2, (f[3] - f[1]) / 2
        print(f"{nombre}: caja x {f[0]:.3f}-{f[2]:.3f} y {f[1]:.3f}-{f[3]:.3f}"
              f" centro ({cx:.3f},{cy:.3f}) radio ({rx:.3f}x,{ry:.3f}y)")

    chk = canvas.resize((585, 1266), Image.LANCZOS)
    d = ImageDraw.Draw(chk)
    for caja, color in [(DISCO, (0, 255, 120)), (RAYOS, (0, 200, 255)),
                        (TEXTO, (255, 80, 80))]:
        f = a_final(caja, sh)
        d.rectangle([f[0] * 585, f[1] * 1266, f[2] * 585, f[3] * 1266],
                    outline=color, width=3)
    f = a_final(DISCO, sh)
    d.ellipse([f[0] * 585, f[1] * 1266, f[2] * 585, f[3] * 1266],
              outline=(255, 255, 0), width=3)
    chk.save(os.path.join(BASE, "check-082-medidas.png"), optimize=True)
    print(f"splash-sol.png {canvas.size} top={TOP} bot={bot}")


if __name__ == "__main__":
    main()
