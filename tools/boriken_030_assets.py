#!/usr/bin/env python3
"""
Borikén: El Corazón Roto 0.3.0 — arte pulido, mismo estilo de piedra.

William aprobó el concepto vertical ("Así mismo"): mismas gemas de piedra
de la isla con tallados y conchitas, pero bordes nítidos, luz en el filo,
brillo suave desde adentro, marco redondeado de piedra oscura + oro y
fondos que respiran (atardecer en El Yunque, no caverna fangosa).

De dónde sale cada cosa:
  - gem0..gem4: recortes DIRECTOS del concepto aprobado (el mejor
    ejemplar de cada color, segmentado por tono contra el tablero azul
    marino, bisel oscuro incluido). Orientación canónica derecha (gota
    con la punta arriba, triángulo con la base abajo) porque el código
    las rota según la gravedad. Sombra CENTRADA y sutil (sin offset):
    una sombra asimétrica rotaría con la gema y se vería mal de lado.
  - concepts/030-raw/: hojas nuevas generadas referenciando el concepto
    aprobado — 6 fondos (2 trípticos), 3 animales grandes y props
    (roca / raíces / corazón partido sobre magenta plano para recortar).
  - Procedural aquí: panel de piedra oscura + oro, anillos de medallón,
    spark e icono compuesto. Patrones geométricos originales; ningún
    símbolo sagrado ni arqueológico real. Sin texto en ningún asset.

Contrato con el código (leído, no tocado): gem0 hematita roja, gem1
crisocola azul, gem2 serpentinita verde, gem3 guanín dorado, gem4
amatista violeta; gemas/roca cuadradas a 0.96 de celda, raíces overlay
a 1.08, panel ESTIRADO a tablero+28pt (no 9-slice: por eso 628x818 =
2x el panel de combate 314x409, marco fino que no se mete bajo las
celdas), fondos cover, enemigos cuadrados con medallón en el arte,
spark aditivo. Mismos nombres de siempre.

Uso:  python3 tools/boriken_030_assets.py
Escribe binarios en Assets.xcassets, AssetsBase64/*.b64 SOLO de las
imágenes que cambia (sonidos intactos) y las vistas previas 0.3.0.
Después: python3 tools/make_assets_b64.py
"""
import base64
import hashlib
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
XC = ROOT / "ProyectoGravedad" / "Assets.xcassets"
B64 = ROOT / "AssetsBase64"
CON = ROOT / "concepts"
RAW = CON / "030-raw"

CONCEPT = CON / ("media-generation-tall-vertical-portrait-phone-s-0-"
                 "9a6e42d8-ccb7-45f8-8df0-3a1937d4522d.webp")


def raw(tag):
    hits = list(RAW.glob(f"*{tag}*.webp"))
    assert len(hits) == 1, (tag, hits)
    return Image.open(hits[0]).convert("RGB")


# ------------------------------------------------------------------ helpers

def enhance(img, color=1.05, bright=1.03, contrast=1.03, sharp=1.25):
    img = ImageEnhance.Color(img).enhance(color)
    img = ImageEnhance.Brightness(img).enhance(bright)
    img = ImageEnhance.Contrast(img).enhance(contrast)
    return ImageEnhance.Sharpness(img).enhance(sharp)


def smooth_mask(m, blur=1.1):
    a = ndimage.gaussian_filter(m.astype(float), blur)
    return Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))


def largest(m):
    lab, k = ndimage.label(m)
    if k == 0:
        return m
    sizes = ndimage.sum(m, lab, range(1, k + 1))
    return lab == int(np.argmax(sizes)) + 1


def outlined(piece_rgb, mask, px=2, color=(18, 13, 12)):
    """Filo oscuro de piedra alrededor de la silueta: separa la pieza de
    cualquier fondo y mata el último resto de halo del recorte."""
    m = np.asarray(mask) > 128
    dil = ndimage.binary_dilation(m, np.ones((3, 3)), iterations=px)
    layer = Image.new("RGBA", piece_rgb.size, color + (255,))
    layer.putalpha(smooth_mask(dil, 1.0))
    piece = piece_rgb.convert("RGBA")
    piece.putalpha(mask)
    layer.alpha_composite(piece)
    return layer.crop(layer.getchannel("A").getbbox())


