#!/usr/bin/env python3
"""Borikén 0.4.0 — maquetas fieles del layout nuevo, vertical y lateral.

    python3 tools/preview_040.py

No es una ilustración de lo que nos gustaría: importa las cuentas de
tools/layout_040.py (espejo del Swift), pinta los assets reales a su
tamaño real en un 390x844, dibuja las tarjetas, píldoras recortadas,
chips y anillo con las mismas medidas y colores de GameSceneHUD.swift /
GameSceneCombat.swift, y pone la Dynamic Island y el indicador de inicio
donde van de verdad en cada gravedad. Si algo se sale o se ve pegado aquí,
se arregla en el código, no en la maqueta.

Estado enseñado (el mismo en las dos): guabá a 148/325 con el cristal
partido (cracks2), anillo de ataque al 64% con 4 s, línea al 55%, vida
78/100, escudo 12, Corazón a 4 de 6 y multiplicador x2 listo con 7 cargas.
La lateral es la gravedad en la que la isla cae del lado del animal, que
es la tarjeta estrecha de verdad (103 pt).
"""

import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from layout_040 import layout, enemy_vertical_inside, player_vertical_inside

ROOT = Path(__file__).parent.parent
ASSETS = ROOT / "ProyectoGravedad" / "Assets.xcassets"
S = 2  # px por pt

PIEDRA = (38, 32, 28, 242)
HONDO = (20, 17, 15, 247)
HUECO = (12, 10, 12, 250)
ORO = (206, 164, 92, 255)
ORO_LUZ = (246, 216, 154, 255)
TINTA = (245, 237, 219, 255)
CRISTAL = (168, 92, 255, 255)
ROJO = (217, 56, 51, 255)
VERDE = (64, 199, 97, 255)
AZUL = (51, 140, 230, 255)
DORADO = (255, 199, 64, 255)
VIOLETA = (168, 107, 242, 255)
NARANJA = (255, 158, 51, 255)

FONT = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf"
# Solo para la maqueta: en iOS estos glifos y el escudo emoji vienen del
# sistema; Noto Sans no los trae y DejaVu sí.
FONT_G = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
GLIFOS = "♥◈❚↺↻"


class Pincel:
    """ImageDraw en modo RGBA REEMPLAZA el píxel con su alfa en vez de
    mezclarlo, así que un brillo al 9% salía violeta sólido y las celdas
    al 38% salían negras. Cada forma va en su capa y se compone: la
    maqueta tiene que mentir en nada, ni en el alfa."""

    def __init__(self, lienzo):
        self.lienzo = lienzo

    def __getattr__(self, nombre):
        def dibujar(*a, **k):
            if nombre == "textlength":
                return ImageDraw.Draw(self.lienzo.img).textlength(*a, **k)
            capa = Image.new("RGBA", self.lienzo.img.size, (0, 0, 0, 0))
            getattr(ImageDraw.Draw(capa, "RGBA"), nombre)(*a, **k)
            self.lienzo.img.alpha_composite(capa)
        return dibujar


def asset(name):
    for ext in ("png", "jpg"):
        p = ASSETS / f"{name}.imageset" / f"{name}.{ext}"
        if p.exists():
            return Image.open(p).convert("RGBA")
    raise FileNotFoundError(name)


def font(pt, bold=True, texto=""):
    ruta = FONT_G if any(g in texto for g in GLIFOS) else (FONT if bold else FONT_R)
    return ImageFont.truetype(ruta, int(pt * S))


