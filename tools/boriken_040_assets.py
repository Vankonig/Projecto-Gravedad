#!/usr/bin/env python3
"""Borikén: El Corazón Roto 0.4.0 — arte: icono nuevo, panel @3x, grietas.

Qué hace (y qué NO, con números en tools/ARTE-040.md):
  - ICONO: William escogió el concepto 2 (coquí aguantando las dos mitades
    del corazón roto, luz oro/violeta, fragmentos flotando, cueva teal)
    pero pidió el corazón DEL JUEGO. Se regeneró con el modelo de imágenes
    usando AMBAS referencias (concepto 2 + heart.png real) y una edición
    quirúrgica para tallar el rombo concéntrico central, que la primera
    pasada había perdido bajo la grieta. Fuera los soles con cara y las
    espirales del concepto: cuarzo crema, red de grietas doradas, rombo
    anidado partido por la grieta, rayas geométricas originales y
    conchitas. Crudos en concepts/040-raw/; aquí solo se procesa local:
    recorte al 90% (el coquí se lee mejor en chiquito), 1024x1024 RGB sin
    alfa, cuadrado completo sin esquinas quemadas.
  - GEMAS: NO se tocan. Lienzo 192 contra 176 px de sprite en el peor caso
    (celda 61 pt @3x, sprite 0.96 de celda) y fuente real 0.94-1.02x de
    lo que se pinta: regenerarlas arriesgaba el estilo aprobado por una
    ganancia que no se ve. Tabla completa en ARTE-040.md.
  - PANEL: ese sí se quedaba corto (628x818 = 0.54x de los 1164x1524 que
    pide un panel de 388x508 pt @3x). Mismo diseño procedural de la 0.3.0
    (piedra oscura + oro, rombos originales, medallones de esquina),
    redibujado a @3x con el marco en pt de verdad: tablero 6x8 + 28 pt,
    marco de 14 pt que no se mete bajo las celdas.
  - GRIETAS cracks1/2/3: overlays transparentes 768x768 para poner ENCIMA
    del retrato circular al mismo tamaño que el retrato (recortadas al
    círculo interior del medallón, r = 0.432 del lado, como en
    boriken_030_assets.medallion). Red acumulativa: las mismas grietas
    crecen y se encienden a 75/50/25%, desde el borde hacia adentro para
    no tapar la cara hasta la última etapa.
  - shard1/shard2: fragmentos de cristal violeta facetados para partículas
    al agrietarse/liberarse (rotar y escalar en código; sin sombra con
    offset, que rotan).
  - HUD moderno: sin asset a propósito — píldoras y anillos por código se
    ven mejor y escalan gratis (colores en ARTE-040.md).

Uso:  python3 tools/boriken_040_assets.py
Escribe en Assets.xcassets, AssetsBase64/*.b64 de lo que cambia/crea, el
concepto final del icono y preview-040-arte.png.
Después (antes de subir): python3 tools/make_assets_b64.py
"""
import base64
import importlib.util
import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
XC = ROOT / "ProyectoGravedad" / "Assets.xcassets"
B64 = ROOT / "AssetsBase64"
CON = ROOT / "concepts"

_spec = importlib.util.spec_from_file_location(
    "boriken_030", ROOT / "tools" / "boriken_030_assets.py")
B30 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B30)
textured, _diamond = B30.textured, B30._diamond
GOLD, GOLD_HI, GOLD_DK = B30.GOLD, B30.GOLD_HI, B30.GOLD_DK

ICON_RAW = CON / "040-raw" / (
    "media-generation-edit-the-first-image-keeping-i-0-"
    "a32a086e-f756-45fb-8258-1ea938d1e37f.webp")

TARGETS = {}