def place(piece, canvas, max_dim, shadow_alpha=95, shadow_blur=6):
    """Centra la pieza con sombra CENTRADA (sin offset): las gemas rotan
    con la gravedad y una sombra corrida rotaría con ellas."""
    k = max_dim / max(piece.size)
    p = piece.resize((max(1, round(piece.width * k)),
                      max(1, round(piece.height * k))), Image.LANCZOS)
    img = Image.new("RGBA", (canvas, canvas), (0, 0, 0, 0))
    x, y = (canvas - p.width) // 2, (canvas - p.height) // 2
    if shadow_alpha:
        sh = Image.new("RGBA", (canvas, canvas), (5, 4, 10, 255))
        a = Image.new("L", (canvas, canvas), 0)
        a.paste(p.getchannel("A").point(lambda v: v * shadow_alpha // 255), (x, y))
        sh.putalpha(a.filter(ImageFilter.GaussianBlur(shadow_blur)))
        img.alpha_composite(sh)
    img.alpha_composite(p, (x, y))
    return img


def fbm(w, h, seed=7, octaves=(6, 14, 34, 80)):
    """Ruido fractal 0..1 para textura de piedra (sin dependencias raras)."""
    rng = np.random.default_rng(seed)
    out, amp, tot = np.zeros((h, w)), 1.0, 0.0
    for n in octaves:
        small = rng.random((max(2, n * h // w), n))
        im = Image.fromarray((small * 255).astype(np.uint8)) \
            .resize((w, h), Image.BICUBIC)
        out += np.asarray(im).astype(float) / 255 * amp
        tot += amp
        amp *= 0.55
    return out / tot


def textured(size, base, seed=7, amount=0.34, warm=0.0):
    w, h = size
    n = fbm(w, h, seed)
    k = 1 + (n - 0.5) * 2 * amount
    rgb = np.zeros((h, w, 3), float)
    for i in range(3):
        rgb[:, :, i] = base[i] * k + (warm if i == 0 else 0) * (n - 0.5) * 30
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))


# -------------------------------------------------------------------- gemas
# Mejor ejemplar de cada color en el concepto aprobado (1008x2128), con
# ventana ajustada para no tocar vecinas ni el brillo del marco, y
# predicado de tono: el tablero es azul marino apagado (B apenas > R),
# así que hasta el bisel oscuro de cada gema se separa por su tono.
GEMS = {
    # nombre: (ventana, predicado R,G,B, lado mayor en lienzo 192)
    "gem0": ((192, 1553, 352, 1719),
             lambda R, G, B: (R > 30) & (R > G + 14) & (R > B + 10), 176),
    "gem1": ((511, 1723, 651, 1891),
             lambda R, G, B: (B > 36) & (B > R + 25) & (G > R + 16), 182),
    "gem2": ((193, 1724, 349, 1888),
             lambda R, G, B: (G > 20) & (G > B + 9) & (G >= R - 5), 172),
    "gem3": ((653, 1724, 813, 1890),
             lambda R, G, B: (R > 45) & (R > B + 28) & (G > B + 8), 180),
    "gem4": ((352, 1719, 492, 1902),
             lambda R, G, B: (B > 38) & (B > G + 18) & (R > G + 8), 184),
}


def make_gems():
    src = Image.open(CONCEPT).convert("RGB")
    out = {}
    for name, (box, pred, dim) in GEMS.items():
        crop = src.crop(box)
        a = np.asarray(crop).astype(int)
        m = pred(a[:, :, 0], a[:, :, 1], a[:, :, 2])
        m = ndimage.binary_closing(m, np.ones((7, 7)))
        m = ndimage.binary_fill_holes(largest(m))
        m = ndimage.binary_fill_holes(ndimage.binary_closing(m, np.ones((5, 5))))
        # suavizar la silueta sin perder el bisel: gaussiana + umbral
        m = ndimage.gaussian_filter(m.astype(float), 1.4) > 0.46
        m = ndimage.binary_fill_holes(largest(m))
        piece = outlined(enhance(crop, color=1.06, bright=1.05,
                                 contrast=1.04, sharp=1.35),
                         smooth_mask(m, 0.9), px=2)
        out[name] = place(piece, 192, dim, shadow_alpha=100, shadow_blur=5)
    return out


# -------------------------------------------------------------------- props

def chroma_cut(cell):
    """Quita el magenta plano con alfa suave y despill del filo."""
    a = np.asarray(cell).astype(float)
    R, G, B = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    mag = np.minimum(R, B) - G                 # alto solo en el magenta
    alpha = np.clip((95 - mag) / 65, 0, 1)
    spill = np.clip(mag, 0, None) * (alpha > 0)
    a[:, :, 0] -= spill * 0.85
    a[:, :, 2] -= spill * 0.85
    img = Image.fromarray(np.dstack(
        [np.clip(a, 0, 255), alpha * 255]).astype(np.uint8))
    return img.crop(img.getchannel("A").point(lambda v: 255 if v > 24 else 0)
                    .getbbox())


def make_props():
    sheet = raw("3adf1f0a")                    # roca | raíces | corazón
    cells = [sheet.crop((i * 800, 0, (i + 1) * 800, 800)) for i in range(3)]
    rock, roots, heart = (chroma_cut(c) for c in cells)
    out = {
        # roca chunky que llena la celda; raíces casi a sangre del lienzo
        # (el código las pone a 1.08x celda) con el centro abierto para
        # que el color de la gema se siga leyendo; sin sombra propia en
        # las raíces: ensuciaría la gema de debajo.
        "rock": place(enhance(rock, color=1.05, bright=1.04), 224, 206,
                      shadow_alpha=110, shadow_blur=6),
        "roots": place(enhance(roots, color=1.06, bright=1.03), 224, 214,
                       shadow_alpha=0),
        "heart": place(enhance(heart, color=1.14, bright=1.02,
                               contrast=1.05), 384, 356,
                       shadow_alpha=95, shadow_blur=9),
    }
    out["_heart_hi"] = enhance(heart, color=1.14, bright=1.02, contrast=1.05)
    return out


# -------------------------------------------------------------------- panel

GOLD = (206, 164, 92)
GOLD_HI = (246, 216, 154)
GOLD_DK = (96, 72, 34)


def _diamond(d, x, y, r, fill, hi=True):
    d.polygon([(x, y - r), (x + r * 0.64, y), (x, y + r), (x - r * 0.64, y)],
              fill=fill)
    if hi:
        d.polygon([(x, y - r), (x, y), (x - r * 0.64, y)],
                  fill=tuple(min(255, c + 62) for c in fill[:3]) + (fill[3],))


def make_panel(w=628, h=818):
    """Marco redondeado de piedra oscura + oro como el concepto, interior
    azul marino callado. 628x818 = 2x el panel de combate (314x409); el
    código lo estira a tablero+28pt, así que el marco (~15pt) queda justo
    en el margen y no se mete bajo las celdas. Sin rejilla quemada: las
    celdas las dibuja el código y su paso cambia con el layout."""
    s = 2
    W, H = w * s, h * s
    rng = random.Random(3030)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    def rmask(box, rad):
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).rounded_rectangle(box, radius=rad, fill=255)
        return m

    outer = [2 * s, 2 * s, W - 2 * s, H - 2 * s]
    omask = rmask(outer, 36 * s)
    # piedra oscura cálida con luz de atardecer arriba
    stone = textured((W, H), (74, 62, 51), seed=11, amount=0.42, warm=1.0)
    yy = np.linspace(1.22, 0.72, H)[:, None, None]
    stone = Image.fromarray(np.clip(
        np.asarray(stone).astype(float) * yy, 0, 255).astype(np.uint8))
    img.paste(stone.convert("RGBA"), (0, 0), omask)
    d = ImageDraw.Draw(img)
    # juntas de bloques y motas de musgo en el marco
    for x in range(120, w - 60, 118):
        for y0 in (3, h - 31):
            d.line([x * s, y0 * s, (x + rng.randint(-5, 5)) * s, (y0 + 28) * s],
                   fill=(16, 12, 10, 190), width=3 * s)
    for y in range(130, h - 70, 128):
        for x0 in (3, w - 31):
            d.line([x0 * s, y * s, (x0 + 28) * s, (y + rng.randint(-5, 5)) * s],
                   fill=(16, 12, 10, 190), width=3 * s)

    inset = 30 * s
    inner = [inset, inset, W - inset, H - inset]
    imask = rmask(inner, 22 * s)
    # interior azul marino del concepto, losas grandes y calladas
    slab = textured((W, H), (36, 44, 70), seed=23, amount=0.20)
    yy = np.linspace(1.14, 0.82, H)[:, None, None]
    xx = (1 - 0.16 * np.abs(np.linspace(-1, 1, W))[None, :, None] ** 2)
    slab = Image.fromarray(np.clip(
        np.asarray(slab).astype(float) * yy * xx, 0, 255).astype(np.uint8))
    sd = ImageDraw.Draw(slab)
    for x in range(30 + 142, w - 30, 142):
        sd.line([x * s, 30 * s, x * s, (h - 30) * s], fill=(18, 22, 38), width=2 * s)
        sd.line([(x + 2) * s, 30 * s, (x + 2) * s, (h - 30) * s],
                fill=(52, 62, 92), width=s)
    for y in range(30 + 152, h - 30, 152):
        sd.line([30 * s, y * s, (w - 30) * s, y * s], fill=(18, 22, 38), width=2 * s)
        sd.line([30 * s, (y + 2) * s, (w - 30) * s, (y + 2) * s],
                fill=(52, 62, 92), width=s)
    for _ in range(500):
        x, y = rng.uniform(34, w - 34) * s, rng.uniform(34, h - 34) * s
        r = rng.uniform(0.7, 1.8) * s
        sd.ellipse([x - r, y - r, x + r, y + r],
                   fill=(120, 140, 190) if rng.random() < 0.4 else (14, 17, 30))
    img.paste(slab.convert("RGBA"), (0, 0), imask)
    # sombra interior suave (el tablero se hunde un pelo en la piedra)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(inner, radius=22 * s,
                                         outline=(2, 3, 8, 235), width=16 * s)
    sh = sh.filter(ImageFilter.GaussianBlur(8 * s))
    sh.putalpha(Image.composite(sh.getchannel("A"),
                                Image.new("L", (W, H), 0), imask))
    img.alpha_composite(sh)

    d = ImageDraw.Draw(img)
    # filetes de guanín: uno pegado al interior, otro en el filo de fuera
    d.rounded_rectangle([inset - 3 * s, inset - 3 * s, W - inset + 3 * s,
                         H - inset + 3 * s], radius=24 * s,
                        outline=GOLD_DK + (255,), width=5 * s)
    d.rounded_rectangle([inset - 3 * s, inset - 3 * s, W - inset + 3 * s,
                         H - inset + 3 * s], radius=24 * s,
                        outline=GOLD + (255,), width=3 * s)
    d.rounded_rectangle([7 * s, 7 * s, W - 7 * s, H - 7 * s], radius=32 * s,
                        outline=GOLD + (200,), width=2 * s)
    d.rounded_rectangle(outer, radius=36 * s, outline=(12, 9, 8, 255), width=4 * s)
    # luz en el filo superior, como el concepto
    hi = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hi)
    hd.rounded_rectangle([5 * s, 5 * s, W - 5 * s, H - 5 * s], radius=34 * s,
                         outline=(255, 226, 178, 190), width=3 * s)
    a = np.asarray(hi.getchannel("A")).astype(float)
    a *= np.linspace(1, 0, H)[:, None] ** 1.6
    hi.putalpha(Image.fromarray(a.astype(np.uint8)))
    img.alpha_composite(hi)
    d = ImageDraw.Draw(img)
    # rombos tallados originales con centro dorado en el marco
    def stud(x, y):
        _diamond(d, x * s, y * s, 8.5 * s, (24, 18, 14, 255), hi=False)
        _diamond(d, x * s, y * s, 5.2 * s, GOLD + (255,))
    for x in range(86, w - 70, 57):
        stud(x, 17); stud(x, h - 17)
    for y in range(86, h - 70, 57):
        stud(17, y); stud(w - 17, y)
    # esquinas: medallón de guanín con la gema de cada color
    inlay = [(196, 54, 34), (30, 140, 190), (46, 150, 62), (142, 66, 205)]
    for (cx, cy), c in zip([(30, 30), (w - 30, 30), (w - 30, h - 30),
                            (30, h - 30)], inlay):
        x, y, r = cx * s, cy * s, 19 * s
        d.ellipse([x - r, y - r + 3 * s, x + r, y + r + 3 * s], fill=(0, 0, 0, 160))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(150, 114, 58, 255),
                  outline=(52, 38, 16, 255), width=2 * s)
        d.ellipse([x - r * .82, y - r * .82, x + r * .82, y + r * .82],
                  fill=(216, 178, 104, 255))
        _diamond(d, x, y, r * 0.66, c + (255,))
        d.ellipse([x - r * .3, y - r * .44, x - r * .08, y - r * .22],
                  fill=(255, 255, 255, 235))
    for _ in range(150):                       # musgo discreto, más abajo
        edge = rng.random()
        if edge < 0.45:
            x, y = rng.uniform(6, w - 6), h - rng.uniform(4, 28)
        elif edge < 0.65:
            x, y = rng.uniform(6, w - 6), rng.uniform(4, 24)
        elif edge < 0.83:
            x, y = rng.uniform(4, 24), rng.uniform(6, h - 6)
        else:
            x, y = w - rng.uniform(4, 24), rng.uniform(6, h - 6)
        r = rng.uniform(2, 6.5) * s
        d.ellipse([x * s - r, y * s - r * .6, x * s + r, y * s + r * .6],
                  fill=rng.choice([(66, 98, 52), (88, 122, 66), (48, 78, 44)])
                  + (rng.randint(50, 125),))
    img.putalpha(Image.composite(img.getchannel("A"),
                                 Image.new("L", (W, H), 0), omask))
    return img.resize((w, h), Image.LANCZOS)


