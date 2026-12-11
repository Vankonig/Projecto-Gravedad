#!/usr/bin/env python3
"""
Boriken: El Corazon Roto (beta 0.2.0) - arte y sonido finales, estilo B
(piedra tallada a mano, patrones originales que brillan desde adentro,
conchitas incrustadas, guanin martillado). Vankonig Studios.

Fuentes, todas nuestras:
  - concepts/ : hoja de gemas B + corazon de cuarzo (la que escogio
    William), hoja de enemigos (juey / guaba / culebron) y mapa de la
    bajada. Las gemas se recortan con siluetas geometricas ajustadas a
    mano al pixel (la segmentacion por color se comia los biseles
    oscuros); los enemigos van en medallones circulares con marco de
    piedra tallada, porque un recorte transparente de esa escena
    pintada saldria sucio.
  - concepts/beta-raw/ : fondos verticales limpios generados para la
    beta (titulo, N1 vereda, N2 ceiba, N3 cueva), sin UI ni texto.
  - Procedural aqui mismo: marco de medallon, raices (overlay), panel
    de piedra tallada, icono compuesto y TODOS los sonidos nuevos
    (sintesis con los mismos helpers de tools/generate_assets.py).

Patrones geometricos originales inventados; ningun simbolo sagrado ni
arqueologico real copiado. No se matan animales: se liberan.

Uso:  python3 tools/boriken_beta_assets.py
Genera los binarios en su sitio real + AssetsBase64/*.b64 de cada uno
(1a linea = ruta destino) y la vista previa de combate. Despues hay
que correr tools/make_assets_b64.py para regenerar assets-b64/.
"""
import base64
import hashlib
import json
import math
import random
import struct
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import (Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont)
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import generate_assets as ga          # helpers de dibujo y sintesis ya probados

APP = ROOT / "ProyectoGravedad"
XC = APP / "Assets.xcassets"
SOUNDS = APP / "Sounds"
B64 = ROOT / "AssetsBase64"
CON = ROOT / "concepts"

GEM_SHEET = CON / ("media-generation-mobile-match-3-game-gem-art-st-0-"
                   "7d4ebb7a-7337-4feb-98e4-34ee59db9b43.webp")
ENEMY_SHEET = CON / ("media-generation-original-fantasy-mobile-rpg-en-0-"
                     "8543392f-5f06-4bad-b0bf-c2b84cce7ef5.webp")
MAP_SRC = CON / ("media-generation-vertical-iphone-game-world-map-0-"
                 "2db18ab7-c321-40c0-be02-05d434caf9fd.webp")
RAW = CON / "beta-raw"
BG_RAW = {
    "bg_n1": "aa212cdf", "bg_n2": "87587b37",
    "bg_n3": "c8992923", "bg_title": "0608888f",
}

BINARIES = []       # rutas absolutas de todo binario nuevo/cambiado


def raw_path(tag):
    hits = list(RAW.glob(f"*{tag}*.webp"))
    assert len(hits) == 1, (tag, hits)
    return hits[0]


# ------------------------------------------------------------------ siluetas

def rounded_poly(pts, r, size, ss=3):
    m = Image.new("L", (size[0] * ss, size[1] * ss), 0)
    out, n = [], len(pts)
    for i in range(n):
        p = np.array(pts[i], float)
        a = np.array(pts[i - 1], float)
        b = np.array(pts[(i + 1) % n], float)
        ri = r[i] if isinstance(r, (list, tuple)) else r
        u = (a - p) / np.linalg.norm(a - p)
        v = (b - p) / np.linalg.norm(b - p)
        p1, p2 = p + u * ri, p + v * ri
        for t in np.linspace(0, 1, 16):
            q = (1 - t) ** 2 * p1 + 2 * (1 - t) * t * p + t ** 2 * p2
            out.append(tuple(q * ss))
    ImageDraw.Draw(m).polygon(out, fill=255)
    return m.resize(size, Image.LANCZOS)


def bezier(p0, p1, p2, p3, n=70):
    pts = []
    for t in np.linspace(0, 1, n):
        q = ((1 - t) ** 3 * np.array(p0, float)
             + 3 * (1 - t) ** 2 * t * np.array(p1, float)
             + 3 * (1 - t) * t ** 2 * np.array(p2, float)
             + t ** 3 * np.array(p3, float))
        pts.append(tuple(q))
    return pts


def poly_mask(pts, size, ss=3):
    m = Image.new("L", (size[0] * ss, size[1] * ss), 0)
    ImageDraw.Draw(m).polygon([(x * ss, y * ss) for x, y in pts], fill=255)
    return m.resize(size, Image.LANCZOS)


def gem_masks(size):
    """Siluetas ajustadas a mano sobre la hoja B (1824x1024), verificadas
    con overlay: quedan 1-3 px POR DENTRO del borde pintado, asi no
    entra ni un pixel del muro (cero halo) y el bisel oscuro se conserva."""
    s = {}
    s["gem0"] = rounded_poly([(244, 241), (424, 241), (493, 371),
                              (424, 501), (244, 501), (175, 371)], 16, size)
    pts = (bezier((632, 219), (688, 275), (747, 340), (746, 416))
           + bezier((746, 416), (745, 478), (696, 518), (632, 518))
           + bezier((632, 518), (568, 518), (519, 478), (518, 416))
           + bezier((518, 416), (517, 340), (576, 275), (632, 219)))
    s["gem1"] = poly_mask(pts, size)
    m = Image.new("L", (size[0] * 3, size[1] * 3), 0)
    ImageDraw.Draw(m).rounded_rectangle(
        [795 * 3, 239 * 3, 1045 * 3, 501 * 3], radius=38 * 3, fill=255)
    s["gem2"] = m.resize(size, Image.LANCZOS)
    s["gem3"] = rounded_poly([(1232, 208), (1398, 506), (1066, 506)],
                             [62, 32, 32], size)
    s["gem4"] = rounded_poly([(1522, 212), (1643, 383), (1522, 553),
                              (1401, 383)], [18, 20, 16, 20], size)
    pts = (bezier((916, 612), (880, 568), (835, 562), (795, 580))
           + bezier((795, 580), (745, 602), (728, 665), (748, 725))
           + bezier((748, 725), (772, 798), (858, 850), (916, 882))
           + bezier((916, 882), (974, 850), (1060, 798), (1084, 725))
           + bezier((1084, 725), (1104, 665), (1087, 602), (1037, 580))
           + bezier((1037, 580), (997, 562), (952, 568), (916, 612)))
    s["heart"] = poly_mask(pts, size)
    return s


def enhance(img, color=1.13, bright=1.07, contrast=1.05, sharp=1.35):
    img = ImageEnhance.Color(img).enhance(color)
    img = ImageEnhance.Brightness(img).enhance(bright)
    img = ImageEnhance.Contrast(img).enhance(contrast)
    return ImageEnhance.Sharpness(img).enhance(sharp)


def cutout(src, mask, outline_px=4, outline=(16, 11, 9), pad=10):
    """Recorte RGBA con filo oscuro de piedra (dilatacion de la silueta):
    separa la pieza de cualquier fondo y mata el ultimo resto de halo."""
    m = np.asarray(mask) > 128
    dil = ndimage.binary_dilation(m, np.ones((3, 3)), iterations=outline_px)
    dil_img = Image.fromarray((dil * 255).astype(np.uint8)) \
        .filter(ImageFilter.GaussianBlur(1.2))
    layer = Image.new("RGBA", src.size, outline + (255,))
    layer.putalpha(dil_img)
    piece = src.convert("RGBA")
    piece.putalpha(mask)
    layer.alpha_composite(piece)
    ys, xs = np.where(dil)
    box = (max(0, xs.min() - pad), max(0, ys.min() - pad),
           min(src.width, xs.max() + pad), min(src.height, ys.max() + pad))
    return layer.crop(box)


