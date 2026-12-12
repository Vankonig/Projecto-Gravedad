#!/usr/bin/env python3
"""Borikén 0.8.1 (build 13) — maquetas (NO capturas) del feedback.

    python3 tools/preview_081.py

Genera preview-081-{menu,bestiario,pausa,splash}.png + lámina de
4 gravedades de cada una. Espeja las coordenadas del Swift
(MainMenuLayout081 / PauseLayout081 / BestiaryArrowStyle /
SplashKuku): menú principal limpio (5 botones normales, Desafío
Diario sin descripción, sin fragmentos ni pista de gravedad),
Bestiario con medallones flecha-piedra-*, pausa legible a fila
completa en English (los textos que William vio ilegibles:
Turn/Sound/Vibration/Sensor) y splash de Kukú aterrizado en la
piedra mirando a la cámara (sin corazón, sin texto «co-quí»).
La fuente monumental se aproxima con DejaVu Serif Bold (en el
iPhone es Georgia-Bold).
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from preview_080 import (Lienzo, asset, font, isla, lamina_gravedades,
                         marco, nueve, panel, PW, PH, S, ORO, ORO_LUZ,
                         TINTA, ROOT)


def boton(lz, texto, x, y, w=248, h=52, pt=19, activo=False):
    """Botón 0.8.1: textura solo desde 150 pt; auto-ajuste con
    suelo de 15 pt efectivos (MenuStyle.buttonFontMin)."""
    if w >= 150:
        from PIL import Image
        im = asset("boton-piedra-activo" if activo else "boton-piedra")
        im = im.resize((260 * S, 52 * S), Image.LANCZOS)
        lz.paste(nueve(im, w, h, 44, 12.5), x, y, w, h)
        disp = (w - 70) * S
    else:
        x0, y0 = lz.xy(x - w / 2, y + h / 2)
        x1, y1 = lz.xy(x + w / 2, y - h / 2)
        lz.d.rounded_rectangle([x0, y0, x1, y1], radius=12 * S,
                               fill=(26, 23, 41, 245),
                               outline=ORO, width=2 * S)
        disp = (w - 30) * S
    f = font(pt)
    ancho = lz.d.textlength(texto, font=f)
    if ancho > disp:
        pt = max(pt * disp / ancho, 15)
    lz.texto(texto, x, y, pt, color=ORO_LUZ)


def candado(lz, x, y, lado=20):
    """Candado piedra+oro dibujado, como makeLockIcon."""
    cx, cy = lz.xy(x, y)
    r = lado * 0.30 * S
    lz.d.ellipse([cx - r, cy - lado * 0.52 * S, cx + r,
                  cy + lado * 0.08 * S], outline=ORO, width=int(2.2 * S))
    w, h = lado * 0.78 * S, lado * 0.62 * S
    top = cy - lado * 0.17 * S
    lz.d.rounded_rectangle([cx - w / 2, top, cx + w / 2, top + h],
                           radius=int(lado * 0.12 * S),
                           fill=(26, 23, 41, 255), outline=ORO,
                           width=int(1.8 * S))
    lz.d.ellipse([cx - 2 * S, cy + lado * 0.06 * S, cx + 2 * S,
                  cy + lado * 0.22 * S], fill=ORO)


def menu():
    lz = Lienzo("fondo-menu-noche")
    panel(lz, 460)
    lz.texto("BORIKÉN", 0, 196, 34, color=ORO)
    items = [("AVENTURA", True), ("MODO LIBRE", False),
             ("BESTIARIO", False), ("DESAFÍO DIARIO", False),
             ("AJUSTES", False)]
    for i, (t, act) in enumerate(items):
        y = 132 - i * 62
        boton(lz, t, 0, y, h=54, pt=21, activo=act)
        if t == "DESAFÍO DIARIO":
            candado(lz, 98, y, 20)  # reto bloqueado, sin descripción
    isla(lz)
    return lz.img


def bestiario():
    lz = Lienzo("fondo-menu-noche", dim=0.35)
    panel(lz, 510)
    lz.texto("BESTIARIO", 0, 216, 32, color=ORO)
    lz.texto("1 / 5", 0, 186, 15, color=TINTA, serif=False, bold=False)
    marco(lz, "bestiario-juey", 1, -63, 114, 80)
    marco(lz, "juey-sano", 1, 63, 114, 80, alpha=0.25)
    candado(lz, 63, 114, 34)
    lz.texto("???", 0, 38, 22, color=ORO)
    lz.texto("Libera al animal para verlo.", 0, -18, 14.5, color=TINTA,
             serif=False, bold=False, wrap=248)
    lz.paste(asset("gema-sol-grande"), -106, -120, 36, 36)
    lz.texto("El sol viejo de la isla limpia la oscuridad.", 16, -120,
             13.5, color=ORO, serif=False, bold=False, wrap=196)
    lz.texto("Fragmentos  0 de 5", 0, -158, 14, color=TINTA,
             serif=False, bold=False)
    lz.paste(asset("flecha-piedra-izquierda"), -94, -196, 56, 56)
    boton(lz, "‹ Menú", 0, -196, w=128, h=50, pt=17)
    lz.paste(asset("flecha-piedra-derecha"), 94, -196, 56, 56)
    isla(lz)
    return lz.img


def pausa():
    # Fondo de combate ilustrativo tras el panel contenido.
    lz = Lienzo("bg_n1", dim=0.45)
    panel(lz, 480)
    lz.texto("PAUSED", 0, 222, 34, color=ORO)
    primarios = ["Keep playing", "Restart the level", "Exit to the map"]
    for i, t in enumerate(primarios):
        boton(lz, t, 0, 160 - i * 58, h=52, pt=19, activo=i == 0)
    secundarios = ["Turn: Normal", "Sound: Yes", "Vibration: Yes",
                   "Sensor centered"]
    for i, t in enumerate(secundarios):
        boton(lz, t, 0, -18 - i * 48, h=44, pt=17)
    isla(lz)
    return lz.img


def splash():
    lz = Lienzo("splash-fondo")
    # SplashKuku: pies en el ancla (0,500 / 0,639 desde arriba),
    # aterriza a 0,48 del ancho mirando a la cámara.
    pies_y = (0.5 - 0.639) * PH
    ancho = 0.48 * PW
    alto = ancho * 717 / 880
    from PIL import Image, ImageDraw, ImageFilter
    sombra = Image.new("RGBA", (int(ancho * 0.82 * S), 26 * S),
                       (0, 0, 0, 0))
    ImageDraw.Draw(sombra).ellipse(
        [0, 0, sombra.width, sombra.height], fill=(0, 0, 0, 107))
    sombra = sombra.filter(ImageFilter.GaussianBlur(8 * S))
    lz.paste(sombra, 0, pies_y - 4, ancho * 0.82, 26)
    lz.paste(asset("kuku-splash-aterriza"), 0,
             pies_y + alto / 2 - alto * 38 / 717, ancho, alto)
    isla(lz)
    return lz.img


if __name__ == "__main__":
    # Menú/bestiario/splash van derechos del aparato. La pausa gira
    # con el jugador solo en gravedad hacia arriba; de lado el panel
    # va derecho del aparato (makeContainedMenu), así que su lámina
    # es [0, 180, 0, 0], no la rotación entera de preview_080.
    pantallas = [("menu", menu()), ("bestiario", bestiario()),
                 ("pausa", pausa()), ("splash", splash())]
    for nombre, img in pantallas:
        img.convert("RGB").save(ROOT / f"preview-081-{nombre}.png")
        if nombre == "pausa":
            from PIL import Image, ImageDraw, ImageFont
            from preview_080 import SANS, TINTA
            mini = img.resize((PW, PH), Image.LANCZOS)
            hoja = Image.new("RGBA", (PW * 4 + 30, PH + 40),
                             (16, 14, 26, 255))
            d = ImageDraw.Draw(hoja)
            f = ImageFont.truetype(SANS, 22)
            for i, (ang, et) in enumerate(zip(
                    [0, 180, 0, 0],
                    ["abajo", "arriba", "izquierda", "derecha"])):
                pieza = (mini.rotate(ang, resample=Image.BICUBIC)
                         if ang else mini)
                x = 6 + i * (PW + 6)
                hoja.alpha_composite(pieza.convert("RGBA"), (x, 34))
                d.text((x + PW / 2, 16), f"gravedad {et}", font=f,
                       anchor="mm", fill=TINTA)
            hoja.convert("RGB").save(
                ROOT / "preview-081-pausa-gravedades.png")
        else:
            lamina_gravedades(img, False).convert("RGB").save(
                ROOT / f"preview-081-{nombre}-gravedades.png")
        print(f"preview-081-{nombre}.png + lámina de 4 gravedades "
              f"(maqueta, no captura)")