# ---------------------------------------------------------------- medallones

def medallion(art, accent, size=512):
    """Anillo fino y moderno de piedra oscura + oro: el animal manda
    (en la 0.2.0 el aro se comía un tercio del retrato)."""
    s = 2
    n = size * s
    c = n / 2
    r_out, r_in = n * 0.494, n * 0.432
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    sh = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([c - r_out, c - r_out, c + r_out, c + r_out],
                               fill=(4, 3, 8, 150))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7 * s)))
    art = enhance(art, color=1.07, bright=1.05, contrast=1.04, sharp=1.3) \
        .resize((n, n), Image.LANCZOS).convert("RGBA")
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    r = np.hypot(xx - c, yy - c)
    vig = 1 - 0.38 * np.clip((r / r_in - 0.72) / 0.28, 0, 1) ** 1.5
    a = np.asarray(art).astype(float)
    a[:, :, :3] *= vig[:, :, None]
    art = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    mask = Image.new("L", (n, n), 0)
    ImageDraw.Draw(mask).ellipse([c - r_in - 4 * s, c - r_in - 4 * s,
                                  c + r_in + 4 * s, c + r_in + 4 * s], fill=255)
    img.paste(art, (0, 0), mask)
    # aro de piedra con volumen y luz arriba
    stone = textured((n, n), (70, 59, 49), seed=31, amount=0.40, warm=1.0)
    t = np.clip((r - r_in) / (r_out - r_in), 0, 1)
    dome = 0.55 + 0.62 * np.sin(np.pi * t) ** 0.8
    light = 0.82 + 0.30 * np.cos(np.arctan2(yy - c, xx - c) + 2.2)
    rgb = np.asarray(stone).astype(float) * (dome * light)[:, :, None]
    alpha = np.clip((np.minimum(r - r_in, r_out - r) + 1.5) / 3, 0, 1) * 255
    img.alpha_composite(Image.fromarray(
        np.dstack([np.clip(rgb, 0, 255), alpha]).astype(np.uint8)))
    d = ImageDraw.Draw(img)
    for rr, col, wd in ((r_in + 2 * s, GOLD_DK + (255,), 6),
                        (r_in + 2 * s, GOLD + (255,), 3.6),
                        (r_in - 1 * s, GOLD_HI + (230,), 1.6),
                        (r_out - 3 * s, GOLD + (215,), 2.2),
                        (r_out, (12, 9, 8, 255), 3)):
        d.ellipse([c - rr, c - rr, c + rr, c + rr], outline=col,
                  width=max(1, int(wd * s)))
    r_mid = (r_in + r_out) / 2 + 2 * s
    for i in range(16):                        # rombos originales tallados
        ang = i * math.tau / 16 + math.tau / 32
        x, y = c + r_mid * math.cos(ang), c + r_mid * math.sin(ang)
        if i % 2 == 0:
            _diamond(d, x, y, 8 * s, (26, 20, 15, 255), hi=False)
            _diamond(d, x, y, 4.6 * s, accent + (255,))
        else:
            d.ellipse([x - 3 * s, y - 3 * s, x + 3 * s, y + 3 * s],
                      fill=GOLD_HI + (235,))
    # gema del acento abajo, en su engaste de guanín
    x, y, rr = c, c + r_mid, 20 * s
    d.ellipse([x - rr, y - rr + 3 * s, x + rr, y + rr + 3 * s], fill=(0, 0, 0, 170))
    d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(216, 178, 104, 255),
              outline=(52, 38, 16, 255), width=2 * s)
    _diamond(d, x, y, rr * 0.7, accent + (255,))
    d.ellipse([x - rr * .3, y - rr * .46, x - rr * .06, y - rr * .22],
              fill=(255, 255, 255, 240))
    return img.resize((size, size), Image.LANCZOS)