def place_on_canvas(piece, canvas, max_dim, shadow_alpha=135, shadow_dy=5,
                    shadow_blur=7, cy_off=0):
    """Centra la pieza (max_dim en su lado mayor) con sombra suave."""
    k = max_dim / max(piece.size)
    p = piece.resize((round(piece.width * k), round(piece.height * k)),
                     Image.LANCZOS)
    img = Image.new("RGBA", (canvas, canvas), (0, 0, 0, 0))
    x = (canvas - p.width) // 2
    y = (canvas - p.height) // 2 + cy_off
    sh = Image.new("RGBA", p.size, (4, 3, 8, 255))
    sh.putalpha(p.getchannel("A").point(lambda v: v * shadow_alpha // 255))
    sh = sh.filter(ImageFilter.GaussianBlur(shadow_blur))
    img.alpha_composite(sh, (x, y + shadow_dy))
    img.alpha_composite(p, (x, y))
    return img


def make_gems():
    src = Image.open(GEM_SHEET).convert("RGB")
    masks = gem_masks(src.size)
    # lado mayor por gema: areas visuales parejas en celda (el cuadrado
    # un poco menor, el rombo y la gota altos para leerse a ~50 pt)
    dims = {"gem0": 232, "gem1": 238, "gem2": 222, "gem3": 240, "gem4": 242}
    out = {}
    for name, dim in dims.items():
        piece = cutout(enhance(src), masks[name])
        out[name] = place_on_canvas(piece, 256, dim)
    heart_piece = cutout(enhance(src, color=1.06, bright=1.04, contrast=1.03,
                                 sharp=1.25),
                         masks["heart"], outline_px=3, outline=(46, 30, 14))
    out["heart"] = place_on_canvas(heart_piece, 512, 468, shadow_alpha=110,
                                   shadow_dy=8, shadow_blur=12)
    out["_heart_piece"] = heart_piece
    return out


# ---------------------------------------------------------------------- roca

def make_rock():
    """La roca de rio que el juey levanta en la hoja de enemigos: marron
    contra niebla turquesa, segmenta limpia. Se le devuelve detalle
    (facetas, grietas, musgo, luz de canto) al subirla a celda."""
    src = Image.open(ENEMY_SHEET).convert("RGB")
    box = (410, 246, 566, 406)
    crop = src.crop(box)
    a = np.asarray(crop).astype(int)
    R, G, B = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    # "no turquesa", no por brillo: asi la panza en sombra de la roca
    # no se pierde contra la niebla del rio
    m = (G - R < 14) & (B - R < 18)
    m = ndimage.binary_closing(m, np.ones((5, 5)))
    lab, k = ndimage.label(m)
    m = ndimage.binary_fill_holes(lab == lab[70, 75])   # el centro de la roca
    m = ndimage.gaussian_filter(m.astype(float), 1.8) > 0.52
    lab, k = ndimage.label(m)
    sizes = ndimage.sum(m, lab, range(1, k + 1))
    m = ndimage.binary_fill_holes(lab == int(np.argmax(sizes)) + 1)
    mask = Image.fromarray((m * 255).astype(np.uint8)) \
        .filter(ImageFilter.GaussianBlur(0.8))
    ss = 4                                     # trabajar en grande
    crop = crop.point(lambda v: int(255 * (v / 255) ** 0.82))  # levantar sombra
    big = enhance(crop, color=1.06, bright=1.08, contrast=1.08, sharp=1.6) \
        .resize((crop.width * ss, crop.height * ss), Image.LANCZOS)
    bmask = mask.resize(big.size, Image.LANCZOS)
    rng = random.Random(31337)
    tex = Image.new("RGBA", big.size, (0, 0, 0, 0))
    d = ga.draw(tex)
    W, H = big.size
    for _ in range(240):                       # facetas de piedra mojada
        cx, cy = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(10, 62)
        n = rng.randint(4, 6)
        a0 = rng.uniform(0, math.tau)
        pts = [(cx + r * rng.uniform(0.5, 1.1) * math.cos(a0 + i * math.tau / n),
                cy + r * rng.uniform(0.4, 0.95) * math.sin(a0 + i * math.tau / n))
               for i in range(n)]
        if rng.random() < 0.5:
            d.polygon(pts, fill=(232, 214, 182, rng.randint(10, 34)))
        else:
            d.polygon(pts, fill=(10, 7, 5, rng.randint(14, 42)))
        d.line(pts + [pts[0]], fill=(12, 8, 5, 34), width=2)
    for _ in range(5):                         # grietas cortas
        x, y = rng.uniform(0.15, 0.85) * W, rng.uniform(0.12, 0.85) * H
        pts, ang = [(x, y)], rng.uniform(0, math.tau)
        for _ in range(rng.randint(3, 6)):
            ang += rng.uniform(-0.9, 0.9)
            x += rng.uniform(10, 30) * math.cos(ang)
            y += rng.uniform(10, 30) * math.sin(ang)
            pts.append((x, y))
        d.line(pts, fill=(8, 5, 3, 105), width=3, joint="curve")
        d.line([(p[0], p[1] + 3) for p in pts], fill=(240, 224, 196, 60),
               width=2, joint="curve")
    for _ in range(260):                       # musgo en motitas, arriba
        x = rng.uniform(0.08, 0.92) * W
        y = rng.uniform(0.04, 0.55) * H
        r = rng.uniform(1.6, 5.5)
        c = rng.choice([(64, 96, 44), (84, 120, 56), (46, 74, 38)])
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6],
                  fill=c + (rng.randint(40, 105),))
    for _ in range(500):                       # grano y brillo de agua
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(1, 3.2)
        d.ellipse([x - r, y - r, x + r, y + r],
                  fill=(255, 246, 226, rng.randint(20, 90))
                  if rng.random() < 0.55 else (0, 0, 0, rng.randint(30, 90)))
    tex.putalpha(Image.composite(tex.getchannel("A"),
                                 Image.new("L", big.size, 0), bmask))
    big = big.convert("RGBA")
    big.alpha_composite(tex)
    # luz turquesa en el canto superior izquierdo, como en la escena
    mm = np.asarray(bmask) > 128
    edge = mm & ~ndimage.binary_erosion(mm, np.ones((3, 3)), iterations=3)
    yy, xx = np.mgrid[0:H, 0:W]
    lit = edge & ((xx / W + yy / H) < 1.05)
    rim = np.zeros((H, W, 4), np.uint8)
    rim[lit] = (168, 232, 226, 165)
    big.alpha_composite(Image.fromarray(rim).filter(ImageFilter.GaussianBlur(2)))
    piece = cutout(big.convert("RGB"), bmask, outline_px=7,
                   outline=(14, 10, 8), pad=16)
    return place_on_canvas(piece, 256, 246, shadow_alpha=150, shadow_dy=6)


# -------------------------------------------------------------------- raices

def _tapered(img, pts, r0, r1, colors, s):
    """Trazo ahusado con filo oscuro, cuerpo y luz: una raiz con volumen."""
    d = ga.draw(img)
    dense = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        k = max(1, int(math.hypot(x1 - x0, y1 - y0) / 1.4))
        dense += [(x0 + (x1 - x0) * i / k, y0 + (y1 - y0) * i / k)
                  for i in range(k)]
    pts = dense + [pts[-1]]
    n = len(pts)
    for layer, (grow, off, col) in enumerate(colors):
        for i, (x, y) in enumerate(pts):
            t = i / (n - 1)
            belly = 0.72 + 0.28 * math.sin(math.pi * min(1.0, t * 1.06))
            r = max(1.2, (r0 + (r1 - r0) * t) * belly * grow) * s
            cx, cy = x * s + off[0] * r, y * s + off[1] * r
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)