def emit(name, img, colors=None):
    """Igual que en la 0.3.0: PNG en xcassets + su .b64 con ruta destino.
    Los imagesets nuevos reciben también su Contents.json."""
    if name == "icon-1024":
        rel = "ProyectoGravedad/Assets.xcassets/AppIcon.appiconset/icon-1024.png"
        local = XC / "AppIcon.appiconset" / "icon-1024.png"
        fname = "icon-1024.png"
    else:
        fname = f"{name}.png"
        rel = f"ProyectoGravedad/Assets.xcassets/{name}.imageset/{fname}"
        local = XC / f"{name}.imageset" / fname
    local.parent.mkdir(parents=True, exist_ok=True)
    if name != "icon-1024" and not (local.parent / "Contents.json").exists():
        (local.parent / "Contents.json").write_text(json.dumps({
            "images": [{"filename": fname, "idiom": "universal",
                        "scale": "1x"}],
            "info": {"author": "xcode", "version": 1}}, indent=2) + "\n")
    B30.save_png(img, local, colors)
    data = local.read_bytes()
    (B64 / f"{fname}.b64").write_text(
        rel + "\n" + base64.encodebytes(data).decode())
    TARGETS[fname] = (local, len(data), img.size, img.mode)
    return local


# -------------------------------------------------------------------- icono

def make_icon():
    im = Image.open(ICON_RAW).convert("RGB")          # 1600x1600, a sangre
    m = round(im.width * 0.05)                         # recorte 90%: coquí
    im = im.crop((m, m, im.width - m, im.height - m))  # y rombo más grandes
    im = im.resize((1024, 1024), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.03)
    im = ImageEnhance.Color(im).enhance(1.04)
    return ImageEnhance.Sharpness(im).enhance(1.18)    # RGB, sin alfa


# -------------------------------------------------------------------- panel
# El de la 0.3.0 con las medidas en pt y escala de verdad. Panel de diseño:
# celda 60 pt -> tablero 360x480 + 28 = 388x508 pt (proporción 0.764; con
# celda 58 o 61 la proporción no se mueve: 0.764 en los tres casos, así que
# el estirón del código no deforma nada). @3x = 1164x1524.