def make_enemies():
    sheet = raw("803328cc")                    # juey | guabá | culebrón
    accents = [(142, 66, 205), (46, 150, 120), (222, 168, 54)]
    out = {}
    for i, acc in enumerate(accents):
        cell = sheet.crop((i * 800 + 6, 6, (i + 1) * 800 - 6, 794))
        out[f"enemy{i + 1}"] = medallion(cell, acc)
    return out


# -------------------------------------------------------------------- fondos

BG = (780, 1688)


def _smooth(a, b, t):
    t = np.clip((t - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _shade(img, fn):
    a = np.asarray(img.convert("RGB")).astype(float)
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    return Image.fromarray(np.clip(
        a * fn(xx / w, yy / h)[:, :, None], 0, 255).astype(np.uint8))


def combat_shade(img, center=0.84):
    """Solo un respiro de sombra donde vive el tablero: la 0.2.0
    oscurecía a 0.68 y todo se veía fangoso; el panel ya es oscuro."""
    def fn(x, y):
        cx = 1 - _smooth(0.34, 0.58, np.abs(x - 0.5) * 2)
        band = _smooth(0.20, 0.38, y) * (1 - 0.3 * _smooth(0.92, 1.0, y))
        k = 1 - (1 - center) * cx * band
        dist = np.hypot((x - 0.5) * 1.25, (y - 0.46) * 0.78)
        return k * (1 - 0.20 * _smooth(0.50, 0.92, dist))
    return _shade(img, fn)


def split3(sheet):
    w = sheet.width // 3
    return [sheet.crop((i * w + 5, 0, (i + 1) * w - 5, sheet.height))
            .resize(BG, Image.LANCZOS) for i in range(3)]


def make_backgrounds():
    n1, n2, n3 = split3(raw("63f3bf76"))      # vereda | ceiba | cueva
    title, mapa, mina = split3(raw("82017535"))
    out = {
        "bg_n1": combat_shade(enhance(n1, sharp=1.15), 0.86),
        "bg_n2": combat_shade(enhance(n2, bright=1.06, sharp=1.15), 0.86),
        "bg_n3": combat_shade(enhance(n3, sharp=1.15), 0.88),
        "background": combat_shade(enhance(mina, bright=1.05, sharp=1.15), 0.88),
        # título: el código ya pone velo 0.30; solo calmar abajo para
        # los botones y un pelo el cielo donde va el corazón
        "bg_title": _shade(enhance(title, sharp=1.15), lambda x, y:
                           (0.90 + 0.10 * _smooth(0.02, 0.26, y))
                           * (1 - 0.30 * _smooth(0.74, 1.0, y))),
        # mapa: velo 0.26 en código; bajar un pelo el brillo de mediodía
        # para que los medallones y el texto dorado manden
        "bg_map": _shade(enhance(mapa, color=1.02, bright=0.94, sharp=1.15),
                         lambda x, y: (0.86 + 0.14 * _smooth(0.0, 0.18, y))
                         * (1 - 0.16 * _smooth(0.55, 0.95,
                                               np.hypot((x - .5) * 1.2,
                                                        (y - .5) * .72)))),
    }
    return out


# ---------------------------------------------------------------- spark/icono

def make_spark(n=128):
    """Destello de guanín de 4 puntas, aditivo en código (negro = nada,
    por eso el alfa sigue al brillo)."""
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    x, y = (xx - n / 2) / (n / 2), (yy - n / 2) / (n / 2)
    r = np.hypot(x, y)
    core = np.exp(-(r / 0.16) ** 2)
    spikes = (np.exp(-np.abs(y) / 0.045) * np.exp(-np.abs(x) / 0.42)
              + np.exp(-np.abs(x) / 0.045) * np.exp(-np.abs(y) / 0.42))
    diag = (np.exp(-np.abs(x - y) / 0.05) + np.exp(-np.abs(x + y) / 0.05)) \
        * np.exp(-r / 0.20) * 0.45
    glow = np.exp(-(r / 0.55) ** 2) * 0.35
    v = np.clip(core + spikes * 0.9 + diag + glow, 0, 1.6)
    rgb = np.dstack([255 * np.clip(v, 0, 1),
                     255 * np.clip(v * 0.86 + core * 0.2, 0, 1),
                     255 * np.clip(v * 0.55 + core * 0.45, 0, 1)])
    return Image.fromarray(np.dstack(
        [rgb, 255 * np.clip(v, 0, 1)]).astype(np.uint8))


def make_icon(heart_hi, mina, size=1024):
    """Corazón partido pulido, grande, sobre la cueva oscura con aro de
    guanín. Sin texto, sin transparencia, legible a 60pt."""
    bg = mina.crop((0, 180, 780, 960)).resize((size, size), Image.LANCZOS)
    bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(2))) \
        .enhance(0.86)
    img = bg.convert("RGBA")
    yy, xx = np.mgrid[0:size, 0:size].astype(float)
    r = np.hypot(xx - size / 2, yy - size * 0.52) / size
    halo = np.exp(-(r / 0.34) ** 2)
    a = np.asarray(img).astype(float)
    a[:, :, 0] += halo * 120; a[:, :, 1] += halo * 78; a[:, :, 2] += halo * 26
    a[:, :, :3] *= (1 - 0.42 * _smooth(0.42, 0.78, r))[:, :, None]
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    c, rr = size / 2, size * 0.455
    d.ellipse([c - rr, size * .52 - rr, c + rr, size * .52 + rr],
              outline=GOLD + (200,), width=7)
    d.ellipse([c - rr * .94, size * .52 - rr * .94, c + rr * .94,
               size * .52 + rr * .94], outline=GOLD + (80,), width=3)
    for i in range(24):
        ang = i * math.tau / 24
        x = c + rr * 0.97 * math.cos(ang)
        y = size * 0.52 + rr * 0.97 * math.sin(ang)
        _diamond(d, x, y, 15 if i % 2 == 0 else 7, GOLD_HI + (170,), hi=False)
    heart = place(heart_hi, size, int(size * 0.73), shadow_alpha=150,
                  shadow_blur=16)
    img.alpha_composite(heart, (0, int(size * 0.02)))
    return img.convert("RGB")