def _leaf(img, x, y, ang, size, s, rng):
    leaf = Image.new("RGBA", (int(size * 2.4 * s), int(size * 1.2 * s)),
                     (0, 0, 0, 0))
    d = ga.draw(leaf)
    w, h = leaf.size
    base = rng.choice([(38, 74, 40), (48, 92, 46), (30, 64, 36)])
    pts = (bezier((2, h / 2), (w * 0.30, 0), (w * 0.72, h * 0.04), (w - 2, h / 2), 30)
           + bezier((w - 2, h / 2), (w * 0.72, h * 0.96), (w * 0.30, h), (2, h / 2), 30))
    d.polygon(pts, fill=(18, 30, 18, 255))
    inner = [(w / 2 + (px - w / 2) * 0.92, h / 2 + (py - h / 2) * 0.82)
             for px, py in pts]
    d.polygon(inner, fill=base + (255,))
    d.polygon([(px, min(py, h / 2)) for px, py in inner[:len(inner) // 2]]
              + [(w - 4, h / 2), (4, h / 2)],
              fill=ga.mix(base, (190, 230, 170), 0.35) + (200,))
    d.line([4, h / 2, w - 4, h / 2], fill=(24, 44, 24, 220),
           width=max(1, int(1.6 * s)))
    leaf = leaf.rotate(ang, resample=Image.BILINEAR, expand=True)
    img.alpha_composite(leaf, (int(x * s - leaf.width / 2),
                               int(y * s - leaf.height / 2)))


def make_roots():
    """Overlay transparente: la gema se sigue viendo debajo. Raices gruesas
    enmarcando la celda, una enredadera fina cruzando, zarcillos y hojas."""
    s = 3
    img = Image.new("RGBA", (256 * s, 256 * s), (0, 0, 0, 0))
    rng = random.Random(2026)
    bark = [(1.28, (0, 0.10), (20, 14, 10, 255)),          # filo/sombra
            (1.00, (0, 0), (74, 56, 40, 255)),             # corteza
            (0.72, (-0.16, -0.20), (102, 82, 58, 255)),    # cara a la luz
            (0.38, (-0.30, -0.38), (146, 120, 88, 235))]   # hilo de luz
    vine = [(1.30, (0, 0.10), (16, 20, 12, 255)),
            (1.00, (0, 0), (56, 72, 42, 255)),
            (0.66, (-0.16, -0.22), (92, 116, 64, 255)),
            (0.34, (-0.30, -0.40), (150, 178, 112, 230))]
    paths = [
        # (puntos, r0, r1, paleta) eses grandes y asimetricas, nada de
        # verja: las raices agarran la celda y los dedos apuntan adentro
        (bezier((26, -14), (88, 44), (2, 118), (52, 188), 60)
         + bezier((52, 188), (82, 232), (30, 252), (44, 274), 26), 13, 9, bark),
        (bezier((-14, 84), (58, 6), (150, 88), (216, 22), 60)
         + bezier((216, 22), (252, 2), (262, 30), (274, 62), 24), 12, 8, bark),
        (bezier((228, -14), (176, 66), (262, 138), (212, 212), 60)
         + bezier((212, 212), (188, 248), (226, 258), (218, 274), 24), 12, 8, bark),
        (bezier((-14, 212), (66, 274), (150, 188), (224, 248), 60)
         + bezier((224, 248), (252, 268), (264, 240), (274, 218), 22), 12, 8, bark),
        (bezier((-10, 168), (76, 128), (158, 182), (268, 104), 80), 6.5, 4.5, vine),
        (bezier((150, -10), (112, 62), (186, 84), (168, 150), 54), 5.5, 2.4, vine),
        (bezier((78, 268), (112, 206), (58, 176), (86, 112), 54), 5.5, 2.4, vine),
        # dedos de raiz que se cierran sobre la gema
        (bezier((34, 44), (84, 62), (86, 104), (122, 118), 44), 8.5, 2.0, bark),
        (bezier((226, 216), (178, 198), (176, 156), (140, 142), 44), 8.5, 2.0, bark),
        (bezier((220, 52), (188, 88), (196, 120), (168, 138), 40), 7, 1.8, bark),
        (bezier((42, 220), (76, 188), (66, 152), (96, 132), 40), 7, 1.8, bark),
    ]
    # sombra que las raices tiran sobre la gema
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    for pts, r0, r1, _ in paths:
        _tapered(shadow, [(x + 3, y + 5) for x, y in pts], r0, r1,
                 [(1.05, (0, 0), (6, 8, 6, 150))], s)
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(3 * s)))
    for pts, r0, r1, pal in paths:
        _tapered(img, pts, r0, r1, pal, s)
    d = ga.draw(img)
    for pts, r0, r1, _ in paths[:4] + paths[7:]:  # estrias de la corteza
        for i in range(4, len(pts) - 4, 5):
            if rng.random() < 0.35:
                continue
            x, y = pts[i]
            x2, y2 = pts[i + 2]
            ang = math.atan2(y2 - y, x2 - x) + math.pi / 2
            r = (r0 + (r1 - r0) * i / len(pts)) * rng.uniform(0.35, 0.8)
            d.line([(x - r * math.cos(ang)) * s, (y - r * math.sin(ang)) * s,
                    (x + r * math.cos(ang)) * s, (y + r * math.sin(ang)) * s],
                   fill=(34, 24, 16, rng.randint(36, 86)), width=int(1.4 * s))
    # zarcillos en espiral
    for cx, cy, r_max, a0, spin in ((66, 66, 26, 2.6, 1), (196, 196, 24, -0.6, -1),
                                    (206, 62, 19, 3.4, -1), (56, 202, 18, 0.4, 1)):
        pts = []
        for i in range(60):
            t = i / 59
            r = r_max * (1 - t * 0.82)
            a = a0 + spin * t * math.tau * 1.7
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        _tapered(img, pts, 3.2, 1.1, vine, s)
    for _ in range(120):                      # musgo sobre las raices
        pts, r0, r1, _ = rng.choice(paths[:4] + paths[7:])
        x, y = rng.choice(pts)
        x += rng.uniform(-6, 6); y += rng.uniform(-7, 2)
        r = rng.uniform(2, 6) * s
        d.ellipse([x * s - r, y * s - r * 0.6, x * s + r, y * s + r * 0.6],
                  fill=rng.choice([(70, 104, 52), (92, 128, 66), (52, 84, 44)])
                  + (rng.randint(90, 180),))
    leaves = [(52, 34, -30), (118, 58, 18), (196, 36, -52), (232, 96, 64),
              (28, 118, 96), (44, 196, 140), (112, 226, 168), (204, 228, -140),
              (238, 168, 118), (150, 132, -18), (84, 150, 152), (170, 84, 40),
              (76, 88, -96), (226, 40, 8)]
    for x, y, ang in leaves:
        _leaf(img, x, y, ang + rng.uniform(-12, 12), rng.uniform(13, 19), s, rng)
    return img.resize((256, 256), Image.LANCZOS)


# ---------------------------------------------------------------- medallones

def stone_ring(size, r_in, r_out, rng):
    """Anillo de piedra tallada con luz arriba a la izquierda (numpy)."""
    yy, xx = np.mgrid[0:size, 0:size].astype(float)
    c = size / 2
    dx, dy = xx - c, yy - c
    r = np.hypot(dx, dy)
    ang = np.arctan2(dy, dx)
    t = np.clip((r - r_in) / (r_out - r_in), 0, 1)          # 0 dentro, 1 fuera
    dome = np.sin(np.pi * t) ** 0.7                          # volumen del aro
    light = 0.62 + 0.38 * np.cos(ang + 2.35)                 # luz sup. izq.
    noise = ndimage.gaussian_filter(
        np.random.default_rng(7).random((size, size)), 2.2)
    noise = (noise - noise.mean()) * 1.6
    base = np.array([96.0, 84.0, 70.0])
    shade = (0.30 + 0.78 * dome) * light + noise * 0.30
    rgb = np.clip(base[None, None, :] * shade[:, :, None]
                  + np.array([14.0, 10.0, 4.0]) * dome[:, :, None], 0, 255)
    alpha = np.clip((np.minimum(r - r_in, r_out - r) + 1.5) / 3, 0, 1) * 255
    return Image.fromarray(np.dstack([rgb, alpha]).astype(np.uint8))