def make_panel(w_pt=388, h_pt=508, scale=3, frame_pt=14):
    s = 2                                              # supermuestreo
    k = scale * s                                      # px por pt al dibujar
    W, H = w_pt * k, h_pt * k
    rng = random.Random(4040)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    def rmask(box, rad):
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).rounded_rectangle(box, radius=rad, fill=255)
        return m

    outer = [1 * k, 1 * k, W - 1 * k, H - 1 * k]
    omask = rmask(outer, 18 * k)
    stone = textured((W, H), (74, 62, 51), seed=11, amount=0.42, warm=1.0)
    yy = np.linspace(1.22, 0.72, H)[:, None, None]
    stone = Image.fromarray(np.clip(
        np.asarray(stone).astype(float) * yy, 0, 255).astype(np.uint8))
    img.paste(stone.convert("RGBA"), (0, 0), omask)
    d = ImageDraw.Draw(img)
    f = frame_pt
    for x in range(62, w_pt - 40, 61):                 # juntas de bloques
        for y0 in (1.5, h_pt - f - 1):
            d.line([x * k, y0 * k, (x + rng.randint(-3, 3)) * k,
                    (y0 + f) * k], fill=(16, 12, 10, 190), width=int(1.4 * k))
    for y in range(66, h_pt - 44, 64):
        for x0 in (1.5, w_pt - f - 1):
            d.line([x0 * k, y * k, (x0 + f) * k,
                    (y + rng.randint(-3, 3)) * k],
                   fill=(16, 12, 10, 190), width=int(1.4 * k))

    inset = f * k
    inner = [inset, inset, W - inset, H - inset]
    imask = rmask(inner, 11 * k)
    slab = textured((W, H), (36, 44, 70), seed=23, amount=0.20)
    yy = np.linspace(1.14, 0.82, H)[:, None, None]
    xx = (1 - 0.16 * np.abs(np.linspace(-1, 1, W))[None, :, None] ** 2)
    slab = Image.fromarray(np.clip(
        np.asarray(slab).astype(float) * yy * xx, 0, 255).astype(np.uint8))
    sd = ImageDraw.Draw(slab)
    # losas grandes y calladas, sin rejilla de celdas quemada (el paso de
    # celda lo manda el layout y las celdas las dibuja el código)
    for x in range(f + 72, w_pt - f, 72):
        sd.line([x * k, f * k, x * k, (h_pt - f) * k],
                fill=(18, 22, 38), width=int(1.0 * k))
        sd.line([(x + 1) * k, f * k, (x + 1) * k, (h_pt - f) * k],
                fill=(52, 62, 92), width=max(1, k // 2))
    for y in range(f + 76, h_pt - f, 76):
        sd.line([f * k, y * k, (w_pt - f) * k, y * k],
                fill=(18, 22, 38), width=int(1.0 * k))
        sd.line([f * k, (y + 1) * k, (w_pt - f) * k, (y + 1) * k],
                fill=(52, 62, 92), width=max(1, k // 2))
    for _ in range(900):
        x = rng.uniform(f + 2, w_pt - f - 2) * k
        y = rng.uniform(f + 2, h_pt - f - 2) * k
        r = rng.uniform(0.35, 0.9) * k
        sd.ellipse([x - r, y - r, x + r, y + r],
                   fill=(120, 140, 190) if rng.random() < 0.4 else (14, 17, 30))
    img.paste(slab.convert("RGBA"), (0, 0), imask)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(inner, radius=11 * k,
                                         outline=(2, 3, 8, 235),
                                         width=int(7 * k))
    sh = sh.filter(ImageFilter.GaussianBlur(int(3.5 * k)))
    sh.putalpha(Image.composite(sh.getchannel("A"),
                                Image.new("L", (W, H), 0), imask))
    img.alpha_composite(sh)

    d = ImageDraw.Draw(img)
    d.rounded_rectangle([inset - 1.5 * k, inset - 1.5 * k,
                         W - inset + 1.5 * k, H - inset + 1.5 * k],
                        radius=12 * k, outline=GOLD_DK + (255,),
                        width=int(2.4 * k))
    d.rounded_rectangle([inset - 1.5 * k, inset - 1.5 * k,
                         W - inset + 1.5 * k, H - inset + 1.5 * k],
                        radius=12 * k, outline=GOLD + (255,),
                        width=int(1.4 * k))
    d.rounded_rectangle([3.5 * k, 3.5 * k, W - 3.5 * k, H - 3.5 * k],
                        radius=16 * k, outline=GOLD + (200,), width=int(1.0 * k))
    d.rounded_rectangle(outer, radius=18 * k, outline=(12, 9, 8, 255),
                        width=int(1.8 * k))
    hi = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(hi).rounded_rectangle(
        [2.5 * k, 2.5 * k, W - 2.5 * k, H - 2.5 * k], radius=17 * k,
        outline=(255, 226, 178, 190), width=int(1.4 * k))
    a = np.asarray(hi.getchannel("A")).astype(float)
    a *= np.linspace(1, 0, H)[:, None] ** 1.6
    hi.putalpha(Image.fromarray(a.astype(np.uint8)))
    img.alpha_composite(hi)
    d = ImageDraw.Draw(img)

    def stud(x, y):
        _diamond(d, x * k, y * k, 4.2 * k, (24, 18, 14, 255), hi=False)
        _diamond(d, x * k, y * k, 2.6 * k, GOLD + (255,))
    for x in range(44, w_pt - 36, 30):
        stud(x, f / 2 + 0.5); stud(x, h_pt - f / 2 - 0.5)
    for y in range(44, h_pt - 36, 30):
        stud(f / 2 + 0.5, y); stud(w_pt - f / 2 - 0.5, y)
    inlay = [(196, 54, 34), (30, 140, 190), (46, 150, 62), (142, 66, 205)]
    for (cx, cy), c in zip([(f, f), (w_pt - f, f), (w_pt - f, h_pt - f),
                            (f, h_pt - f)], inlay):
        x, y, r = cx * k, cy * k, 9.5 * k
        d.ellipse([x - r, y - r + 1.5 * k, x + r, y + r + 1.5 * k],
                  fill=(0, 0, 0, 160))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(150, 114, 58, 255),
                  outline=(52, 38, 16, 255), width=int(1.0 * k))
        d.ellipse([x - r * .82, y - r * .82, x + r * .82, y + r * .82],
                  fill=(216, 178, 104, 255))
        _diamond(d, x, y, r * 0.66, c + (255,))
        d.ellipse([x - r * .3, y - r * .44, x - r * .08, y - r * .22],
                  fill=(255, 255, 255, 235))
    for _ in range(170):                       # musgo discreto, más abajo
        edge = rng.random()
        if edge < 0.45:
            x, y = rng.uniform(3, w_pt - 3), h_pt - rng.uniform(2, f)
        elif edge < 0.65:
            x, y = rng.uniform(3, w_pt - 3), rng.uniform(2, f - 2)
        elif edge < 0.83:
            x, y = rng.uniform(2, f - 2), rng.uniform(3, h_pt - 3)
        else:
            x, y = w_pt - rng.uniform(2, f - 2), rng.uniform(3, h_pt - 3)
        r = rng.uniform(1, 3.2) * k
        d.ellipse([x * k - r, y * k - r * .6, x * k + r, y * k + r * .6],
                  fill=rng.choice([(66, 98, 52), (88, 122, 66), (48, 78, 44)])
                  + (rng.randint(50, 125),))
    img.putalpha(Image.composite(img.getchannel("A"),
                                 Image.new("L", (W, H), 0), omask))
    return img.resize((w_pt * scale, h_pt * scale), Image.LANCZOS)


# ------------------------------------------------------------------ grietas
# Coordenadas normalizadas: (0,0) centro del retrato, r=1 el círculo
# interior del medallón. Cada grieta principal nace en el borde y camina
# hacia adentro con quiebros; las etapas muestran más grietas, más largas
# y más encendidas. Determinista (semillas fijas): la red es LA MISMA en
# las tres etapas, así el cristal se rompe progresivamente y no "salta".

MAINS = [   # (ángulo de nacimiento°, largo en radios, etapa en que entra)
    (215, 1.05, 1),    # abajo a la izquierda, la primera
    (-25, 0.95, 1),    # derecha arriba
    (95, 0.85, 1),     # abajo
    (160, 0.90, 2),
    (35, 0.80, 2),
    (-95, 0.78, 2),    # arriba
    (275, 0.70, 3),
    (130, 0.66, 3),
]
# fracción del camino visible por etapa (para las que ya entraron)
REACH = {1: 0.55, 2: 0.80, 3: 1.0}


def _walk(rng, pos, ang, length, pull=None, step=0.05, jitter=0.42):
    pts, p, a, gone = [pos], pos, ang, 0.0
    while gone < length:
        a += rng.uniform(-jitter, jitter)
        if pull is not None:                   # tirar hacia el centro
            to = math.atan2(pull[1] - p[1], pull[0] - p[0])
            diff = (to - a + math.pi) % math.tau - math.pi
            a += diff * 0.22
        st = step * rng.uniform(0.7, 1.3)
        p = (p[0] + st * math.cos(a), p[1] + st * math.sin(a))
        pts.append(p)
        gone += st
    return pts


def crack_network():
    """[(puntos, etapa_que_entra, fracción_donde_nace, es_rama, padre)]"""
    out = []
    for i, (deg, length, stage) in enumerate(MAINS):
        rng = random.Random(4000 + i * 37)
        th = math.radians(deg)
        start = (0.995 * math.cos(th), 0.995 * math.sin(th))
        # hacia un punto corrido del centro: ninguna cruza la cara de frente
        target = (0.18 * math.cos(th + 1.9), 0.18 * math.sin(th + 1.9))
        pts = _walk(rng, start, th + math.pi + rng.uniform(-0.25, 0.25),
                    length, pull=target)
        out.append((pts, stage, 0.0, False, i))
        for j, frac in enumerate((0.28, 0.52, 0.76)):
            brng = random.Random(7000 + i * 131 + j * 17)
            idx = min(len(pts) - 2, int(frac * (len(pts) - 1)))
            base = math.atan2(pts[idx + 1][1] - pts[idx][1],
                              pts[idx + 1][0] - pts[idx][0])
            side = 1 if (i + j) % 2 == 0 else -1
            bpts = _walk(brng, pts[idx],
                         base + side * brng.uniform(0.55, 1.05),
                         brng.uniform(0.14, 0.26), step=0.04, jitter=0.5)
            out.append((bpts, stage, frac, True, i))
            if j == 1:                         # ramita de la rama del medio
                mid = bpts[len(bpts) // 2]
                out.append((_walk(brng, mid, base - side * 0.4, 0.10,
                                  step=0.035, jitter=0.5),
                            stage, frac + 0.12, True, i))
    return out


def _stroke(d, pts, w0, color, taper=0.75):
    n = len(pts) - 1
    for i in range(n):
        w = max(1.0, w0 * (1 - taper * i / max(1, n)))
        d.line([pts[i], pts[i + 1]], fill=color, width=round(w))
        r = w / 2
        d.ellipse([pts[i][0] - r, pts[i][1] - r, pts[i][0] + r,
                   pts[i][1] + r], fill=color)


def make_cracks(stage, size=768):
    s = 2
    n = size * s
    c = n / 2
    r_in = n * 0.432                           # círculo del medallón 0.3.0
    heat = {1: 0.85, 2: 0.95, 3: 1.0}[stage]   # cuánto se enciende
    paths = []
    for pts, born, frac, branch, _ in crack_network():
        if born > stage:
            continue
        reach = REACH[stage] if born < stage or stage == 3 else \
            {1: 0.55, 2: 0.62}[stage]
        if frac > reach:
            continue
        if branch:                             # la rama crece con la etapa
            keep = min(1.0, 0.45 + 0.55 * (stage - born + 1) / 2)
            pts = pts[:max(2, round(len(pts) * keep))]
        else:
            pts = pts[:max(2, round(len(pts) * reach))]
        paths.append(([(c + x * r_in, c + y * r_in) for x, y in pts], branch))

    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    if stage == 3:                             # velo violeta: cristal a punto
        yy, xx = np.mgrid[0:n, 0:n].astype(float)
        r = np.hypot(xx - c, yy - c) / r_in
        a = np.clip((r - 0.45) / 0.55, 0, 1) ** 1.5 * 62 * (r <= 1)
        veil = np.zeros((n, n, 4), np.uint8)
        veil[:, :, :3] = (120, 60, 220)
        veil[:, :, 3] = a.astype(np.uint8)
        img.alpha_composite(Image.fromarray(veil))
    glow = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for pts, branch in paths:
        _stroke(gd, pts, (12 if branch else 20) * s,
                (150, 70, 255, round(200 * heat)))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(9 * s)))
    d = ImageDraw.Draw(img)
    for pts, branch in paths:                  # surco oscuro: se lee sobre
        _stroke(d, pts, (6.0 if branch else 9.5) * s, (24, 10, 48, 230))
    for pts, branch in paths:                  # animales claros y oscuros
        _stroke(d, pts, (3.8 if branch else 6.2) * s,
                (168, 92, 255, round(255 * heat)))
    for pts, branch in paths:
        _stroke(d, pts, (1.8 if branch else 3.0) * s,
                (240, 222, 255, round(255 * heat)))
    for pts, branch in paths:                  # chispa donde nace cada una
        if not branch:
            x, y = pts[0]
            r = (8 + 4 * stage) * s
            sp = Image.new("RGBA", (n, n), (0, 0, 0, 0))
            ImageDraw.Draw(sp).ellipse([x - r, y - r, x + r, y + r],
                                       fill=(210, 160, 255, round(200 * heat)))
            img.alpha_composite(sp.filter(ImageFilter.GaussianBlur(5 * s)))
    mask = Image.new("L", (n, n), 0)           # nunca fuera del medallón
    ImageDraw.Draw(mask).ellipse([c - r_in * 1.005, c - r_in * 1.005,
                                  c + r_in * 1.005, c + r_in * 1.005], fill=255)
    img.putalpha(Image.composite(img.getchannel("A"),
                                 Image.new("L", (n, n), 0), mask))
    return img.resize((size, size), Image.LANCZOS)


# ------------------------------------------------------------------- shards

def make_shard(seed, size=192, tall=1.0):
    """Punta de cristal violeta quebrada: facetas largas, base rota, sin
    sombra con offset (rota en código)."""
    s = 3
    n = size * s
    rng = random.Random(seed)
    j = lambda a=0.03: rng.uniform(-a, a)
    # silueta: punta arriba, hombros, cuerpo que se estrecha y base quebrada
    tip = (0.53 + j(), 0.035)
    ur, ul = (0.79 + j(), 0.27 + j()), (0.25 + j(), 0.25 + j())
    mr, ml = (0.72 + j(), 0.60 + j()), (0.20 + j(), 0.58 + j())
    br, bm, bl = (0.60, 0.90 + j()), (0.47 + j(), 0.82), (0.33, 0.96)
    spine_top = (0.51, 0.24)          # donde nacen las facetas del cuerpo
    spine_mid = (0.48 + j(0.02), 0.59)
    left_in, right_in = (0.37, 0.26), (0.65, 0.28)
    P = lambda q: (q[0] * n, (0.5 + (q[1] - 0.5) * tall) * n)
    outline = [tip, ur, mr, br, bm, bl, ml, ul]
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    glow = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    ImageDraw.Draw(glow).polygon([P(q) for q in outline],
                                 fill=(150, 80, 255, 165))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(8 * s)))
    body = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(body)
    facets = [  # (puntos, color) — luz de arriba a la izquierda
        ([tip, ul, left_in], (122, 66, 224)),
        ([tip, left_in, spine_top], (196, 150, 255)),
        ([tip, spine_top, right_in], (158, 98, 250)),
        ([tip, right_in, ur], (84, 40, 178)),
        ([ul, ml, (0.35, 0.58), left_in], (92, 46, 196)),
        ([left_in, (0.35, 0.58), spine_mid, spine_top], (172, 118, 255)),
        ([spine_top, spine_mid, (0.61, 0.60), right_in], (132, 74, 232)),
        ([right_in, (0.61, 0.60), mr, ur], (66, 30, 152)),
        ([ml, bl, (0.40, 0.88), (0.35, 0.58)], (74, 34, 168)),
        ([(0.35, 0.58), (0.40, 0.88), bm, spine_mid], (148, 92, 242)),
        ([spine_mid, bm, br, (0.61, 0.60)], (104, 54, 206)),
        ([(0.61, 0.60), br, mr], (56, 24, 132)),
    ]
    for pts, col in facets:
        d.polygon([P(q) for q in pts], fill=col + (255,))
    # degradado: la punta enciende, la base se hunde
    yy = np.linspace(1.22, 0.78, n)[:, None, None]
    a = np.asarray(body).astype(float)
    a[:, :, :3] = np.clip(a[:, :, :3] * yy, 0, 255)
    body = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(body)
    for pts, _ in facets:                     # filos entre facetas
        d.line([P(q) for q in pts] + [P(pts[0])],
               fill=(232, 210, 255, 190), width=2 * s)
    for _ in range(9):                        # vetas internas del cristal
        x = rng.uniform(0.30, 0.68)
        y0 = rng.uniform(0.18, 0.45)
        d.line([P((x, y0)), P((x + j(0.05), y0 + rng.uniform(0.15, 0.38)))],
               fill=(240, 226, 255, rng.randint(70, 150)), width=s)
    d.polygon([P(q) for q in outline], outline=(242, 228, 255, 255),
              width=3 * s)
    d.line([P(tip), P(ul)], fill=(255, 250, 255, 255), width=4 * s)
    img.alpha_composite(body)
    x, y = P((0.46, 0.30))                    # destello en la faceta clara
    r = 8 * s
    sp = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    ImageDraw.Draw(sp).ellipse([x - r, y - r, x + r, y + r],
                               fill=(248, 240, 255, 240))
    img.alpha_composite(sp.filter(ImageFilter.GaussianBlur(4 * s)))
    return img.resize((size, size), Image.LANCZOS)


