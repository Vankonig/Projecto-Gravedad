#!/usr/bin/env python3
"""Borikén 0.8.0 — procesa las hojas generadas (croma magenta) a PNG con alfa.
Marcos: centrados por el hueco interior; apertura = 600 en lienzo 1152x1024.
Retrato DEBAJO centrado, diámetro recomendado 680 (grande) / 340 (juego).
Checks: procedurales (piedra+oro), supersample x4.
No toca código Swift ni Assets.xcassets: solo concepts/0.8.0/."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from pathlib import Path

ROOT = Path(__file__).resolve().parent
F = ROOT / "fuentes"
HOJA1 = F / "media-generation-mobile-game-ui-asset-sheet-exa-0-b03574b0-59c2-4941-a9b9-04bfa0597c65.webp"
HOJA2 = F / "media-generation-use-the-first-image-only-as-th-0-fdf4d379-0fa2-40ef-9302-8fd091e87f2a.webp"
HOJA_CAONA = F / "media-generation-use-the-first-image-as-the-exa-0-f188822e-6c9b-4fe9-97ca-c0d56e40f789.webp"
HOJA_PANEL = F / "media-generation-use-the-first-image-only-as-th-0-a19dfb94-a89c-46bb-851c-b61d72e31f59.webp"

def key_magenta(im):
    """RGBA con alfa por dominancia magenta + despill."""
    a = np.asarray(im.convert("RGB")).astype(np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = np.minimum(r, b) - g                      # alto solo en magenta
    alpha = np.clip(1.0 - (m - 35) / 110.0, 0, 1)
    # despill: donde hay magenta, baja r/b hacia g
    spill = np.clip((m - 20) / 140.0, 0, 1)[..., None]
    rgb = a.astype(np.float32)
    rgb[..., 0] = rgb[..., 0] * (1 - spill[..., 0]) + g * spill[..., 0]
    rgb[..., 2] = rgb[..., 2] * (1 - spill[..., 0]) + g * spill[..., 0]
    out = np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype(np.uint8)
    return Image.fromarray(out, "RGBA"), m > 90

def segments(mask1d, min_gap=25):
    """Tramos True separados por huecos >= min_gap."""
    segs, start, gap = [], None, 0
    for i, v in enumerate(mask1d):
        if v:
            if start is None: start = i
            gap = 0
        elif start is not None:
            gap += 1
            if gap >= min_gap:
                segs.append((start, i - gap + 1)); start = None; gap = 0
    if start is not None: segs.append((start, len(mask1d)))
    return segs

def pieces_row(path, n):
    im, mag = key_magenta(Image.open(path))
    cols = segments((~mag).any(axis=0))
    assert len(cols) == n, (path, cols)
    out = []
    for x0, x1 in cols:
        sub = (~mag)[:, x0:x1]
        ys = np.where(sub.any(axis=1))[0]
        out.append((im.crop((x0, ys.min(), x1, ys.max() + 1)),
                    mag[ys.min():ys.max() + 1, x0:x1]))
    return out

def hole(crop_mag):
    """Centro y diámetro del hueco magenta interior (escaneo por el centro)."""
    h, w = crop_mag.shape
    row = crop_mag[h // 2]
    runs = segments(row, min_gap=5)
    x0, x1 = max(runs, key=lambda s: s[1] - s[0])   # tramo central = hueco
    cx, dx = (x0 + x1) / 2, x1 - x0
    col = crop_mag[:, int(cx)]
    runs = segments(col, min_gap=5)
    y0, y1 = max(runs, key=lambda s: s[1] - s[0])
    return cx, (y0 + y1) / 2, (dx + (y1 - y0)) / 2

def place_frame(crop, mag, size=(1152, 1024), opening=600):
    cx, cy, d = hole(mag)
    scale = opening / d
    nw, nh = round(crop.width * scale), round(crop.height * scale)
    big = crop.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    canvas.alpha_composite(big, (round(size[0] / 2 - cx * scale),
                                 round(size[1] / 2 - cy * scale)))
    # perfora el hueco exacto (quita enredaderas que invadan el centro)
    a = np.asarray(canvas).copy()
    yy, xx = np.mgrid[0:size[1], 0:size[0]]
    dist = np.hypot(xx - size[0] / 2 + .5, yy - size[1] / 2 + .5)
    a[..., 3] = np.where(dist < opening / 2 - 2, 0, a[..., 3])
    return Image.fromarray(a), (crop.width, crop.height, round(d))

def fit_center(crop, size=1024, margin=14):
    s = (size - 2 * margin) / max(crop.width, crop.height)
    nw, nh = round(crop.width * s), round(crop.height * s)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.alpha_composite(crop.resize((nw, nh), Image.LANCZOS),
                           ((size - nw) // 2, (size - nh) // 2))
    return canvas

def save_pair(img, folder, name, game=512):
    img.save(ROOT / folder / f"{name}-grande.png")
    g = game if isinstance(game, tuple) else (game, game)
    img.resize(g, Image.LANCZOS).save(ROOT / folder / f"{name}.png")
    print(name, "grande", img.size, "juego", game)

# ---- 1. Marcos x5 -------------------------------------------------------
nombres = ["marco-juey", "marco-guaba", "marco-culebron"]
for (crop, mag), name in zip(pieces_row(HOJA1, 3), nombres):
    img, nat = place_frame(crop, mag); save_pair(img, "marcos", name, game=(576, 512))
    print("  nativo", nat)
for (crop, mag), name in zip(pieces_row(HOJA2, 2), ["marco-mucaro", "marco-sapo"]):
    img, nat = place_frame(crop, mag); save_pair(img, "marcos", name, game=(576, 512))
    print("  nativo", nat)

# ---- 2. Caona x3 --------------------------------------------------------
for (crop, mag), name in zip(pieces_row(HOJA_CAONA, 3),
                             ["caona-normal", "caona-dolor", "caona-celebra"]):
    save_pair(fit_center(crop), "caona", name)
    print("  nativo", crop.size)

# ---- 4. Panel + botones -------------------------------------------------
im, mag = key_magenta(Image.open(HOJA_PANEL))
_a = np.asarray(im).astype(np.float32)
_a[..., 3] = np.clip((_a[..., 3] / 255 - 0.30) / 0.70, 0, 1) * 255
im = Image.fromarray(_a.astype(np.uint8))
cols = segments((~mag).any(axis=0)); assert len(cols) == 2, cols
def crop_bbox(x0, x1, y0=0, y1=None):
    sub = (~mag)[y0:y1, x0:x1]
    ys, xs = np.where(sub)
    return im.crop((x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1))
panel = crop_bbox(*cols[0])
panel.resize((768, round(768 * panel.height / panel.width)),
             Image.LANCZOS).save(ROOT / "panel" / "panel-piedra.png")
print("panel-piedra", panel.size, "-> 768x", round(768 * panel.height / panel.width))
rows = segments((~mag)[:, cols[1][0]:cols[1][1]].any(axis=1)); assert len(rows) == 2
for (y0, y1), name in zip(rows, ["boton-piedra", "boton-piedra-activo"]):
    btn = crop_bbox(cols[1][0], cols[1][1], y0, y1)
    canvas = Image.new("RGBA", (1024, 432), (0, 0, 0, 0))
    s = min(1000 / btn.width, 408 / btn.height)
    nw, nh = round(btn.width * s), round(btn.height * s)
    canvas.alpha_composite(btn.resize((nw, nh), Image.LANCZOS),
                           ((1024 - nw) // 2, (432 - nh) // 2))
    canvas.save(ROOT / "panel" / f"{name}.png")
    print(name, "nativo", btn.size, "-> 1024x432")

# ---- 3. Checks procedurales --------------------------------------------
def check(kind, size=1024):
    S = size * 2
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c, R = S / 2, S * 0.46
    # disco de piedra con degradado radial + grano
    yy, xx = np.mgrid[0:S, 0:S]
    dist = np.hypot(xx - c, yy - c) / R
    rng = np.random.default_rng(7)
    grain = rng.normal(0, 7, (S // 8, S // 8)).repeat(8, 0).repeat(8, 1)[:S, :S]
    base = np.zeros((S, S, 4), np.float32)
    tone = 62 - 34 * np.clip(dist, 0, 1) + grain
    base[..., 0], base[..., 1], base[..., 2] = tone * 1.12, tone * .94, tone * .78
    base[..., 3] = np.where(dist <= 1, 255, 0)
    img.alpha_composite(Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)))
    d = ImageDraw.Draw(img)
    gold, gold_l = (206, 164, 92, 255), (246, 216, 154, 255)
    violet = (168, 92, 255, 255)
    if kind == "caos":   # filo violeta exterior con resplandor
        glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([c - R, c - R, c + R, c + R],
                                     outline=violet, width=int(S * .045))
        img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(S * .02)))
        d = ImageDraw.Draw(img)
        d.ellipse([c - R, c - R, c + R, c + R], outline=violet, width=int(S * .028))
    d.ellipse([c - R * .93, c - R * .93, c + R * .93, c + R * .93],
              outline=gold, width=int(S * .022))
    d.ellipse([c - R * .80, c - R * .80, c + R * .80, c + R * .80],
              outline=(0, 0, 0, 110), width=int(S * .012))   # surco tallado
    pts = [(c - R * .46, c + R * .02), (c - R * .14, c + R * .36),
           (c + R * .52, c - R * .40)]
    wdt = int(S * .105)
    if kind == "vacio":
        d.line(pts, fill=(12, 10, 8, 170), width=wdt, joint="curve")
        for p in pts: d.ellipse([p[0] - wdt/2, p[1] - wdt/2, p[0] + wdt/2, p[1] + wdt/2],
                                fill=(12, 10, 8, 170))
    else:
        glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.line(pts, fill=(52, 200, 96, 120), width=int(wdt * 1.5), joint="curve")
        img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(S * .018)))
        d = ImageDraw.Draw(img)
        for col, w in [((10, 46, 20, 255), int(wdt * 1.28)),
                       ((30, 152, 72, 255), wdt),
                       ((104, 214, 132, 255), int(wdt * .5))]:
            d.line(pts, fill=col, width=w, joint="curve")
            for p in (pts[0], pts[2]):
                d.ellipse([p[0] - w/2, p[1] - w/2, p[0] + w/2, p[1] + w/2], fill=col)
    # remaches de oro
    for ang in range(0, 360, 60):
        x = c + R * .865 * np.cos(np.radians(ang + 30))
        y = c + R * .865 * np.sin(np.radians(ang + 30))
        r = S * .016
        d.ellipse([x - r, y - r, x + r, y + r], fill=gold_l, outline=gold)
    return img.resize((size, size), Image.LANCZOS)

for kind, name in [("verde", "check-verde"), ("caos", "check-caos"),
                   ("vacio", "check-vacio")]:
    save_pair(check(kind), "checks", name, game=256)
print("OK")