def medallion(crop, accent, size=640):
    s = 2
    n = size * s
    rng = random.Random(99)
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    c = n / 2
    r_out, r_in = n * 0.492, n * 0.408
    # sombra del medallon
    sh = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([c - r_out, c - r_out + 10 * s,
                                c + r_out, c + r_out + 10 * s],
                               fill=(3, 2, 8, 170))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9 * s)))
    # retrato en su ambiente, con vineta interior
    art = enhance(crop, color=1.10, bright=1.06, contrast=1.04, sharp=1.3) \
        .resize((n, n), Image.LANCZOS).convert("RGBA")
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    r = np.hypot(xx - c, yy - c)
    vig = np.clip(1 - 0.55 * np.clip((r / r_in - 0.62) / 0.38, 0, 1) ** 1.6, 0, 1)
    a = np.asarray(art).astype(float)
    a[:, :, :3] *= vig[:, :, None]
    art = Image.fromarray(a.astype(np.uint8))
    mask = Image.new("L", (n, n), 0)
    ImageDraw.Draw(mask).ellipse([c - r_in - 6 * s, c - r_in - 6 * s,
                                  c + r_in + 6 * s, c + r_in + 6 * s], fill=255)
    img.paste(art, (0, 0), mask)
    img.alpha_composite(stone_ring(n, r_in, r_out, rng))
    d = ga.draw(img)
    # juntas entre bloques del aro + surcos tallados
    for i in range(12):
        a_ = i * math.tau / 12 + 0.13
        d.line([c + (r_in + 4 * s) * math.cos(a_), c + (r_in + 4 * s) * math.sin(a_),
                c + (r_out - 3 * s) * math.cos(a_), c + (r_out - 3 * s) * math.sin(a_)],
               fill=(18, 13, 9, 190), width=int(3 * s))
        d.line([c + (r_in + 4 * s) * math.cos(a_ + 0.012),
                c + (r_in + 4 * s) * math.sin(a_ + 0.012),
                c + (r_out - 3 * s) * math.cos(a_ + 0.012),
                c + (r_out - 3 * s) * math.sin(a_ + 0.012)],
               fill=(226, 206, 176, 70), width=int(1.6 * s))
    for rr, col, w in ((r_in + 13 * s, (24, 18, 12, 200), 3),
                       (r_out - 12 * s, (24, 18, 12, 190), 3),
                       (r_in + 17 * s, (230, 212, 182, 66), 2)):
        d.ellipse([c - rr, c - rr, c + rr, c + rr], outline=col, width=int(w * s))
    # patron geometrico ORIGINAL tallado: rombos y puntos alternados
    r_mid = (r_in + r_out) / 2
    for i in range(24):
        a_ = i * math.tau / 24
        x, y = c + r_mid * math.cos(a_), c + r_mid * math.sin(a_)
        if i % 2 == 0:
            u = np.array([math.cos(a_), math.sin(a_)])
            v = np.array([-math.sin(a_), math.cos(a_)])
            p = np.array([x, y])
            pts = [tuple(p + u * 13 * s), tuple(p + v * 7.5 * s),
                   tuple(p - u * 13 * s), tuple(p - v * 7.5 * s)]
            d.polygon(pts, fill=(30, 22, 15, 225))
            d.polygon([tuple(np.array(q) * 0.0 + p + (np.array(q) - p) * 0.52)
                       for q in pts], fill=accent + (235,))
        else:
            d.ellipse([x - 4 * s, y - 4 * s, x + 4 * s, y + 4 * s],
                      fill=(30, 22, 15, 220))
            d.ellipse([x - 2 * s, y - 2.6 * s, x + 1.4 * s, y + 0.8 * s],
                      fill=(235, 220, 196, 130))
    # aro interior de guanin martillado
    for rr, col, w in ((r_in + 2 * s, (58, 40, 14, 255), 7),
                       (r_in + 2 * s, (196, 148, 72, 255), 4.4),
                       (r_in - 1 * s, (246, 214, 150, 220), 1.8)):
        d.ellipse([c - rr, c - rr, c + rr, c + rr], outline=col, width=int(w * s))
    for i in range(90):                       # martillazos del guanin
        a_ = rng.uniform(0, math.tau)
        rr = r_in + rng.uniform(-1, 5) * s
        x, y = c + rr * math.cos(a_), c + rr * math.sin(a_)
        r_ = rng.uniform(1.5, 3.4) * s
        d.ellipse([x - r_, y - r_ * 0.6, x + r_, y + r_ * 0.6],
                  fill=(120, 86, 36, rng.randint(60, 140)) if rng.random() < 0.5
                  else (252, 228, 176, rng.randint(60, 130)))
    # conchitas incrustadas arriba y abajo + gema del acento a los lados
    for a_, kind in ((-math.pi / 2, "shell"), (math.pi / 2, "shell"),
                     (0, "gem"), (math.pi, "gem")):
        x, y = c + r_mid * math.cos(a_), c + r_mid * math.sin(a_)
        r_ = 17 * s
        d.ellipse([x - r_, y - r_ + 3 * s, x + r_, y + r_ + 3 * s],
                  fill=(10, 7, 5, 170))
        d.ellipse([x - r_, y - r_, x + r_, y + r_], fill=(168, 128, 68, 255),
                  outline=(52, 38, 16, 255), width=int(2.4 * s))
        d.ellipse([x - r_ * 0.8, y - r_ * 0.8, x + r_ * 0.8, y + r_ * 0.8],
                  fill=(214, 178, 106, 255))
        if kind == "gem":
            d.polygon([(x, y - r_ * 0.62), (x + r_ * 0.46, y), (x, y + r_ * 0.62),
                       (x - r_ * 0.46, y)], fill=accent + (255,))
            d.polygon([(x, y - r_ * 0.62), (x, y), (x - r_ * 0.46, y)],
                      fill=ga.mix(accent, (255, 255, 255), 0.5) + (255,))
        else:
            for k in range(-3, 4):            # abanico de la conchita
                aa = -math.pi / 2 + k * 0.30
                d.line([x, y + r_ * 0.55,
                        x + r_ * 0.66 * math.cos(aa), y + r_ * 0.55 + r_ * 0.95 * math.sin(aa)],
                       fill=(240, 228, 206, 255), width=int(3.4 * s))
            d.ellipse([x - r_ * 0.30, y + r_ * 0.36, x + r_ * 0.30, y + r_ * 0.72],
                      fill=(226, 204, 176, 255))
        d.ellipse([x - r_ * 0.34, y - r_ * 0.46, x - r_ * 0.12, y - r_ * 0.24],
                  fill=(255, 255, 255, 220))
    # musgo en la piedra, sobre todo abajo
    for _ in range(160):
        a_ = rng.gauss(math.pi / 2, 1.15)
        rr = rng.uniform(r_in + 6 * s, r_out - 4 * s)
        x, y = c + rr * math.cos(a_), c + rr * math.sin(a_)
        r_ = rng.uniform(2, 7) * s
        d.ellipse([x - r_, y - r_ * 0.6, x + r_, y + r_ * 0.6],
                  fill=rng.choice([(66, 98, 52), (86, 120, 64), (48, 78, 44)])
                  + (rng.randint(60, 150),))
    d.ellipse([c - r_out, c - r_out, c + r_out, c + r_out],
              outline=(14, 10, 8, 255), width=int(3 * s))
    return img.resize((size, size), Image.LANCZOS)


def make_enemies():
    src = Image.open(ENEMY_SHEET).convert("RGB")
    crops = {
        # juey con su roca levantada / guaba bajo la ceiba / culebron
        "enemy1": ((0, 212, 648, 860), (36, 150, 170)),
        "enemy2": ((592, 222, 1240, 870), (128, 62, 200)),
        "enemy3": ((1185, 152, 1824, 791), (214, 164, 56)),
    }
    return {n: medallion(src.crop(b), acc) for n, (b, acc) in crops.items()}


# --------------------------------------------------------------------- panel

