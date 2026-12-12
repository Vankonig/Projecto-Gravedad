#!/usr/bin/env python3
"""Borikén 0.8.2 (build 14) — maquetas (NO capturas) del feedback.

    python3 tools/preview_082.py

Genera preview-082-{menu,ajustes,ajustes-armado,bestiario,splash}.png
+ lámina de 4 gravedades de cada una. Espeja las coordenadas del
Swift (layouts 082 de MenuLogic / SplashSol): menú principal SIN
título (5 botones centrados 124/62/0/-62/-124, récord ilustrativo
en su hueco y=-178), Ajustes en English como la foto de William
(título SETTINGS dentro del marco y=173, 6 botones, UN solo
borrado «Delete everything», sin nota inferior; la lámina -armado
enseña la confirmación corta «Sure? Tap again» a 16 pt dentro del
botón), Bestiario (título dentro y=192, retratos D=72, fila nav
y=-190 con Menú 128x50 en textura boton-piedra como los demás) y
splash del sol dorado con el brillo a mitad de pasada (banda
inclinada -18°, alfa pico 0.55, recortada al disco y al nombre).
La fuente monumental se aproxima con DejaVu Serif Bold (en el
iPhone es Georgia-Bold).
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from preview_080 import (Lienzo, asset, font, isla, lamina_gravedades,
                         marco, nueve, panel, PW, PH, S, ORO, ORO_LUZ,
                         TINTA, ROOT)

# Piedra marrón monumental de la losa dibujada 0.8.2: centro de la
# textura boton-piedra medido en el asset (53,47,38), rombo hondo.
LOSA = (53, 47, 38, 250)
ROMBO = (20, 17, 15, 255)


def boton(lz, texto, x, y, w=248, h=52, pt=19, activo=False,
          fuerza_losa=False):
    """Botón 0.8.2: textura desde 150 pt, y también en estrechos
    desde 110 si el texto medido cabe en ancho-70 (Menú 128); si no,
    losa dibujada marrón monumental con filo y rombos de oro."""
    f = font(pt)
    ancho = lz.d.textlength(texto, font=f) / S
    usa_textura = (not fuerza_losa
                   and (w >= 150 or (w >= 110 and ancho <= w - 70)))
    if usa_textura:
        from PIL import Image
        im = asset("boton-piedra-activo" if activo else "boton-piedra")
        im = im.resize((260 * S, 52 * S), Image.LANCZOS)
        lz.paste(nueve(im, w, h, 44, 12.5), x, y, w, h)
        disp = (w - 70) * S
    else:
        x0, y0 = lz.xy(x - w / 2, y + h / 2)
        x1, y1 = lz.xy(x + w / 2, y - h / 2)
        lz.d.rounded_rectangle([x0 + 0, y0 + 3 * S, x1, y1 + 3 * S],
                               radius=12 * S, fill=(0, 0, 0, 140))
        lz.d.rounded_rectangle([x0, y0, x1, y1], radius=12 * S,
                               fill=LOSA, outline=ORO, width=2 * S)
        ix0, iy0 = lz.xy(x - (w - 8) / 2, y + (h - 8) / 2)
        ix1, iy1 = lz.xy(x + (w - 8) / 2, y - (h - 8) / 2)
        lz.d.rounded_rectangle([ix0, iy0, ix1, iy1], radius=9 * S,
                               outline=(ORO[0], ORO[1], ORO[2], 97),
                               width=S)
        if w >= 70:
            for lado in (-1, 1):
                cx, cy = lz.xy(x + lado * (w / 2 - 13), y)
                r = 5 * S
                lz.d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r),
                              (cx - r, cy)], fill=ROMBO, outline=ORO)
        disp = (w - 30) * S
    if ancho * S > disp:
        pt = max(pt * disp / (ancho * S), 15)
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
                           fill=LOSA, outline=ORO, width=int(1.8 * S))
    lz.d.ellipse([cx - 2 * S, cy + lado * 0.06 * S, cx + 2 * S,
                  cy + lado * 0.22 * S], fill=ORO)


def menu():
    # MainMenuLayout082: sin título, 5 botones 248x54 a 21 pt en
    # 124/62/0/-62/-124; récord ilustrativo en y=-178 sin moverlos.
    lz = Lienzo("fondo-menu-noche")
    panel(lz, 460)
    items = [("AVENTURA", True), ("MODO LIBRE", False),
             ("BESTIARIO", False), ("DESAFÍO DIARIO", False),
             ("AJUSTES", False)]
    for i, (t, act) in enumerate(items):
        y = 124 - i * 62
        boton(lz, t, 0, y, h=54, pt=21, activo=act)
        if t == "DESAFÍO DIARIO":
            candado(lz, 98, y, 20)  # reto bloqueado, sin descripción
    lz.texto("Récord de la Mina: 12.340 pts", 0, -178, 14.5,
             color=TINTA, serif=False, bold=False, wrap=248)
    isla(lz)
    return lz.img


def ajustes(armado=False):
    # SettingsLayout082 en English (la foto de William): título
    # dentro y=173, 6 botones 248x48 paso 56 desde 112, un solo
    # borrado y nada abajo. Armado: confirmación corta a 16 pt.
    lz = Lienzo("fondo-menu-noche", dim=0.35)
    panel(lz, 510)
    lz.texto("SETTINGS", 0, 173, 32, color=ORO)
    items = [("Sound: Yes", 17), ("Vibration: Yes", 17),
             ("Sensitivity: Normal", 17), ("Language: English", 17),
             (("Sure? Tap again", 16) if armado
              else ("Delete everything", 17)),
             ("Menu", 17)]
    for i, (t, pt) in enumerate(items):
        boton(lz, t, 0, 112 - i * 56, h=48, pt=pt)
    isla(lz)
    return lz.img


def bestiario():
    # BestiaryLayout082: título y=192 dentro del marco, página 164,
    # retratos D=72 en x=±62 y=104, filas hasta fragmentos -154 y
    # nav y=-190 con Menú de piedra (textura) en el centro.
    lz = Lienzo("fondo-menu-noche", dim=0.35)
    panel(lz, 510)
    lz.texto("BESTIARIO", 0, 192, 30, color=ORO)
    lz.texto("1 / 5", 0, 170, 15, color=TINTA, serif=False, bold=False)
    marco(lz, "bestiario-juey", 1, -62, 104, 72)
    marco(lz, "juey-sano", 1, 62, 104, 72, alpha=0.25)
    candado(lz, 62, 104, 34)
    lz.texto("???", 0, 28, 22, color=ORO)
    lz.texto("Libera al animal para verlo.", 0, -30, 14.5, color=TINTA,
             serif=False, bold=False, wrap=248)
    lz.paste(asset("gema-sol-grande"), -106, -124, 36, 36)
    lz.texto("El sol viejo de la isla limpia la oscuridad.", 18, -124,
             13.5, color=ORO, serif=False, bold=False, wrap=196)
    lz.texto("Fragmentos  0 de 5", 0, -154, 14, color=TINTA,
             serif=False, bold=False)
    lz.paste(asset("flecha-piedra-izquierda"), -94, -190, 56, 56)
    boton(lz, "Menú", 0, -190, w=128, h=50, pt=17)
    lz.paste(asset("flecha-piedra-derecha"), 94, -190, 56, 56)
    isla(lz)
    return lz.img


def splash():
    # SplashSol a mitad de pasada (progreso 0.5, t=1.00 s): dos
    # bandas de la misma pasada inclinadas -18° en x=0 — disco a
    # alfa pico 0.55 recortada al círculo (centro 0.503/0.430,
    # radio 0.178 del ancho) y nombre más tenue (0.30) recortada a
    # una elipse sobre su caja (y 0.588-0.688 desde arriba).
    from PIL import Image, ImageDraw, ImageFilter
    lz = Lienzo("splash-sol")
    sol_x = (0.503 - 0.5) * PW
    sol_y = (0.5 - 0.430) * PH
    radio = 0.178 * PW
    nombre_y = (0.5 - 0.638) * PH
    nombre_alto = 0.100 * PH
    nombre_ancho = 0.808 * PW

    def banda(centro_y, alto, pico, mascara):
        ancho_banda = 0.22 * PW
        im = Image.new("RGBA", (int(ancho_banda * S), int(alto * S)),
                       (0, 0, 0, 0))
        px = im.load()
        for ix in range(im.width):
            u = ix / max(1, im.width - 1)
            perfil = math.sin(math.pi * u) ** 1.5
            alfa = int(255 * pico * perfil)
            for iy in range(0, im.height, 4):
                for dy in range(4):
                    if iy + dy < im.height:
                        px[ix, iy + dy] = (255, 235, 173, alfa)
        im = im.rotate(18, resample=Image.BICUBIC, expand=True)
        luz = Image.new("RGBA", lz.img.size, (0, 0, 0, 0))
        bx, by = lz.xy(0, centro_y)
        luz.alpha_composite(im, (int(bx - im.width / 2),
                                 int(by - im.height / 2)))
        mascara = mascara.filter(ImageFilter.GaussianBlur(3 * S))
        luz.putalpha(Image.composite(
            luz.getchannel("A"), Image.new("L", lz.img.size, 0), mascara))
        lz.img.alpha_composite(luz)

    mascara_disco = Image.new("L", lz.img.size, 0)
    cx, cy = lz.xy(sol_x, sol_y)
    ImageDraw.Draw(mascara_disco).ellipse(
        [cx - radio * S, cy - radio * S, cx + radio * S, cy + radio * S],
        fill=255)
    banda(sol_y, radio * 2 + 90, 0.55, mascara_disco)
    mascara_nombre = Image.new("L", lz.img.size, 0)
    x0, y0 = lz.xy(-nombre_ancho / 2, nombre_y + nombre_alto * 0.75)
    x1, y1 = lz.xy(nombre_ancho / 2, nombre_y - nombre_alto * 0.75)
    ImageDraw.Draw(mascara_nombre).ellipse([x0, y0, x1, y1], fill=255)
    banda(nombre_y, nombre_alto + 90, 0.30, mascara_nombre)
    isla(lz)
    return lz.img


def lamina_panel(img):
    """Panel que gira solo en gravedad hacia arriba; de lado va
    derecho del aparato (makeContainedMenu): [0, 180, 0, 0]."""
    from PIL import Image, ImageDraw, ImageFont
    from preview_080 import SANS
    mini = img.resize((PW, PH), Image.LANCZOS)
    hoja = Image.new("RGBA", (PW * 4 + 30, PH + 40), (16, 14, 26, 255))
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
    return hoja


if __name__ == "__main__":
    # Menú y splash van derechos del aparato siempre (zRotation 0);
    # Ajustes y Bestiario giran con el jugador solo hacia arriba.
    pantallas = [("menu", menu(), False),
                 ("ajustes", ajustes(), True),
                 ("ajustes-armado", ajustes(armado=True), True),
                 ("bestiario", bestiario(), True),
                 ("splash", splash(), False)]
    for nombre, img, gira_panel in pantallas:
        img.convert("RGB").save(ROOT / f"preview-082-{nombre}.png")
        hoja = (lamina_panel(img) if gira_panel
                else lamina_gravedades(img, False))
        hoja.convert("RGB").save(ROOT / f"preview-082-{nombre}-gravedades.png")
        print(f"preview-082-{nombre}.png + lámina de 4 gravedades "
              f"(maqueta, no captura)")
