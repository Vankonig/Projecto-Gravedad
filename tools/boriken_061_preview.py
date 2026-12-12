#!/usr/bin/env python3
"""Lámina de contacto 0.6.1: todas las piezas + pruebas a tamaño real."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
CON = ROOT / "concepts" / "0.6.1"
AB64 = ROOT / "ProyectoGravedad" / "Assets.xcassets"

W = 1560
BG = (24, 22, 28)
INK = (235, 225, 200)
MUT = (160, 150, 130)
GOLD = (212, 175, 90)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def f(sz, bold=True):
    return ImageFont.truetype(FB if bold else FR, sz)


def load(name):
    return Image.open(CON / f"{name}.png")


def paste(img, canvas, box, size=None):
    im = img.convert("RGBA")
    if size:
        im = im.resize(size, Image.LANCZOS)
    canvas.paste(im, box, im)


def label(d, x, y, text, size=34, color=INK, bold=True):
    d.text((x, y), text, font=f(size, bold), fill=color)


def sub(d, x, y, text, size=26):
    d.text((x, y), text, font=f(size, False), fill=MUT)


# Altura: cabecera 90 + gema 620 + checks 470 + caos 420 + fondo/lib 950
# + boss-mira 470 + pie 100
H = 90 + 620 + 470 + 420 + 950 + 470 + 100
sheet = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(sheet)
y = 30
label(d, 40, y, "Borikén 0.6.1 (build 9) — Arte nuevo", 44)
sub(d, 40, y + 58, "Piedra tallada moderna · sol geométrico original sin cara · "
                   "sin petroglifos reales · Caona/Kukú/icono no tocados", 26)
y = 130

# --- Gema del sol ---
label(d, 40, y, "1 · Gema del sol taíno", 36)
sub(d, 40, y + 46, "gema-sol.png 192 · gema-sol-grande.png 512 · "
                   "disco con rayos triangulares, dorado y naranja, SIN cara", 26)
sol = load("gema-sol-grande")
paste(sheet, sheet, (60, y + 110), (440, 440)) if False else None
sheet.paste(sol.resize((440, 440), Image.LANCZOS), (60, y + 110),
            sol.resize((440, 440), Image.LANCZOS))
# A 59 px junto a gem0-4
label(d, 560, y + 110, "A 59 px (tamaño de tablero) junto a gem0–4:", 28)
gx = 560
for i in range(5):
    g = Image.open(AB64 / f"gem{i}.imageset" / f"gem{i}.png")
    sheet.paste(g.resize((59, 59), Image.LANCZOS), (gx, y + 155),
                g.resize((59, 59), Image.LANCZOS))
    gx += 75
s59 = load("gema-sol").resize((59, 59), Image.LANCZOS)
sheet.paste(s59, (gx, y + 155), s59)
d.text((gx, y + 220), "← sol", font=f(26), fill=GOLD)
label(d, 560, y + 280, "A 177 px:", 28)
s177 = load("gema-sol").resize((177, 177), Image.LANCZOS)
sheet.paste(s177, (560, y + 325), s177)
label(d, 800, y + 340, "Lectura: silueta redonda con puntas;\n"
                       "a 59 px se distingue de gem0–4\n"
                       "por el borde oscuro + rayos.", 26)
y += 620

# --- Checks ---
label(d, 40, y, "2 · Checks de nodo de mapa", 36)
sub(d, 40, y + 46, "check-dorado / check-violeta / check-vacio · 256 px · "
                   "círculo de piedra", 26)
x = 60
for name, txt in [("check-dorado", "Normal / Hard"),
                  ("check-violeta", "Caos"),
                  ("check-vacio", "Sin completar")]:
    im = load(name)
    sheet.paste(im.resize((220, 220), Image.LANCZOS), (x, y + 110),
                im.resize((220, 220), Image.LANCZOS))
    label(d, x, y + 345, txt, 26)
    small = im.resize((60, 60), Image.LANCZOS)
    sheet.paste(small, (x + 110, y + 395), small)
    d.text((x, y + 410), "60 px →", font=f(24), fill=MUT)
    x += 480
y += 470

# --- Caos ---
label(d, 40, y, "3 · Marca Caos + tinte", 36)
sub(d, 40, y + 46, "caos-marca.png 512 (remolino violeta/negro, sin calavera) · "
                   "tinte-caos.png 512 (vignette procedural)", 26)
caos = load("caos-marca")
sheet.paste(caos.resize((220, 220), Image.LANCZOS), (60, y + 110),
            caos.resize((220, 220), Image.LANCZOS))
cs = caos.resize((60, 60), Image.LANCZOS)
sheet.paste(cs, (330, y + 180), cs)
d.text((330, y + 250), "60 px", font=f(24), fill=MUT)
label(d, 560, y + 110, "Tinte Caos sobre fondo oscuro:", 28)
sw = Image.new("RGBA", (420, 220), (30, 60, 45, 255))
tinte = load("tinte-caos").resize((420, 220), Image.LANCZOS)
sw.alpha_composite(tinte)
sheet.paste(sw.convert("RGB"), (560, y + 150))
sub(d, 560, y + 385, "Centro limpio (alfa 0), bordes violeta oscuro (alfa 175).", 24)
y += 420

# --- Fondo + liberación ---
label(d, 40, y, "4 · Fondo de menús + liberación", 36)
sub(d, 40, y + 46, "fondo-menu-noche.png 1170×2532 · liberacion.png 1024×1280 "
                   "(versión JUEY)", 26)
fondo = Image.open(CON / "fondo-menu-noche.png")
fw = fondo.resize((380, 820), Image.LANCZOS)
sheet.paste(fw, (60, y + 110))
# Mock de título sobre el fondo
mock = fw.copy()
md = ImageDraw.Draw(mock)
md.text((190, 150), "BORIKÉN", font=f(64), fill=(232, 196, 110),
        anchor="ma", stroke_width=2, stroke_fill=(40, 28, 8))
md.text((190, 230), "El Corazón Roto", font=f(30, False),
        fill=(220, 200, 150), anchor="ma")
sheet.paste(mock, (60, y + 110))
lib = Image.open(CON / "liberacion.png").resize((560, 700), Image.LANCZOS)
sheet.paste(lib, (520, y + 110))
label(d, 1120, y + 110, "El Yunque de noche:\n"
                         "cielo con estrellas,\nniebla, cucubanos,\n"
                         "ceiba abajo.\n\n"
                         "Zona del título:\ncielo despejado con\n"
                         "brillo de luna.\n\n"
                         "Zona de botones:\nparte baja oscura\ny lisa.",
      28)
label(d, 1120, y + 560, "Liberación (juey):\ncristal violeta roto,\nluz dorada, juey sano\nemergiendo.",
      28)
y += 950

# --- El boss te mira ---
label(d, 40, y, "5 · El boss te mira — nodos grandes del mapa", 36)
sub(d, 40, y + 46, "boss-mira-*.png 512 · sombra oscura, ojos violetas "
                   "brillando · sin texto · del interior corrupto 0.6.0", 26)
x = 60
for name, txt in [("boss-mira-juey", "Juey"),
                  ("boss-mira-guaba", "Guabá"),
                  ("boss-mira-culebron", "Culebrón"),
                  ("boss-mira-mucaro", "Múcaro"),
                  ("boss-mira-sapo", "Sapo")]:
    im = load(name)  # RGB, fondo oscuro: pegar sin máscara
    sheet.paste(im.resize((220, 220), Image.LANCZOS), (x, y + 110))
    label(d, x, y + 345, txt, 26)
    small = im.resize((60, 60), Image.LANCZOS)
    sheet.paste(small, (x + 80, y + 395))
    d.text((x, y + 410), "60 px →", font=f(24), fill=MUT)
    x += 300
y += 470
sub(d, 40, y, "Lámina revisada a ojo · concepts/0.6.1/ · 2026-12-11", 24)

sheet.save(CON / "preview-061-arte.png", optimize=True)
print(f"preview-061-arte.png  {sheet.size}  "
      f"{(CON / 'preview-061-arte.png').stat().st_size:,} bytes")