def make_panel(w=600, h=800):
    """Losa de piedra tallada calida (antes era violeta minera): marco de
    bloques con surco geometrico que brilla tenue, filete de guanin,
    esquinas con gema incrustada y musgo. Interior oscuro y callado."""
    s = 2
    W, H = w * s, h * s
    rng = random.Random(424242)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    outer = [3 * s, 3 * s, W - 3 * s, H - 3 * s]
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle(outer, radius=38 * s, fill=255)
    stone = ga.vertical_gradient((W, H), [(0.0, (104, 90, 72)),
                                          (0.12, (80, 68, 54)),
                                          (0.55, (58, 48, 38)),
                                          (1.0, (36, 29, 23))])
    img.paste(stone.convert("RGBA"), (0, 0), mask)
    frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ga.rock_facets(frame, [(0, 0), (W, 0), (W, H), (0, H)], (76, 64, 50),
                   rng, s, count=170, rmin=16, rmax=74, light_amt=0.22)
    frame.putalpha(mask.point(lambda v: v * 195 // 255))
    img.alpha_composite(frame)
    d = ga.draw(img)
    for x in range(96, w - 40, 104):          # juntas de bloques
        for yy in (4, h - 30):
            d.line([x * s, yy * s, (x + rng.randint(-6, 6)) * s, (yy + 26) * s],
                   fill=(14, 10, 7, 175), width=3 * s)
    for y in range(110, h - 50, 116):
        for xx in (4, w - 30):
            d.line([xx * s, y * s, (xx + 26) * s, (y + rng.randint(-6, 6)) * s],
                   fill=(14, 10, 7, 175), width=3 * s)

    inset = 27 * s
    inner = [inset, inset, W - inset, H - inset]
    imask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(imask).rounded_rectangle(inner, radius=24 * s, fill=255)
    slab = ga.vertical_gradient((W, H), [(0.0, (26, 30, 32)),
                                         (0.5, (20, 24, 26)),
                                         (1.0, (13, 16, 19))]).convert("RGBA")
    texture = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ga.rock_facets(texture, [(0, 0), (W, 0), (W, H), (0, H)], (22, 26, 28),
                   rng, s, count=130, rmin=24, rmax=110, light_amt=0.10)
    slab.alpha_composite(texture)
    td = ga.draw(slab)
    for _ in range(16):                       # grietas, alguna con luz dorada
        x, y = rng.uniform(60, w - 60) * s, rng.uniform(60, h - 60) * s
        pts, ang = [(x, y)], rng.uniform(0, math.tau)
        for _ in range(rng.randint(3, 6)):
            ang += rng.uniform(-0.8, 0.8)
            x += rng.uniform(14, 42) * s * math.cos(ang)
            y += rng.uniform(14, 42) * s * math.sin(ang)
            pts.append((x, y))
        td.line(pts, fill=(5, 6, 7, 130), width=max(1, int(1.4 * s)), joint="curve")
        if rng.random() < 0.4:
            td.line(pts, fill=(232, 184, 96, 58), width=max(1, s), joint="curve")
    for _ in range(460):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(0.7, 1.9) * s
        td.ellipse([x - r, y - r, x + r, y + r],
                   fill=(196, 216, 214, rng.randint(8, 38)) if rng.random() < 0.5
                   else (0, 0, 0, rng.randint(20, 60)))
    img.paste(slab, (0, 0), imask)

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(inner, radius=24 * s,
                                             outline=(0, 0, 0, 235), width=13 * s)
    shadow = shadow.filter(ImageFilter.GaussianBlur(7 * s))
    shadow.putalpha(Image.composite(shadow.getchannel("A"),
                                    Image.new("L", (W, H), 0), imask))
    img.alpha_composite(shadow)
    d = ga.draw(img)
    d.rounded_rectangle(inner, radius=24 * s, outline=(8, 7, 6, 255), width=3 * s)
    d.rounded_rectangle([inset - 6 * s, inset - 6 * s, W - inset + 6 * s,
                         H - inset + 6 * s], radius=28 * s,
                        outline=(206, 164, 92, 165), width=2 * s)   # guanin
    # surco geometrico ORIGINAL en el marco: rombos que brillan tenue
    def groove(x, y):
        r = 7 * s
        d.polygon([(x, y - r), (x + r * 0.62, y), (x, y + r), (x - r * 0.62, y)],
                  fill=(30, 23, 16, 230))
        d.polygon([(x, y - r * 0.5), (x + r * 0.3, y), (x, y + r * 0.5),
                   (x - r * 0.3, y)], fill=(240, 196, 112, 150))
    for x in range(74, w - 60, 46):
        groove(x * s, 15 * s); groove(x * s, (h - 15) * s)
    for y in range(74, h - 60, 46):
        groove(15 * s, y * s); groove((w - 15) * s, y * s)
    d.rounded_rectangle(outer, radius=38 * s, outline=(14, 10, 8, 255), width=4 * s)
    d.line([outer[0] + 40 * s, outer[1] + 4 * s, outer[2] - 40 * s, outer[1] + 4 * s],
           fill=(255, 238, 210, 125), width=3 * s)
    d.line([outer[0] + 4 * s, outer[1] + 44 * s, outer[0] + 4 * s, outer[3] - 60 * s],
           fill=(255, 238, 210, 52), width=3 * s)
    inlay = [(190, 52, 38), (34, 140, 170), (40, 140, 80), (140, 74, 200)]
    for (cx, cy), c_ in zip([(27, 27), (w - 27, 27), (w - 27, h - 27), (27, h - 27)],
                            inlay):
        x, y, r = cx * s, cy * s, 16 * s
        d.ellipse([x - r, y - r + 3 * s, x + r, y + r + 3 * s], fill=(0, 0, 0, 150))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(156, 120, 64, 255),
                  outline=(52, 38, 16, 255), width=2 * s)
        d.ellipse([x - r * 0.82, y - r * 0.82, x + r * 0.82, y + r * 0.82],
                  fill=(212, 174, 102, 255))
        d.polygon([(x, y - r * 0.64), (x + r * 0.47, y), (x, y + r * 0.64),
                   (x - r * 0.47, y)], fill=c_ + (255,))
        d.polygon([(x, y - r * 0.64), (x, y), (x - r * 0.47, y)],
                  fill=ga.mix(c_, (255, 255, 255), 0.45) + (255,))
        d.ellipse([x - r * 0.30, y - r * 0.42, x - r * 0.10, y - r * 0.22],
                  fill=(255, 255, 255, 230))
    for _ in range(190):                      # musgo en el marco, mas abajo
        edge = rng.random()
        if edge < 0.42:
            x, y = rng.uniform(0, w), h - rng.uniform(2, 30)
        elif edge < 0.62:
            x, y = rng.uniform(0, w), rng.uniform(2, 26)
        elif edge < 0.81:
            x, y = rng.uniform(2, 26), rng.uniform(0, h)
        else:
            x, y = w - rng.uniform(2, 26), rng.uniform(0, h)
        r = rng.uniform(2, 7) * s
        d.ellipse([x * s - r, y * s - r * 0.6, x * s + r, y * s + r * 0.6],
                  fill=rng.choice([(66, 98, 52), (86, 120, 64), (48, 78, 44)])
                  + (rng.randint(55, 140),))
    img.putalpha(Image.composite(img.getchannel("A"),
                                 Image.new("L", (W, H), 0), mask))
    return img.resize((w, h), Image.LANCZOS)


# --------------------------------------------------------------------- fondos

BG_SIZE = (780, 1688)


def _shade(img, fn):
    a = np.asarray(img.convert("RGB")).astype(float)
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    k = fn(xx / w, yy / h)
    return Image.fromarray(np.clip(a * k[:, :, None], 0, 255).astype(np.uint8))


def _smooth(a, b, t):
    t = np.clip((t - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def combat_shade(img, center=0.70):
    """Oscurece el centro donde vive el tablero y cierra la vineta: el
    ambiente se siente arriba y en los bordes, nunca pelea con las gemas."""
    def fn(x, y):
        cx = 1 - _smooth(0.30, 0.52, np.abs(x - 0.5) * 2)      # 1 en el centro
        band = _smooth(0.16, 0.34, y) * (1 - 0.35 * _smooth(0.92, 1.0, y))
        k = 1 - (1 - center) * cx * band
        d = np.hypot((x - 0.5) * 1.25, (y - 0.46) * 0.78)
        return k * (1 - 0.42 * _smooth(0.42, 0.86, d))
    return _shade(img, fn)


def title_shade(img):
    """Arriba calmado y oscuro para el titulo, abajo para los botones."""
    def fn(x, y):
        k = (0.58 + 0.42 * _smooth(0.04, 0.30, y)) \
            * (1 - 0.40 * _smooth(0.76, 1.0, y))
        d = np.hypot((x - 0.5) * 1.2, (y - 0.5) * 0.72)
        return k * (1 - 0.30 * _smooth(0.48, 0.90, d))
    return _shade(img, fn)


def make_backgrounds():
    out = {}
    for name in ("bg_n1", "bg_n2", "bg_n3"):
        im = Image.open(raw_path(BG_RAW[name])).convert("RGB") \
            .resize(BG_SIZE, Image.LANCZOS)
        out[name] = combat_shade(im, center=0.68 if name == "bg_n1" else 0.74)
    im = Image.open(raw_path(BG_RAW["bg_title"])).convert("RGB") \
        .resize(BG_SIZE, Image.LANCZOS)
    out["bg_title"] = title_shade(im)
    # fondo general / mina libre: la cueva espejada y un poco mas fria,
    # para que se sienta del mismo mundo sin ser la misma pantalla
    cave = Image.open(raw_path(BG_RAW["bg_n3"])).convert("RGB") \
        .transpose(Image.FLIP_LEFT_RIGHT).resize(BG_SIZE, Image.LANCZOS)
    a = np.asarray(combat_shade(cave, center=0.72)).astype(float)
    a[:, :, 0] *= 0.90; a[:, :, 2] *= 1.10
    out["background"] = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    # mapa de la bajada: recorte a la proporcion del iPhone, oscurecido
    # suave y vineta para que los 3 nodos del codigo manden encima
    mp = Image.open(MAP_SRC).convert("RGB")
    tw = int(mp.height * BG_SIZE[0] / BG_SIZE[1])
    x0 = (mp.width - tw) // 2
    mp = mp.crop((x0, 0, x0 + tw, mp.height)).resize(BG_SIZE, Image.LANCZOS)
    mp = ImageEnhance.Brightness(mp).enhance(0.86)
    mp = ImageEnhance.Color(mp).enhance(0.94)
    out["bg_map"] = _shade(mp, lambda x, y: (1 - 0.34 * _smooth(
        0.46, 0.92, np.hypot((x - 0.5) * 1.2, (y - 0.5) * 0.72)))
        * (0.82 + 0.18 * _smooth(0.0, 0.16, y)))
    return out


# ---------------------------------------------------------------------- icono

def make_icon(heart_piece, size=1024):
    """Corazon de cuarzo partido con grietas doradas sobre la cueva
    oscura, halo calido y aro tallado tenue. Sin texto, sin transparencia."""
    cave = Image.open(raw_path(BG_RAW["bg_n3"])).convert("RGB")
    # recorte cuadrado alto de la cueva (arco, faroles, piedras flotantes)
    side = cave.width
    bg = cave.crop((0, 40, side, 40 + side)).resize((size, size), Image.LANCZOS)
    bg = bg.filter(ImageFilter.GaussianBlur(3))
    bg = ImageEnhance.Brightness(bg).enhance(0.98)
    bg = ImageEnhance.Color(bg).enhance(1.12)
    img = bg.convert("RGBA")
    ga.add_glow(img, size / 2, size * 0.50, size * 0.52, (30, 130, 150), 130,
                power=1.8)
    ga.add_glow(img, size / 2, size * 0.52, size * 0.44, (255, 176, 80), 165,
                power=1.7)
    ga.add_glow(img, size / 2, size * 0.52, size * 0.27, (255, 216, 150), 170,
                power=1.5)
    d = ga.draw(img)
    # aro tallado tenue detras del corazon (patron original)
    c, rr = size / 2, size * 0.435
    d.ellipse([c - rr, c - rr, c + rr, c + rr], outline=(232, 196, 132, 140),
              width=5)
    d.ellipse([c - rr * 0.93, c - rr * 0.93, c + rr * 0.93, c + rr * 0.93],
              outline=(232, 196, 132, 52), width=3)
    for i in range(24):
        a_ = i * math.tau / 24
        x, y = c + rr * 0.965 * math.cos(a_), c + rr * 0.965 * math.sin(a_)
        r_ = 13 if i % 2 == 0 else 6
        d.polygon([(x, y - r_), (x + r_ * 0.62, y), (x, y + r_), (x - r_ * 0.62, y)],
                  fill=(240, 206, 148, 105 if i % 2 == 0 else 70))
    heart = heart_piece.copy()
    k = size * 0.77 / max(heart.size)
    heart = heart.resize((round(heart.width * k), round(heart.height * k)),
                         Image.LANCZOS)
    heart = ImageEnhance.Sharpness(heart).enhance(1.5)
    heart = ImageEnhance.Contrast(heart).enhance(1.05)
    x = (size - heart.width) // 2
    y = int(size * 0.52 - heart.height / 2)
    sh = Image.new("RGBA", heart.size, (6, 3, 2, 255))
    sh.putalpha(heart.getchannel("A").point(lambda v: v * 165 // 255))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)), (x, y + 18))
    img.alpha_composite(heart, (x, y))
    ga.vignette(img, 150)
    return img.convert("RGB")


# -------------------------------------------------------------------- sonidos
# Misma sintesis y mismos niveles que los efectos del prototipo
# (tools/generate_assets.py: campanas de cristal, ruido filtrado, golpes
# graves; picos 0.78-0.92, sin clipping porque Track.save normaliza).
SR = ga.SR


def coqui_call(gain=1.0, base=1.0):
    """El 'co-qui' con respeto: dos notas puras y suaves, la primera
    corta y mas grave, la segunda mas alta y larga, con la caida de
    tono natural al final. Nada de caricatura ni de silbato."""
    out = [0.0] * int(0.85 * SR)

    def note(start, f0, f1, dur, g):
        n = int(dur * SR)
        phase = 0.0
        for i in range(n):
            t = i / n
            f = (f0 + (f1 - f0) * min(1.0, t * 3)) * (1 - 0.05 * max(0.0, t - 0.7) / 0.3)
            phase += math.tau * f * base / SR
            env = math.sin(math.pi * min(1.0, t * 1.12)) ** 1.3
            v = (math.sin(phase) + 0.07 * math.sin(2 * phase)) * env * g
            j = int(start * SR) + i
            if j < len(out):
                out[j] += v
    note(0.0, 1480, 1620, 0.13, 0.72 * gain)
    note(0.21, 1880, 2080, 0.30, 1.0 * gain)
    return out


def creak(dur=0.5, f0=96, f1=64, gain=1.0, seed=4):
    """Madera y raiz tensandose: grave que se arrastra con tirones."""
    rng = random.Random(seed)
    n = int(dur * SR)
    out, phase = [], 0.0
    wob = [rng.uniform(-1, 1) for _ in range(40)]
    for i in range(n):
        t = i / n
        w = wob[min(39, int(t * 40))]
        f = (f0 * (f1 / f0) ** t) * (1 + 0.16 * w + 0.05 * math.sin(math.tau * 9 * t))
        phase += math.tau * f / SR
        stick = 0.45 + 0.55 * abs(math.sin(math.pi * t * 7 + w)) ** 0.6
        env = math.sin(math.pi * min(1.0, t * 1.05)) ** 0.8
        v = sum(g * math.sin(phase * m) for m, g in
                ((1, 1.0), (2, 0.55), (3, 0.30), (4.02, 0.14), (5.4, 0.06)))
        out.append(v * env * stick * gain * 0.42)
    return out


def make_sounds():
    T, bell, tone, glide = ga.Track, ga.bell, ga.tone, ga.glide
    noise, thud, semi = ga.noise_burst, ga.thud_samples, ga.semitone
    s = {}

    t = T(0.55)                       # hit: energia de gema contra el guardian
    t.add(0.0, noise(0.10, 0.85, lowpass=0.75, decay_pow=2.6, seed=41))
    t.add(0.0, thud(0.30, 132, 58, 0.95, seed=42))
    t.add(0.005, bell(1174.7, 0.38, 0.55))
    t.add(0.02, bell(1760, 0.30, 0.30))
    t.add(0.05, noise(0.22, 0.30, lowpass=0.30, decay_pow=2.2, seed=43))
    t.echo(0.08, 0.20, 2)
    s["hit"] = (t, 0.90)

    t = T(1.0)                        # shield: gong de guanin martillado
    t.add(0.0, bell(392.0, 0.9, 1.0))
    t.add(0.0, bell(587.3, 0.7, 0.42))
    t.add(0.0, tone(196.0, 0.8, 0.5, decay_pow=1.7))
    t.add(0.0, noise(0.06, 0.35, lowpass=0.6, decay_pow=3.0, seed=44))
    t.add(0.10, bell(1568, 0.5, 0.16))
    t.echo(0.11, 0.22, 2)
    s["shield"] = (t, 0.86)

    t = T(1.1)                        # heal: luz calida que sube
    for i, st in enumerate((0, 4, 7, 12)):
        t.add(i * 0.11, bell(semi(523.25, st), 0.7, 0.72))
    t.add(0.0, tone(261.63, 0.9, 0.34, attack=0.06, decay_pow=1.2))
    t.add(0.11, tone(392.0, 0.8, 0.22, attack=0.06, decay_pow=1.2))
    t.add(0.44, bell(2093, 0.5, 0.20))
    t.echo(0.10, 0.24, 2)
    s["heal"] = (t, 0.86)

    t = T(0.9)                        # rock: la roca cae y se queda
    t.add(0.0, noise(0.30, 0.55, lowpass=0.06, sweep=0.20, shape="swell", seed=45))
    t.add(0.02, glide(180, 84, 0.26, 0.30, attack=0.05, decay_pow=0.8))
    t.add(0.27, thud(0.52, 104, 42, 1.15, seed=46))
    t.add(0.27, noise(0.16, 0.70, lowpass=0.35, decay_pow=2.4, seed=47))
    for i, dt in enumerate((0.38, 0.47, 0.58, 0.70)):   # piedritas que ruedan
        t.add(dt, noise(0.07, 0.34 - i * 0.06, lowpass=0.5, decay_pow=3.0, seed=48 + i))
        t.add(dt, tone(210 - i * 26, 0.09, 0.30, attack=0.002, decay_pow=3.0))
    s["rock"] = (t, 0.92)

    t = T(1.0)                        # roots: la ceiba enreda las gemas
    t.add(0.0, creak(0.62, 102, 66, 1.0, seed=51))
    t.add(0.14, creak(0.55, 138, 88, 0.7, seed=52))
    t.add(0.30, creak(0.45, 84, 58, 0.8, seed=53))
    t.add(0.0, noise(0.75, 0.34, lowpass=0.55, shape="swell", seed=54))  # hojas
    t.add(0.55, noise(0.30, 0.22, lowpass=0.7, shape="swell", seed=55))
    t.add(0.62, thud(0.26, 92, 52, 0.55, seed=56))
    t.echo(0.12, 0.16, 1)
    s["roots"] = (t, 0.88)

    t = T(1.35)                       # boss_turn: el culebron vira la gravedad
    t.add(0.0, noise(0.85, 0.95, lowpass=0.04, sweep=0.34, shape="swell", seed=61))
    t.add(0.0, glide(233, 73.4, 0.80, 0.55, attack=0.10, decay_pow=0.7,
                     harmonics=((1, 1.0), (2, 0.35), (3, 0.10))))
    t.add(0.06, bell(196.0, 1.0, 0.55))
    t.add(0.06, bell(207.7, 0.9, 0.34))          # tension: el mundo se inclina
    t.add(0.78, thud(0.50, 88, 38, 1.1, seed=62))
    for i, dt in enumerate((0.80, 0.88, 0.97, 1.08)):   # piedras que se asientan
        t.add(dt, noise(0.09, 0.40 - i * 0.07, lowpass=0.4, decay_pow=2.8, seed=63 + i))
    t.echo(0.13, 0.20, 2)
    s["boss_turn"] = (t, 0.92)

    t = T(0.95)                       # special: gema especial / corazon despierta
    t.add(0.0, glide(660, 1980, 0.34, 0.30, attack=0.03, decay_pow=0.9))
    for i, st in enumerate((0, 7, 12, 19, 24, 28, 31)):
        t.add(0.04 + i * 0.055, bell(semi(659.25, st), 0.55, 0.62 - i * 0.04))
    t.add(0.0, noise(0.4, 0.16, lowpass=0.85, shape="swell", seed=71))
    t.add(0.42, bell(2637, 0.45, 0.22))
    t.echo(0.085, 0.26, 2)
    s["special"] = (t, 0.88)

    t = T(2.4)                        # victory: se libera, no se mata
    for i, st in enumerate((0, 4, 7, 12, 16, 19, 24)):
        t.add(i * 0.14, bell(semi(392.0, st), 0.9, 0.78))
    for st, g in ((0, 0.40), (4, 0.26), (7, 0.26), (12, 0.20)):
        t.add(0.84, tone(semi(196.0, st), 1.3, g, attack=0.05, decay_pow=1.1))
        t.add(0.84, bell(semi(392.0, st), 1.1, g * 0.9))
    t.add(0.84, noise(0.7, 0.14, lowpass=0.85, shape="swell", seed=72))
    t.add(1.30, bell(2093, 0.7, 0.18))
    t.add(1.55, coqui_call(gain=0.34))           # el monte responde bajito
    t.echo(0.12, 0.20, 2)
    s["victory"] = (t, 0.90)

    t = T(1.5)                        # coqui del titulo
    t.add(0.05, coqui_call(gain=0.9))
    t.echo(0.16, 0.26, 3)                        # la cueva lo devuelve
    s["coqui"] = (t, 0.80)
    return s


def make_ambience(seconds=18.0):
    """Loop ambiental digno y callado: lluvia suave sobre hojas, goteo de
    cueva, un drone calido muy bajo y el coqui lejos. Sin melodia de
    sintetizador barata. Loop exacto: la lluvia nace circular (FFT), los
    LFO y el drone completan ciclos enteros y los eventos no tocan los
    bordes. Opcional para el codigo: ambience.wav."""
    n = int(seconds * SR)
    rng = np.random.default_rng(20261211)
    t = np.arange(n) / SR

    def shaped_noise(knee, slope, seed):
        r = np.random.default_rng(seed)
        spec = np.fft.rfft(r.standard_normal(n))
        f = np.fft.rfftfreq(n, 1 / SR)
        spec *= 1.0 / (1.0 + (f / knee) ** slope)
        spec[0] = 0
        x = np.fft.irfft(spec, n)
        return x / np.max(np.abs(x))

    rain = shaped_noise(850, 1.35, 11) * 0.62 + shaped_noise(4200, 2.2, 12) * 0.10
    swell = 0.84 + 0.10 * np.sin(math.tau * 2 * t / seconds + 0.7) \
        + 0.06 * np.sin(math.tau * 5 * t / seconds)
    buf = rain * swell * 0.52

    # drone calido: La - Mi - Si abiertos, ciclos enteros en el loop
    for f, g, cyc, ph in ((110.0, 0.150, 2, 0.0), (164.81, 0.088, 3, 1.3),
                          (246.94, 0.046, 4, 2.6), (329.63, 0.020, 3, 0.5)):
        f = round(f * seconds) / seconds
        trem = 0.72 + 0.28 * np.sin(math.tau * cyc * t / seconds + ph)
        buf += g * trem * (np.sin(math.tau * f * t)
                           + 0.24 * np.sin(math.tau * 2 * f * t)
                           + 0.06 * np.sin(math.tau * 3 * f * t))

    def add(start, samples, gain=1.0):
        i = int(start * SR)
        m = min(len(samples), n - i)
        buf[i:i + m] += np.asarray(samples[:m]) * gain

    # goteo de cueva con su eco
    for start, f0, g in ((1.7, 1500, 0.20), (4.9, 1180, 0.15), (7.3, 1720, 0.12),
                         (10.6, 1320, 0.18), (13.1, 1050, 0.13), (15.9, 1580, 0.16)):
        m = int(0.35 * SR)
        tt = np.arange(m) / SR
        f = f0 * np.exp(-tt * 7) + f0 * 0.42
        ph = np.cumsum(math.tau * f / SR)
        drip = np.sin(ph) * np.exp(-tt * 13) * np.minimum(1, tt / 0.004)
        add(start, drip, g)
        add(start + 0.23, drip, g * 0.38)
        add(start + 0.46, drip, g * 0.16)
    # el coqui, lejos y con calma (dos voces, nunca encima)
    for start, g, base in ((2.8, 0.20, 1.0), (8.6, 0.13, 1.07),
                           (12.2, 0.17, 0.97), (16.1, 0.11, 1.04)):
        call = coqui_call(gain=1.0, base=base)
        add(start, call, g)
        add(start + 0.19, call, g * 0.30)
    # hojas que se mueven de vez en cuando
    for start in (5.8, 11.4, 15.0):
        add(start, ga.noise_burst(1.6, 0.10, lowpass=0.5, shape="swell",
                                  seed=int(start * 10)))
    peak = np.max(np.abs(buf))
    return (buf / peak * 0.62)


def save_wav_array(path, samples):
    frames = b"".join(struct.pack("<h", int(max(-1.0, min(1.0, float(v))) * 32767))
                      for v in samples)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes(frames)


# -------------------------------------------------------------------- preview

def make_preview(assets):
    """Pantalla de combate de prueba (N1) para mirar el arte junto, al
    tamano real: fondo, medallon del juey, tablero 6x8 con gemas B,
    roca en una celda, raices sobre una gema y el corazon en el HUD."""
    img = assets["bg_n1"].convert("RGBA").copy()
    W, H = img.size
    rng = random.Random(11)
    d = ga.draw(img)
    ga.centered(d, W / 2, 34, "LA VEREDA MOJADA", ga.font(34),
                (246, 220, 170, 255), tracking=6, dy=4)
    med = assets["enemy1"].resize((318, 318), Image.LANCZOS)
    img.alpha_composite(med, ((W - 318) // 2, 76))
    d = ga.draw(img)
    # barra de vida del guardian
    bx0, bx1, by = 190, W - 190, 404
    d.rounded_rectangle([bx0 - 4, by - 4, bx1 + 4, by + 24], radius=14,
                        fill=(12, 10, 10, 220), outline=(206, 164, 92, 200), width=3)
    d.rounded_rectangle([bx0, by, bx0 + (bx1 - bx0) * 0.68, by + 20], radius=10,
                        fill=(46, 178, 186, 255))
    d.rounded_rectangle([bx0, by, bx0 + (bx1 - bx0) * 0.68, by + 8], radius=6,
                        fill=(170, 240, 238, 200))

    cols, rows, cell = 6, 8, 102
    bw, bh = cols * cell, rows * cell
    px, py = (W - (bw + 54)) // 2, 452
    img.alpha_composite(assets["panel"].resize((bw + 54, bh + 54), Image.LANCZOS),
                        (px, py))
    bx, by = px + 27, py + 27
    d = ga.draw(img)
    for r in range(rows):
        for c in range(cols):
            x, y = bx + c * cell, by + r * cell
            d.rounded_rectangle([x + 4, y + 4, x + cell - 4, y + cell - 4],
                                radius=15,
                                fill=(255, 244, 220, 15) if (r + c) % 2 == 0
                                else (0, 0, 0, 58),
                                outline=(220, 206, 180, 30), width=2)
    grid = [[None] * cols for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            choices = list(range(5)); rng.shuffle(choices)
            for g in choices:
                if c >= 2 and grid[r][c - 1] == grid[r][c - 2] == g:
                    continue
                if r >= 2 and grid[r - 1][c] == grid[r - 2][c] == g:
                    continue
                grid[r][c] = g; break
    rock_cell, roots_cell = (2, 4), (5, 1)          # (fila, columna)
    grid[roots_cell[0]][roots_cell[1]] = 4
    sz = 98
    scaled = {n: assets[n].resize((sz, sz), Image.LANCZOS)
              for n in ("gem0", "gem1", "gem2", "gem3", "gem4", "rock", "roots")}
    for r in range(rows):
        for c in range(cols):
            x = bx + c * cell + (cell - sz) // 2
            y = by + r * cell + (cell - sz) // 2
            if (r, c) == rock_cell:
                img.alpha_composite(scaled["rock"], (x, y))
                continue
            img.alpha_composite(scaled[f"gem{grid[r][c]}"], (x, y))
            if (r, c) == roots_cell:
                img.alpha_composite(scaled["roots"].resize((cell + 8, cell + 8),
                                                           Image.LANCZOS),
                                    (bx + c * cell - 4, by + r * cell - 4))
    d = ga.draw(img)
    sx, sy = bx + 3 * cell, by + 6 * cell
    d.rounded_rectangle([sx + 2, sy + 2, sx + cell - 2, sy + cell - 2], radius=17,
                        outline=(255, 214, 110, 255), width=5)
    spark = Image.open(XC / "spark.imageset" / "spark.png").convert("RGBA")
    for x, y, z in ((bx + 4 * cell + 18, by + 1 * cell + 16, 66),
                    (bx + 1 * cell + 80, by + 3 * cell + 70, 48),
                    (bx + 5 * cell + 60, by + 7 * cell + 24, 54)):
        img.alpha_composite(spark.resize((z, z), Image.LANCZOS), (x - z // 2, y - z // 2))

    # HUD bajo: corazon de cuarzo + vida, y gravedad
    hy = py + bh + 54 + 26
    d = ga.draw(img)
    d.rounded_rectangle([46, hy, 430, hy + 104], radius=26, fill=(10, 12, 14, 212),
                        outline=(206, 164, 92, 130), width=2)
    img.alpha_composite(assets["heart"].resize((116, 116), Image.LANCZOS),
                        (52, hy - 8))
    d = ga.draw(img)
    ga.centered(d, 292, hy + 12, "CORAZON", ga.font(19), (196, 186, 168, 255),
                tracking=4, shadow=None)
    d.rounded_rectangle([178, hy + 44, 406, hy + 70], radius=13,
                        fill=(24, 18, 14, 255), outline=(120, 100, 76, 160), width=2)
    d.rounded_rectangle([181, hy + 47, 181 + 222 * 0.78, hy + 67], radius=10,
                        fill=(240, 190, 96, 255))
    d.rounded_rectangle([466, hy, 734, hy + 104], radius=26, fill=(10, 12, 14, 212),
                        outline=(206, 164, 92, 130), width=2)
    ga.centered(d, 600, hy + 12, "GRAVEDAD", ga.font(19), (196, 186, 168, 255),
                tracking=4, shadow=None)
    ga.centered(d, 600, hy + 40, "↓  ABAJO", ga.font(38), (150, 232, 228, 255),
                shadow=None)
    ga.centered(d, W / 2, H - 58, "BORIKEN · EL CORAZON ROTO", ga.font(20),
                (206, 192, 168, 190), tracking=5)
    return img.convert("RGB")


# ---------------------------------------------------------------------- main

def write_imageset(name, img, ext="png", **save_kw):
    folder = XC / f"{name}.imageset"
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob(f"{name}.*"):       # nada viejo pisando lo nuevo
        if old.suffix != f".{ext}":
            old.unlink()
            stale = B64 / f"{old.name}.b64"
            if stale.exists():
                stale.unlink()
                print(f"  retirado viejo: {old.name} (+ su .b64)")
    out = folder / f"{name}.{ext}"
    img.save(out, **save_kw)
    ga.write_json(folder / "Contents.json", {
        "images": [{"filename": out.name, "idiom": "universal", "scale": "1x"}],
        "info": {"author": "xcode", "version": 1}})
    BINARIES.append(out)
    return out


def main():
    B64.mkdir(parents=True, exist_ok=True)
    SOUNDS.mkdir(parents=True, exist_ok=True)
    assets = {}
    gems = make_gems()
    heart_piece = gems.pop("_heart_piece")
    assets.update(gems)
    assets["rock"] = make_rock()
    assets["roots"] = make_roots()
    assets.update(make_enemies())
    assets["panel"] = make_panel()
    backgrounds = make_backgrounds()
    assets.update(backgrounds)

    for name in ("gem0", "gem1", "gem2", "gem3", "gem4", "heart", "rock",
                 "roots", "enemy1", "enemy2", "enemy3", "panel"):
        write_imageset(name, assets[name], "png", optimize=True)
    for name in ("bg_title", "bg_map", "bg_n1", "bg_n2", "bg_n3", "background"):
        # JPG en el catalogo: imageNamed no necesita extension y el
        # Contents.json apunta al .jpg. Fondos pintados oscuros: PNG
        # pesaria 6-10x mas sin verse mejor.
        write_imageset(name, assets[name], "jpg", quality=86, optimize=True,
                       progressive=False)
    icon = XC / "AppIcon.appiconset" / "icon-1024.png"
    make_icon(heart_piece).save(icon, optimize=True)
    BINARIES.append(icon)

    for name, (track, peak) in make_sounds().items():
        out = SOUNDS / f"{name}.wav"
        track.save(out, peak)
        BINARIES.append(out)
    amb = SOUNDS / "ambience.wav"
    save_wav_array(amb, make_ambience())
    BINARIES.append(amb)

    make_preview(assets).save(ROOT / "preview-boriken-beta.png", optimize=True)

    print(f"{'archivo':74} {'bytes':>10}  detalle")
    for path in BINARIES:
        rel = path.relative_to(ROOT).as_posix()
        data = path.read_bytes()
        (B64 / f"{path.name}.b64").write_text(
            rel + "\n" + base64.encodebytes(data).decode())
        lines = (B64 / f"{path.name}.b64").read_text().splitlines()
        assert lines[0] == rel
        assert base64.b64decode("".join(lines[1:])) == data, rel
        if path.suffix in (".png", ".jpg"):
            with Image.open(path) as im:
                detail = f"{im.width}x{im.height} {im.mode}"
        else:
            with wave.open(str(path)) as wf:
                detail = f"{wf.getnframes() / wf.getframerate():.2f}s {wf.getframerate()}Hz"
        print(f"{rel:74} {len(data):10,}  {detail}  sha256 "
              f"{hashlib.sha256(data).hexdigest()[:12]}")
    print(f"OK: {len(BINARIES)} binarios nuevos/cambiados con su .b64 verificado. "
          f"spark se queda como estaba (destello dorado, encaja con guanin). "
          f"Ahora: python3 tools/make_assets_b64.py")


if __name__ == "__main__":
    main()