class Lienzo:
    """Coordenadas del jugador (origen al centro, +y arriba) -> píxeles."""

    def __init__(self, pw, ph, fondo):
        self.pw, self.ph = pw, ph
        self.img = Image.new("RGBA", (int(pw * S), int(ph * S)), (10, 8, 18, 255))
        bg = asset(fondo)
        k = max(pw * S / bg.width, ph * S / bg.height)
        bg = bg.resize((int(bg.width * k), int(bg.height * k)), Image.LANCZOS)
        self.img.paste(bg, ((self.img.width - bg.width) // 2,
                            (self.img.height - bg.height) // 2))
        self.d = Pincel(self)

    def xy(self, x, y):
        return ((x + self.pw / 2) * S, (self.ph / 2 - y) * S)

    def rect(self, cx, cy, w, h):
        x0, y0 = self.xy(cx - w / 2, cy + h / 2)
        x1, y1 = self.xy(cx + w / 2, cy - h / 2)
        return [x0, y0, x1, y1]

    def paste(self, im, cx, cy, w, h=None):
        h = w if h is None else h
        im = im.resize((max(1, int(w * S)), max(1, int(h * S))), Image.LANCZOS)
        x, y = self.xy(cx - w / 2, cy + h / 2)
        self.img.alpha_composite(im, (int(x), int(y)))
        self.d = Pincel(self)

    def texto(self, t, cx, cy, pt, color=TINTA, bold=True, ancho=None):
        f = font(pt, bold, t)
        lineas = [t]
        if ancho:
            lineas, actual = [], ""
            for palabra in t.split():
                prueba = (actual + " " + palabra).strip()
                if self.d.textlength(prueba, font=f) > ancho * S and actual:
                    lineas.append(actual)
                    actual = palabra
                else:
                    actual = prueba
            lineas.append(actual)
        alto = pt * 1.22
        y = cy + alto * (len(lineas) - 1) / 2
        for linea in lineas:
            x, yy = self.xy(cx, y)
            self.d.text((x, yy + 1.5 * S), linea, font=f, anchor="mm",
                        fill=(0, 0, 0, 160))
            self.d.text((x, yy), linea, font=f, anchor="mm", fill=color)
            y -= alto

    # --- piezas de GameSceneHUD.swift, con sus medidas ---
    def tarjeta(self, cx, cy, w, h, radio=18, inset=False):
        self.d.rounded_rectangle(self.rect(cx, cy - 3, w, h), radius=radio * S,
                                 fill=(0, 0, 0, 107 if not inset else 60))
        self.d.rounded_rectangle(
            self.rect(cx, cy, w, h), radius=radio * S,
            fill=HONDO if inset else PIEDRA,
            outline=(206, 164, 92, 97 if inset else 217),
            width=int((1.2 if inset else 1.5) * S))
        self.d.rounded_rectangle(self.rect(cx, cy, w - 5, h - 5),
                                 radius=max(4, radio - 3) * S,
                                 outline=(246, 216, 154, 51), width=S)

    def pildora(self, cx, cy, w, h, fraccion, color, texto=None, pt=13,
                fantasma=None):
        fraccion = min(1.0, max(0.0, fraccion))
        self.d.rounded_rectangle(self.rect(cx, cy - 2, w, h), radius=h / 2 * S,
                                 fill=(0, 0, 0, 102))
        self.d.rounded_rectangle(self.rect(cx, cy, w, h), radius=h / 2 * S, fill=HUECO)
        iw, ih = w - 4, h - 4
        capa = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        dc = ImageDraw.Draw(capa)
        if fantasma:
            dc.rectangle(self.rect(cx - iw / 2 + iw * fantasma / 2, cy,
                                   iw * fantasma, ih), fill=(255, 191, 140, 242))
        if fraccion > 0:
            dc.rectangle(self.rect(cx - iw / 2 + iw * fraccion / 2, cy,
                                   iw * fraccion, ih), fill=color)
        dc.rectangle(self.rect(cx, cy + ih / 2 - ih * 0.22, iw, ih * 0.44),
                     fill=(255, 255, 255, 51))
        mascara = Image.new("L", self.img.size, 0)
        ImageDraw.Draw(mascara).rounded_rectangle(
            self.rect(cx, cy, iw, ih), radius=ih / 2 * S, fill=255)
        capa.putalpha(Image.composite(capa.getchannel("A"),
                                      Image.new("L", self.img.size, 0), mascara))
        self.img.alpha_composite(capa)
        self.d = Pincel(self)
        self.d.rounded_rectangle(self.rect(cx, cy, w, h), radius=h / 2 * S,
                                 outline=(206, 164, 92, 230), width=int(1.5 * S))
        if texto:
            self.texto(texto, cx, cy, pt, color=(255, 255, 255, 255))

    def boton(self, cx, cy, glifo):
        self.d.ellipse(self.rect(cx, cy - 3, 42, 42), fill=(0, 0, 0, 140))
        self.d.ellipse(self.rect(cx, cy, 42, 42), fill=(26, 23, 41, 245),
                       outline=(255, 209, 89, 217), width=int(1.8 * S))
        self.d.ellipse(self.rect(cx, cy, 35, 35), outline=(255, 255, 255, 33), width=S)
        self.texto(glifo, cx, cy + 1, 19)

    def chip_corazon(self, cx, cy, w, h, carga, apilado=False):
        self.tarjeta(cx, cy, w, h, radio=13, inset=True)
        paso = 12.5
        if apilado:
            self.paste(asset("heart"), cx, cy + h / 2 - 19, 30)
            puntos = [(cx - paso * 5 / 2 + paso * i, cy - h / 2 + 13) for i in range(6)]
        else:
            lado = min(32, h - 10)
            ix = cx - w / 2 + 10 + lado / 2
            self.paste(asset("heart"), ix, cy, lado)
            x0 = ix + lado / 2 + 8
            hueco = cx + w / 2 - 8 - x0
            p = min(paso, hueco / 5)
            puntos = [(x0 + (hueco - p * 5) / 2 + p * i, cy) for i in range(6)]
        for i, (x, y) in enumerate(puntos):
            encendida = i < min(6, carga)
            self.d.ellipse(self.rect(x, y, 9.2, 9.2),
                           fill=DORADO if encendida else (0, 0, 0, 166),
                           outline=ORO_LUZ if encendida else (206, 164, 92, 115),
                           width=int(1.2 * S))

    def chip_gravedad(self, cx, cy, w, h, carga, texto_x, apilado=False):
        self.tarjeta(cx, cy, w, h, radio=13, inset=True)
        self.d.rounded_rectangle(self.rect(cx, cy, w, h), radius=13 * S,
                                 outline=CRISTAL, width=2 * S)
        if apilado:
            self.paste(asset("gem4"), cx - 24, cy + h / 2 - 18, 26)
            self.texto(texto_x, cx + 14, cy + h / 2 - 18, 19, color=(209, 158, 255, 255))
            bx, by, bw = cx, cy - h / 2 + 14, w - 18
        else:
            lado = min(30, h - 10)
            ix = cx - w / 2 + 8 + lado / 2
            self.paste(asset("gem4"), ix, cy, lado)
            x0, x1 = ix + lado / 2 + 7, cx + w / 2 - 9
            self.texto(texto_x, (x0 + x1) / 2, cy + 10, 17,
                       color=(209, 158, 255, 255))
            bx, by, bw = (x0 + x1) / 2, cy - 11, max(30, x1 - x0)
        self.pildora(bx, by, bw, 12, min(9, carga) / 9, VIOLETA)
        for i in (1, 2):
            x = bx - (bw - 4) / 2 + (bw - 4) * i / 3
            self.d.rectangle(self.rect(x, by, 1.6, 12), fill=(246, 216, 154, 191))

    def medallon(self, cx, cy, lado, anillo=0.64, cuenta="4s"):
        r = lado / 2 + 4
        self.d.ellipse(self.rect(cx, cy, (r + 5) * 2, (r + 5) * 2),
                       fill=(168, 92, 255, int(51 * 0.46)))
        self.d.ellipse(self.rect(cx, cy, r * 2, r * 2), outline=(0, 0, 0, 191),
                       width=6 * S)
        self.paste(asset("enemy2"), cx, cy, lado)
        self.paste(asset("cracks2"), cx, cy, lado)
        # Anillo de ataque desde arriba, en sentido del reloj.
        self.d.arc(self.rect(cx, cy, r * 2, r * 2), start=-90,
                   end=-90 + 360 * anillo, fill=NARANJA, width=5 * S)
        chip_y = cy - (r - 5)
        self.d.rounded_rectangle(self.rect(cx, chip_y, 36, 19), radius=9.5 * S,
                                 fill=HONDO, outline=(206, 164, 92, 230),
                                 width=int(1.2 * S))
        self.texto(cuenta, cx, chip_y, 12)
        return r


def tablero(lz, L, alturas, raices=()):
    c = L["cell"]
    _, _, pw, pd = L["panel"]
    panel = asset("panel")
    if not L["vertical"]:
        panel = panel.rotate(-90, expand=True)
    lz.paste(panel, 0, 0, pw, pd)
    cols = len(alturas)
    filas = 8 if L["vertical"] else 6
    rng = random.Random(4040)
    tipos = {}
    for x in range(cols):
        for y in range(filas):
            cx = (x - (cols - 1) / 2) * c
            cy = (y - (filas - 1) / 2) * c
            lado = c - 5
            lz.d.rounded_rectangle(lz.rect(cx, cy, lado, lado), radius=9 * S,
                                   fill=(0, 0, 0, 97),
                                   outline=(255, 255, 255, 18), width=S)
            if y < alturas[x]:
                while True:
                    t = rng.randrange(5)
                    if not (tipos.get((x - 1, y)) == t == tipos.get((x - 2, y))
                            or tipos.get((x, y - 1)) == t == tipos.get((x, y - 2))):
                        break
                tipos[(x, y)] = t
                lz.paste(asset(f"gem{t}"), cx, cy, c * 0.96)
                if (x, y) in raices:
                    lz.paste(asset("roots"), cx, cy, c * 1.08)
    # Borde de gravedad dorado, sobre el marco.
    lz.d.rectangle(lz.rect(0, -pd / 2 + 3, pw - 18, 6),
                   fill=(255, 204, 0, 230))


def vertical():
    L = layout(390, 844, 59, 34, "down")
    pw, ph = L["player"]
    lz = Lienzo(pw, ph, "bg_n2")
    tablero(lz, L, [6, 5, 7, 5, 6, 4], raices={(1, 3), (4, 2)})
    _, cy, cw, ch = L["enemy"]
    lz.tarjeta(0, cy, cw, ch)
    e = enemy_vertical_inside(cw, ch)
    lz.medallon(e["portrait_x"], cy, e["portrait"])
    lz.texto("Guabá de las Raíces", e["col_x"], cy + e["name_y"], 18, color=ORO_LUZ)
    lz.pildora(e["col_x"], cy + e["hp_y"], e["col_w"], 24, 148 / 325, ROJO,
               "148 / 325", fantasma=186 / 325)
    lz.texto("Ataca en 4 s · raíces", e["col_x"], cy + e["status_y"], 13,
             color=(245, 237, 219, 217), bold=False)
    col_x0 = e["col_x"] - e["col_w"] / 2
    lz.texto("LÍNEA", col_x0 + 22, cy + e["line_y"], 10.5,
             color=(245, 237, 219, 184))
    lw = e["col_w"] - 50
    lz.pildora(col_x0 + 50 + lw / 2, cy + e["line_y"], lw, 12, 0.55, DORADO)

    _, cy, cw, ch = L["player_card"]
    lz.tarjeta(0, cy, cw, ch)
    p = player_vertical_inside(cw, ch)
    x0 = -cw / 2 + 12
    f1, f2 = cy + p["row1_y"], cy + p["row2_y"]
    lz.pildora(x0 + p["hp_w"] / 2, f1, p["hp_w"], 24, 0.78, VERDE, "♥ 78 / 100")
    lz.pildora(x0 + p["hp_w"] + 8 + 39, f1, 78, 24, 12 / 40, AZUL, "◈ 12")
    lz.boton(cw / 2 - 12 - 21, f1, "❚❚")
    lz.boton(x0 + 21, f2, "↺")
    lz.chip_corazon(x0 + 48 + p["chip_w"] / 2, f2, p["chip_w"], 44, 4)
    lz.chip_gravedad(x0 + 48 + p["chip_w"] + 6 + p["chip_w"] / 2, f2,
                     p["chip_w"], 44, 7, "×2")
    lz.boton(cw / 2 - 12 - 21, f2, "↻")
    # Dynamic Island e indicador, donde van de verdad.
    lz.d.rounded_rectangle(lz.rect(0, ph / 2 - 29.5, 126, 37), radius=18 * S,
                           fill=(0, 0, 0, 255))
    lz.d.rounded_rectangle(lz.rect(0, -ph / 2 + 8, 139, 5), radius=2 * S,
                           fill=(255, 255, 255, 200))
    return lz.img, L


def lateral():
    L = layout(390, 844, 59, 34, "left")
    pw, ph = L["player"]
    lz = Lienzo(pw, ph, "bg_n2")
    tablero(lz, L, [4, 5, 3, 5, 4, 5, 3, 4], raices={(2, 2), (6, 1)})
    ex, _, ew, ch = L["enemy"]
    lz.tarjeta(ex, 0, ew, ch)
    retrato = min(ew - 20, 108)
    r = retrato / 2 + 4
    ry = ch / 2 - 16 - r
    lz.medallon(ex, ry, retrato)
    nombre = ry - r - 28
    lz.texto("Guabá de las Raíces", ex, nombre, 16, color=ORO_LUZ, ancho=ew - 14)
    lz.pildora(ex, nombre - 36, ew - 18, 24, 148 / 325, ROJO, "148 / 325",
               pt=11.5 if ew < 112 else 13, fantasma=186 / 325)
    lz.texto("PARTIDO", ex, nombre - 62, 11, color=CRISTAL)
    lz.texto("Ataca en 4 s · raíces", ex, nombre - 96, 12.5,
             color=(245, 237, 219, 217), bold=False, ancho=ew - 16)
    lz.texto("LÍNEA", ex, -ch / 2 + 52, 10.5, color=(245, 237, 219, 184))
    lz.pildora(ex, -ch / 2 + 30, ew - 20, 12, 0.55, DORADO)

    px, _, w, ch = L["player_card"]
    lz.tarjeta(px, 0, w, ch)
    lz.boton(px, ch / 2 - 32, "❚❚")
    lz.pildora(px, ch / 2 - 76, w - 18, 24, 0.78, VERDE, "♥ 78 / 100",
               pt=11.5 if w < 112 else 13)
    lz.pildora(px, ch / 2 - 110, w - 18, 22, 12 / 40, AZUL, "◈ 12", pt=12.5)
    lz.chip_corazon(px, ch / 2 - 162, w - 16, 56, 4, apilado=True)
    lz.chip_gravedad(px, ch / 2 - 226, w - 16, 56, 7, "×2", apilado=True)
    lz.boton(px - 25, -ch / 2 + 34, "↺")
    lz.boton(px + 25, -ch / 2 + 34, "↻")
    # La isla clavada al aparato: de lado es una pastilla vertical en el
    # borde del animal, y por eso su tarjeta es la estrecha.
    lz.d.rounded_rectangle(lz.rect(-pw / 2 + 29.5, 0, 37, 126), radius=18 * S,
                           fill=(0, 0, 0, 255))
    lz.d.rounded_rectangle(lz.rect(pw / 2 - 8, 0, 5, 139), radius=2 * S,
                           fill=(255, 255, 255, 200))
    return lz.img, L


if __name__ == "__main__":
    for nombre, hacer in (("preview-040-vertical.png", vertical),
                          ("preview-040-lateral.png", lateral)):
        img, L = hacer()
        img.convert("RGB").save(ROOT / nombre)
        print(f"{nombre}: {img.width}x{img.height} px ({S}x), celda "
              f"{L['cell']:.1f} pt, panel {L['panel'][2]:.0f}x{L['panel'][3]:.0f}, "
              f"animal {L['enemy'][2]:.0f}x{L['enemy'][3]:.0f}, "
              f"jugador {L['player_card'][2]:.0f}x{L['player_card'][3]:.0f}")