# -------------------------------------------------------------------- lámina

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def label(d, xy, txt, n=26):
    d.text(xy, txt, font=ImageFont.truetype(FB, n), fill=(250, 238, 214),
           anchor="mm")


def inspection(icon, panel, cracks, shards):
    W, H = 1840, 1560
    img = Image.new("RGB", (W, H), (26, 26, 36))
    d = ImageDraw.Draw(img)
    label(d, (W // 2, 36), "Borikén 0.4.0 — arte: icono, gemas a celda "
          "nueva, grietas", 34)
    img.paste(icon.resize((560, 560), Image.LANCZOS), (30, 80))
    label(d, (310, 668), "icono 1024 (a 560)")
    x = 630
    for px in (180, 120, 60, 40):              # tamaños reales, sin ampliar
        img.paste(icon.resize((px, px), Image.LANCZOS), (x, 80))
        label(d, (x + px // 2, 80 + px + 26), f"{px}px", 22)
        x += px + 34
    heart = Image.open(XC / "heart.imageset" / "heart.png")
    bg = Image.new("RGB", (300, 300), (10, 34, 44))
    bg.paste(heart.resize((300, 300), Image.LANCZOS), (0, 0),
             heart.resize((300, 300), Image.LANCZOS))
    img.paste(bg, (1170, 80))
    label(d, (1320, 408), "heart.png del juego", 22)
    p = panel.copy(); p.thumbnail((330, 560))
    img.paste(p, (1510, 80), p)
    label(d, (1670, 668), "panel 1164x1524", 22)
    # gemas a los px exactos de una celda de 61 pt @3x (sprite 176 px),
    # sobre el interior del panel, con roca y raíces
    label(d, (620, 740), "gemas SIN tocar, a 176 px = sprite de celda "
          "61 pt @3x (lienzo 192)")
    strip = Image.new("RGB", (7 * 196, 196), (36, 44, 70))
    for i, name in enumerate(("gem0", "gem1", "gem2", "gem3", "gem4",
                              "rock", "roots")):
        g = Image.open(XC / f"{name}.imageset" / f"{name}.png")
        if name == "roots":
            under = Image.open(XC / "gem4.imageset" / "gem4.png") \
                .resize((176, 176), Image.LANCZOS)
            strip.paste(under, (i * 196 + 10, 10), under)
            g = g.resize((198, 198), Image.LANCZOS)   # 1.08 de celda
            strip.paste(g, (i * 196 - 1, -1), g)
        else:
            g = g.resize((176, 176), Image.LANCZOS)
            strip.paste(g, (i * 196 + 10, 10), g)
    img.paste(strip, (30, 770))
    # grietas sobre un retrato real, a 340 px
    label(d, (620, 1020), "cracks1/2/3 sobre enemy1 (75 / 50 / 25%) + shards")
    enemy = Image.open(XC / "enemy1.imageset" / "enemy1.png") \
        .resize((340, 340), Image.LANCZOS)
    for i, stage in enumerate((0, 1, 2, 3)):
        cell = Image.new("RGB", (340, 340), (18, 20, 34))
        cell.paste(enemy, (0, 0), enemy)
        if stage:
            cr = cracks[stage].resize((340, 340), Image.LANCZOS)
            cell.paste(cr, (0, 0), cr)
        img.paste(cell, (30 + i * 360, 1050))
        label(d, (200 + i * 360, 1420),
              "sano" if not stage else f"cracks{stage}", 22)
    for i, sh in enumerate(shards):
        img.paste(sh, (1500 + i * 170, 1100), sh)
        small = sh.resize((48, 48), Image.LANCZOS)
        img.paste(small, (1500 + i * 170, 1330), small)
    label(d, (1670, 1420), "shard1/2", 22)
    return img


def main():
    icon = make_icon()
    emit("icon-1024", icon)
    icon.save(CON / "boriken-040-icono-final-coqui-corazon-del-juego.png",
              optimize=True)
    panel = make_panel()
    emit("panel", panel)  # sin paleta: 256 colores se comía las gemas de esquina
    cracks = {st: make_cracks(st) for st in (1, 2, 3)}
    for st, im in cracks.items():
        emit(f"cracks{st}", im)
    shards = [make_shard(41), make_shard(97, tall=0.82)]
    for i, im in enumerate(shards, 1):
        emit(f"shard{i}", im)
    inspection(icon, panel, cracks, shards).save(ROOT / "preview-040-arte.png")
    for fname, (local, size, dims, mode) in sorted(TARGETS.items()):
        print(f"{fname:16} {dims[0]}x{dims[1]:<6} {mode:5} {size:>9,} bytes")
    print("Lámina: preview-040-arte.png")
    print("Antes de subir: python3 tools/make_assets_b64.py")


if __name__ == "__main__":
    main()