# ------------------------------------------------------------------- guardado

TARGETS = {}   # nombre de archivo -> (ruta en el repo, ruta local)


def save_png(img, path, colors=None):
    if colors:
        alpha = img.getchannel("A") if img.mode == "RGBA" else None
        img = img.convert("RGB").quantize(colors=colors, dither=Image.NONE) \
            .convert("RGB")
        if alpha is not None:
            img = img.convert("RGBA")
            img.putalpha(alpha)
    img.save(path, optimize=True)


def emit(name, img, kind="png", colors=None, quality=80):
    if name == "icon-1024":
        rel = "ProyectoGravedad/Assets.xcassets/AppIcon.appiconset/icon-1024.png"
        local = XC / "AppIcon.appiconset" / "icon-1024.png"
        fname = "icon-1024.png"
    else:
        fname = f"{name}.{kind}"
        rel = f"ProyectoGravedad/Assets.xcassets/{name}.imageset/{fname}"
        local = XC / f"{name}.imageset" / fname
    local.parent.mkdir(parents=True, exist_ok=True)
    if kind == "jpg":
        img.convert("RGB").save(local, quality=quality, optimize=True,
                                progressive=True)
    else:
        save_png(img, local, colors)
    data = local.read_bytes()
    (B64 / f"{fname}.b64").write_text(
        rel + "\n" + base64.encodebytes(data).decode())
    TARGETS[fname] = (rel, local, len(data), img.size)
    return local


# -------------------------------------------------------------------- previews

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(n, bold=True):
    return ImageFont.truetype(FB if bold else FR, n)


def text(d, xy, s, n=30, fill=(250, 238, 214, 255), bold=True, anchor="mm"):
    d.text((xy[0] + 2, xy[1] + 3), s, font=font(n, bold),
           fill=(0, 0, 0, 200), anchor=anchor)
    d.text(xy, s, font=font(n, bold), fill=fill, anchor=anchor)


def bar(img, x, y, w, h, frac, color):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x - 3, y - 3, x + w + 3, y + h + 3], radius=h // 2 + 3,
                        fill=(10, 9, 14, 225), outline=GOLD + (220,), width=3)
    if frac > 0:
        d.rounded_rectangle([x, y, x + max(h, w * frac), y + h], radius=h // 2,
                            fill=color + (255,))
        d.rounded_rectangle([x + 3, y + 3, x + max(h, w * frac) - 3, y + h * 0.42],
                            radius=h // 4, fill=(255, 255, 255, 90))


def card(img, box):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box, radius=36, fill=(14, 13, 28, 218),
                        outline=GOLD + (200,), width=3)


def grid(rng, cols, rows):
    g = [[None] * cols for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            opts = list(range(5)); rng.shuffle(opts)
            for v in opts:
                if c >= 2 and g[r][c - 1] == g[r][c - 2] == v:
                    continue
                if r >= 2 and g[r - 1][c] == g[r - 2][c] == v:
                    continue
                g[r][c] = v; break
    return g


def draw_board(img, A, cx, cy, cell, cols, rows, lateral=False, seed=11):
    """Tablero al tamaño real (2x): panel + celdas como las dibuja el
    código (negro 0.38, borde blanco 0.07) + gemas a 0.96 de celda."""
    panel = A["panel"]
    pw, ph = cols * cell + 56, rows * cell + 56
    if lateral:
        panel = panel.rotate(90, expand=True)
    img.alpha_composite(panel.resize((round(pw), round(ph)), Image.LANCZOS),
                        (round(cx - pw / 2), round(cy - ph / 2)))
    bx, by = cx - cols * cell / 2, cy - rows * cell / 2
    cells = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(cells)
    for r in range(rows):
        for c in range(cols):
            x, y = bx + c * cell, by + r * cell
            d.rounded_rectangle([x + 5, y + 5, x + cell - 5, y + cell - 5],
                                radius=18, fill=(0, 0, 0, 97),
                                outline=(255, 255, 255, 18), width=2)
    img.alpha_composite(cells)
    rng = random.Random(seed)
    g = grid(rng, cols, rows)
    rock_at = (2, cols - 2)
    roots_at = (rows - 3, 1)
    sz = round(cell * 0.96)
    for r in range(rows):
        for c in range(cols):
            x = round(bx + c * cell + (cell - sz) / 2)
            y = round(by + r * cell + (cell - sz) / 2)
            if (r, c) == rock_at:
                img.alpha_composite(A["rock"].resize((sz, sz), Image.LANCZOS), (x, y))
                continue
            img.alpha_composite(A[f"gem{g[r][c]}"].resize((sz, sz), Image.LANCZOS),
                                (x, y))
            if (r, c) == roots_at:
                rz = round(cell * 1.08)
                img.alpha_composite(A["roots"].resize((rz, rz), Image.LANCZOS),
                                    (round(bx + c * cell + (cell - rz) / 2),
                                     round(by + r * cell + (cell - rz) / 2)))


def power(img, A, x, y, icon, label, frac, color, r=76):
    d = ImageDraw.Draw(img)
    d.ellipse([x - r, y - r, x + r, y + r], fill=(14, 13, 28, 228),
              outline=GOLD + (235,), width=5)
    d.ellipse([x - r + 9, y - r + 9, x + r - 9, y + r - 9],
              outline=GOLD + (90,), width=2)
    sz = round(r * 1.35)
    img.alpha_composite(A[icon].resize((sz, sz), Image.LANCZOS),
                        (x - sz // 2, y - sz // 2 - 8))
    text(ImageDraw.Draw(img), (x, y + r + 26), label, 25)
    bar(img, x - 64, y + r + 48, 128, 12, frac, color)


def preview_vertical(A):
    img = A["bg_n1"].convert("RGBA").copy()          # 780x1688 = 2x iPhone
    cell = 95.4                                      # 47.7pt
    card(img, [36, 64, 744, 372])
    img.alpha_composite(A["enemy1"].resize((284, 284), Image.LANCZOS), (52, 76))
    d = ImageDraw.Draw(img)
    text(d, (532, 128), "Juey Enredado", 40, GOLD_HI + (255,))
    text(d, (532, 176), "La Vereda Mojada", 26, (220, 214, 196, 255), bold=False)
    bar(img, 372, 212, 330, 30, 0.68, (214, 62, 46))
    text(ImageDraw.Draw(img), (537, 227), "102 / 150", 26)
    bar(img, 372, 278, 330, 16, 0.45, (240, 190, 80))
    text(ImageDraw.Draw(img), (532, 332), "ataca en 7 s · rocas", 25,
         (220, 214, 196, 255), bold=False)
    draw_board(img, A, 390, 844, cell, 6, 8, seed=11)
    bar(img, 90, 1300, 390, 26, 0.82, (70, 190, 96))
    bar(img, 500, 1300, 190, 26, 0.55, (50, 160, 210))
    d = ImageDraw.Draw(img)
    text(d, (285, 1313), "82", 24)
    text(d, (595, 1313), "22", 24)
    for x, s in ((92, "↺"), (688, "↻")):
        d.ellipse([x - 46, 1436 - 46, x + 46, 1436 + 46],
                  fill=(14, 13, 28, 228), outline=GOLD + (220,), width=4)
        text(d, (x, 1432), s, 52, GOLD_HI + (255,))
    power(img, A, 284, 1436, "heart", "CORAZÓN 6/9", 0.66, (255, 200, 70))
    power(img, A, 496, 1436, "gem4", "GRAVEDAD 5/8", 0.62, (170, 100, 240))
    return img.convert("RGB")


def preview_lateral(A):
    # El fondo va clavado al aparato en el código actual: de lado se ve
    # girado. La previa lo muestra así, sin maquillaje.
    bg = A["bg_n2"].rotate(90, expand=True)          # 1688x780
    img = bg.convert("RGBA").copy()
    cell = 95.4
    card(img, [30, 70, 392, 710])
    img.alpha_composite(A["enemy2"].resize((300, 300), Image.LANCZOS), (61, 92))
    d = ImageDraw.Draw(img)
    text(d, (211, 438), "Guabá de", 36, GOLD_HI + (255,))
    text(d, (211, 482), "las Raíces", 36, GOLD_HI + (255,))
    bar(img, 66, 524, 290, 28, 0.74, (214, 62, 46))
    text(ImageDraw.Draw(img), (211, 538), "148 / 200", 24)
    bar(img, 66, 584, 290, 15, 0.35, (240, 190, 80))
    text(ImageDraw.Draw(img), (211, 640), "ataca en 8 s · raíces", 24,
         (220, 214, 196, 255), bold=False)
    draw_board(img, A, 844, 390, cell, 8, 6, lateral=True, seed=23)
    bar(img, 1330, 92, 300, 26, 0.9, (70, 190, 96))
    bar(img, 1330, 138, 300, 20, 0.4, (50, 160, 210))
    power(img, A, 1406, 300, "heart", "CORAZÓN", 0.66, (255, 200, 70), r=70)
    power(img, A, 1578, 300, "gem4", "GRAVEDAD", 0.62, (170, 100, 240), r=70)
    d = ImageDraw.Draw(img)
    for x, s in ((1406, "↺"), (1578, "↻")):
        d.ellipse([x - 44, 590 - 44, x + 44, 590 + 44],
                  fill=(14, 13, 28, 228), outline=GOLD + (220,), width=4)
        text(d, (x, 586), s, 50, GOLD_HI + (255,))
    return img.convert("RGB")


def preview_assets(A):
    img = Image.new("RGB", (1560, 1180), (26, 30, 50))
    d = ImageDraw.Draw(img)
    items = ["gem0", "gem1", "gem2", "gem3", "gem4", "rock", "roots",
             "heart", "spark", "enemy1", "enemy2", "enemy3"]
    for i, n in enumerate(items):
        x, y = (i % 6) * 260, (i // 6) * 300
        t = A[n].copy(); t.thumbnail((240, 240))
        img.paste(t, (x + (260 - t.width) // 2, y + 34), t)
        # raíces también sobre una gema, que es como se juegan
        if n == "roots":
            g = A["gem4"].resize((190, 190), Image.LANCZOS)
            img.paste(g, (x + 35, y + 58), g)
            r = A["roots"].resize((214, 214), Image.LANCZOS)
            img.paste(r, (x + 23, y + 46), r)
        text(d, (x + 130, y + 16), n, 24)
    bgs = ["bg_title", "bg_map", "bg_n1", "bg_n2", "bg_n3", "background"]
    for i, n in enumerate(bgs):
        t = A[n].resize((240, 520), Image.LANCZOS)
        img.paste(t, (i * 260 + 10, 640))
        text(ImageDraw.Draw(img), (i * 260 + 130, 618), n, 24)
    return img


def main():
    A = {}
    A.update(make_gems())
    props = make_props()
    heart_hi = props.pop("_heart_hi")
    A.update(props)
    A["panel"] = make_panel()
    A.update(make_enemies())
    A.update(make_backgrounds())
    A["spark"] = make_spark()
    A["icon-1024"] = make_icon(heart_hi, A["background"])

    for n in ("gem0", "gem1", "gem2", "gem3", "gem4", "rock", "roots",
              "heart", "spark"):
        emit(n, A[n], colors=256)
    emit("panel", A["panel"], colors=256)
    for n in ("enemy1", "enemy2", "enemy3"):
        emit(n, A[n], colors=256)
    for n in ("bg_title", "bg_map", "bg_n1", "bg_n2", "bg_n3", "background"):
        emit(n, A[n], kind="jpg", quality=80)
    emit("icon-1024", A["icon-1024"], colors=256)

    preview_vertical(A).save(ROOT / "preview-030-vertical.png")
    preview_lateral(A).save(ROOT / "preview-030-lateral.png")
    preview_assets(A).save(ROOT / "preview-030-assets.png")

    total = 0
    for fname, (rel, local, size, dims) in sorted(TARGETS.items()):
        # decode simulado: el .b64 tiene que volver byte a byte
        head, _, rest = (B64 / f"{fname}.b64").read_text().partition("\n")
        assert head.strip() == rel, (fname, head)
        data = base64.b64decode("".join(rest.split()), validate=True)
        assert hashlib.sha256(data).hexdigest() == \
            hashlib.sha256(local.read_bytes()).hexdigest(), fname
        total += size
        print(f"{fname:16} {dims[0]}x{dims[1]:<6} {size:>8,} bytes  sha256 ok")
    print(f"TOTAL imágenes 0.3.0: {total:,} bytes ({total / 1e6:.2f} MB)")
    print("Ahora: python3 tools/make_assets_b64.py")


if __name__ == "__main__":
    main()
