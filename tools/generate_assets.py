#!/usr/bin/env python3
"""
Proyecto Gravedad (Vankonig Studios) - generador de arte y sonido 100% original.

Todo se dibuja por procedimiento con PIL (gemas facetadas, caverna minera,
panel de piedra, destello e icono) y todo el audio se sintetiza con la
libreria estandar (senos, armonicos, ruido filtrado y envolventes).
No se usa ningun asset, nombre ni arte de ningun otro juego.

Uso:  python3 tools/generate_assets.py
Genera:
  ProyectoGravedad/Assets.xcassets/...  (PNG + Contents.json + AppIcon)
  ProyectoGravedad/Sounds/*.wav
  AssetsBase64/*.b64   (1a linea = ruta destino relativa al repo)
  preview-tablero.png  (composicion tipo pantalla de iPhone)
y verifica que cada .b64 decodifica byte a byte (sha256) al binario correcto.
"""
import base64
import hashlib
import json
import math
import random
import struct
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "ProyectoGravedad"
XCASSETS = APP / "Assets.xcassets"
SOUNDS = APP / "Sounds"
B64DIR = ROOT / "AssetsBase64"

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# ---------------------------------------------------------------- utilidades

def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def rgba(c, a=255):
    return (c[0], c[1], c[2], a)


WHITE = (255, 255, 255)
BLACK = (0, 0, 0)


def vertical_gradient(size, stops):
    """stops: [(pos0a1, color), ...] -> imagen RGB."""
    w, h = size
    col = Image.new("RGB", (1, h))
    px = col.load()
    for y in range(h):
        t = y / max(1, h - 1)
        for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
            if p0 <= t <= p1:
                px[0, y] = mix(c0, c1, (t - p0) / max(1e-6, p1 - p0))
                break
        else:
            px[0, y] = stops[-1][1]
    return col.resize((w, h))


_radial_cache = {}


def radial_mask(size=256, power=2.0):
    key = (size, power)
    if key not in _radial_cache:
        m = Image.new("L", (size, size), 0)
        px = m.load()
        c = (size - 1) / 2
        for y in range(size):
            for x in range(size):
                d = math.hypot(x - c, y - c) / c
                px[x, y] = round(255 * max(0.0, 1.0 - d) ** power)
        _radial_cache[key] = m
    return _radial_cache[key]


def add_glow(img, cx, cy, radius, color, alpha, power=2.0):
    d = max(2, int(radius * 2))
    mask = radial_mask(256, power).resize((d, d), Image.BILINEAR)
    mask = mask.point(lambda v: v * alpha // 255)
    layer = Image.new("RGBA", (d, d), rgba(color, 255))
    layer.putalpha(mask)
    img.alpha_composite(layer, (int(cx - radius), int(cy - radius)))


def star_points(cx, cy, r_long, r_short=None, rot=0.0):
    """Estrella de 4 puntas (destello)."""
    if r_short is None:
        r_short = r_long * 0.16
    pts = []
    for i in range(8):
        ang = rot + i * math.pi / 4
        r = r_long if i % 2 == 0 else r_short
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def polygon_mask(size, pts):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return m


class BlendDraw:
    """ImageDraw que MEZCLA el alfa sobre imagenes RGBA.

    PIL solo mezcla alfa al dibujar sobre RGB; sobre RGBA reemplaza el
    canal alfa (un relleno blanco al 6% acabaria blanco solido al pasar
    a RGB). Aqui cada trazo translucido se dibuja en una capa y se
    compone de verdad; los trazos opacos van directos.
    """

    def __init__(self, img):
        self.img = img
        self.direct = draw(img) if img.mode == "RGB" \
            else ImageDraw.Draw(img)

    def __getattr__(self, name):
        target = getattr(self.direct, name)
        if not callable(target) or name.startswith("text") and name != "text":
            return target

        def call(*args, **kwargs):
            colors = [kwargs.get("fill"), kwargs.get("outline")]
            translucent = any(isinstance(c, tuple) and len(c) == 4 and c[3] < 255
                              for c in colors)
            if not translucent or self.img.mode != "RGBA":
                return target(*args, **kwargs)
            layer = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
            result = getattr(ImageDraw.Draw(layer), name)(*args, **kwargs)
            self.img.alpha_composite(layer)
            return result

        return call


def draw(img):
    return BlendDraw(img)


# --------------------------------------------------------------------- gemas
# Color Y forma propios por gema (legibles con daltonismo):
#  0 rubi rojo hexagononal | 1 zafiro azul en gota | 2 esmeralda verde
#  cuadrada escalonada | 3 topacio ambar triangular | 4 amatista violeta rombo
GEMS = [
    dict(name="gem0", base=(204, 26, 52), dark=(70, 3, 20), light=(255, 98, 112),
         fire=(255, 186, 170), center=(0.50, 0.50), glint=(0.355, 0.235),
         pts=[(0.29, 0.11), (0.71, 0.11), (0.91, 0.50),
              (0.71, 0.89), (0.29, 0.89), (0.09, 0.50)]),
    dict(name="gem1", base=(28, 94, 222), dark=(5, 20, 82), light=(94, 180, 255),
         fire=(190, 230, 255), center=(0.50, 0.555), glint=(0.375, 0.315),
         pts=[(0.50, 0.05), (0.61, 0.17), (0.76, 0.33), (0.86, 0.53),
              (0.84, 0.73), (0.71, 0.88), (0.50, 0.93), (0.29, 0.88),
              (0.16, 0.73), (0.14, 0.53), (0.24, 0.33), (0.39, 0.17)]),
    dict(name="gem2", base=(8, 166, 94), dark=(2, 60, 40), light=(84, 232, 162),
         fire=(190, 255, 220), center=(0.50, 0.50), glint=(0.335, 0.225),
         pts=[(0.23, 0.10), (0.77, 0.10), (0.90, 0.23), (0.90, 0.77),
              (0.77, 0.90), (0.23, 0.90), (0.10, 0.77), (0.10, 0.23)]),
    dict(name="gem3", base=(244, 150, 16), dark=(112, 50, 2), light=(255, 208, 76),
         fire=(255, 240, 190), center=(0.50, 0.60), glint=(0.425, 0.30),
         pts=[(0.405, 0.09), (0.595, 0.09), (0.757, 0.445), (0.92, 0.80),
              (0.845, 0.905), (0.50, 0.905), (0.155, 0.905), (0.08, 0.80),
              (0.243, 0.445)]),
    dict(name="gem4", base=(146, 62, 216), dark=(46, 10, 94), light=(208, 142, 255),
         fire=(240, 210, 255), center=(0.50, 0.50), glint=(0.40, 0.27),
         pts=[(0.50, 0.06), (0.68, 0.28), (0.86, 0.50), (0.68, 0.72),
              (0.50, 0.94), (0.32, 0.72), (0.14, 0.50), (0.32, 0.28)]),
]

LIGHT_DIR = (-0.55, -0.835)  # hacia la luz: arriba a la izquierda


def facet_shade(gem, b):
    """b en [-1,1]: negativo -> sombra, positivo -> cara iluminada."""
    if b >= 0:
        c = mix(gem["base"], gem["light"], min(1.0, b * 1.05))
        if b > 0.72:
            c = mix(c, WHITE, (b - 0.72) * 0.9)
        return c
    return mix(gem["base"], gem["dark"], min(1.0, -b * 1.12))


def render_gem(gem, size=256, shadow=True):
    ss = 4 if size <= 300 else 2
    n = size * ss
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    cx, cy = gem["center"]

    def ring(scale, dy=0.0):
        return [((cx + (x - cx) * scale) * n, (cy + (y - cy) * scale + dy) * n)
                for x, y in gem["pts"]]

    outer, mid, table = ring(1.0), ring(0.795), ring(0.565, dy=-0.012)
    k = len(outer)

    if shadow:
        sh = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        ImageDraw.Draw(sh).polygon(
            [(x, y + n * 0.030) for x, y in ring(0.97)], fill=(2, 0, 10, 150))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(n * 0.018)))

    d = draw(img)
    # filo oscuro de la montura/silueta
    d.polygon(ring(1.012), fill=rgba(mix(gem["dark"], BLACK, 0.45)))

    def brightness(p, q):
        dx, dy = q[0] - p[0], q[1] - p[1]
        ln = math.hypot(dx, dy) or 1
        nx, ny = dy / ln, -dx / ln          # normal exterior (giro horario)
        return nx * LIGHT_DIR[0] + ny * LIGHT_DIR[1]

    # dos coronas de facetas; cada cuadrilatero se parte en 2 triangulos
    # con brillo ligeramente distinto para que la piedra "centellee".
    for ring_a, ring_b, lift, split in ((outer, mid, -0.16, 0.20),
                                        (mid, table, 0.10, 0.26)):
        for i in range(k):
            j = (i + 1) % k
            b = brightness(ring_a[i], ring_a[j]) + lift
            d.polygon([ring_a[i], ring_a[j], ring_b[j]],
                      fill=rgba(facet_shade(gem, b)))
            d.polygon([ring_a[i], ring_b[j], ring_b[i]],
                      fill=rgba(facet_shade(gem, b - split if b > -0.2 else b + split * 0.6)))

    # mesa central: degradado diagonal + abanico de facetas internas
    grad = vertical_gradient((n, n), [(0.0, mix(gem["light"], WHITE, 0.16)),
                                       (0.38, gem["light"]),
                                       (0.72, gem["base"]),
                                       (1.0, mix(gem["base"], gem["dark"], 0.55))])
    grad = grad.rotate(24, resample=Image.BILINEAR, expand=False,
                       fillcolor=gem["base"])
    img.paste(grad, (0, 0), polygon_mask((n, n), table))
    d = draw(img)
    center = (cx * n, (cy - 0.012) * n)
    rng = random.Random(gem["name"])
    for i in range(k):
        j = (i + 1) % k
        b = brightness(table[i], table[j])
        if b > 0.15:
            d.polygon([center, table[i], table[j]],
                      fill=(255, 255, 255, int(14 + 40 * b)))
        elif b < -0.15:
            d.polygon([center, table[i], table[j]],
                      fill=rgba(gem["dark"], int(30 - 70 * b)))
    # fuego interno: astillas claras/oscuras recortadas a la mesa
    fire = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fire)
    for _ in range(26):
        x = rng.uniform(0.24, 0.76) * n
        y = rng.uniform(0.24, 0.78) * n
        r = rng.uniform(0.02, 0.085) * n
        a0 = rng.uniform(0, math.tau)
        tri = [(x + r * math.cos(a0 + t), y + r * 0.55 * math.sin(a0 + t))
               for t in (0, 2.2, 4.2)]
        if rng.random() < 0.62:
            fd.polygon(tri, fill=rgba(gem["fire"], rng.randint(28, 95)))
        else:
            fd.polygon(tri, fill=rgba(gem["dark"], rng.randint(30, 80)))
    fire.putalpha(Image.composite(fire.getchannel("A"),
                                  Image.new("L", (n, n), 0),
                                  polygon_mask((n, n), table)))
    img.alpha_composite(fire)
    d = draw(img)

    # reflejo de rebote en la parte baja (luz que vuelve de la piedra)
    low = sorted(table, key=lambda p: -p[1])[:3]
    d.polygon([(cx * n, (cy + 0.10) * n)] + low, fill=rgba(gem["light"], 70))

    # aristas: oscuras en general, hilo de luz donde la cara mira a la luz
    lw = max(2, round(n * 0.0045))
    for r_ in (mid, table):
        d.line(r_ + [r_[0]], fill=rgba(gem["dark"], 175), width=lw, joint="curve")
    for i in range(k):
        d.line([outer[i], table[i]], fill=rgba(gem["dark"], 130), width=lw)
    for r_, gain in ((outer, 0.75), (mid, 0.9), (table, 1.0)):
        for i in range(k):
            j = (i + 1) % k
            b = brightness(r_[i], r_[j])
            if b > 0.28:
                d.line([r_[i], r_[j]],
                       fill=(255, 255, 255, int(235 * gain * min(1.0, b))),
                       width=max(2, round(n * 0.006)))
    d.line(outer + [outer[0]], fill=rgba(mix(gem["dark"], BLACK, 0.35), 200),
           width=max(2, round(n * 0.005)), joint="curve")

    # brillo especular suave + punto caliente + destello
    gx, gy = gem["glint"][0] * n, gem["glint"][1] * n
    spec = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    sd = ImageDraw.Draw(spec)
    sd.ellipse([gx - n * 0.115, gy - n * 0.052, gx + n * 0.115, gy + n * 0.052],
               fill=(255, 255, 255, 165))
    spec = spec.rotate(32, resample=Image.BILINEAR, center=(gx, gy))
    img.alpha_composite(spec.filter(ImageFilter.GaussianBlur(n * 0.014)))
    d = draw(img)
    d.ellipse([gx - n * 0.020, gy - n * 0.020, gx + n * 0.020, gy + n * 0.020],
              fill=(255, 255, 255, 240))
    sx, sy = gx + n * 0.055, gy - n * 0.045
    d.polygon(star_points(sx, sy, n * 0.085), fill=(255, 255, 255, 225))
    d.polygon(star_points(sx, sy, n * 0.045), fill=(255, 255, 255, 255))

    return img.resize((size, size), Image.LANCZOS)


# ----------------------------------------------------------- roca y cristales

def rock_facets(img, silhouette, base, rng, s, light_amt=0.16, count=90,
                rmin=26, rmax=120):
    """Rellena una silueta de roca con poligonos facetados recortados."""
    layer = Image.new("RGBA", img.size, rgba(base))
    d = draw(layer)
    xs = [p[0] for p in silhouette]
    ys = [p[1] for p in silhouette]
    for _ in range(count):
        cx = rng.uniform(min(xs), max(xs))
        cy = rng.uniform(min(ys), max(ys))
        r = rng.uniform(rmin, rmax) * s
        n = rng.randint(4, 6)
        a0 = rng.uniform(0, math.tau)
        pts = [(cx + r * rng.uniform(0.55, 1.15) * math.cos(a0 + i * math.tau / n),
                cy + r * rng.uniform(0.45, 1.0) * math.sin(a0 + i * math.tau / n))
               for i in range(n)]
        t = rng.uniform(-1, 1)
        c = mix(base, WHITE, t * light_amt) if t > 0 else mix(base, BLACK, -t * 0.34)
        d.polygon(pts, fill=rgba(c, rng.randint(120, 235)))
        d.line(pts + [pts[0]], fill=(0, 0, 0, 55), width=max(1, int(1.4 * s)))
    mask = polygon_mask(img.size, silhouette)
    layer.putalpha(mask)
    img.alpha_composite(layer)
    return mask


def crystal_shard(h, w, color, dark, light, s=1):
    """Aguja de cristal con tres caras; punta arriba, base en (w/2, h)."""
    img = Image.new("RGBA", (int(w * 2), int(h)), (0, 0, 0, 0))
    d = draw(img)
    cx = w
    tip = (cx + w * 0.10, 0)
    sh_l, sh_r = (cx - w * 0.52, h * 0.30), (cx + w * 0.55, h * 0.26)
    b_l, b_r = (cx - w * 0.42, h), (cx + w * 0.46, h)
    spine_t, spine_b = (cx + w * 0.02, h * 0.30), (cx - w * 0.02, h)
    d.polygon([tip, sh_l, b_l, spine_b, spine_t], fill=rgba(mix(color, light, 0.35)))
    d.polygon([tip, spine_t, spine_b, b_r, sh_r], fill=rgba(mix(color, dark, 0.42)))
    d.polygon([tip, sh_l, spine_t], fill=rgba(mix(light, WHITE, 0.30)))
    d.polygon([tip, spine_t, sh_r], fill=rgba(color))
    d.line([tip, spine_t, spine_b], fill=(255, 255, 255, 170),
           width=max(1, int(1.6 * s)))
    d.line([sh_l, spine_t, sh_r], fill=rgba(dark, 150), width=max(1, int(1.2 * s)))
    d.line([tip, sh_l, b_l], fill=(255, 255, 255, 120), width=max(1, int(1.2 * s)))
    return img


CRYSTAL_COLORS = [((36, 180, 200), (6, 60, 84), (150, 240, 255)),    # cian
                  ((150, 80, 220), (50, 16, 96), (214, 170, 255)),   # violeta
                  ((28, 190, 130), (4, 70, 48), (150, 255, 210)),    # verde
                  ((240, 170, 50), (120, 66, 6), (255, 226, 150))]   # ambar


def crystal_cluster(img, x, y, scale, rng, s, palette=None, flip=1):
    palette = palette or rng.choice(CRYSTAL_COLORS)
    color, dark, light = palette
    add_glow(img, x, y - 46 * scale * s, 120 * scale * s, color, 66)
    shards = [(-0.62, 0.55, -26), (-0.30, 0.82, -12), (0.0, 1.0, 3),
              (0.32, 0.74, 14), (0.60, 0.46, 28), (0.14, 0.38, -4)]
    for off, hf, ang in shards:
        h = 150 * scale * hf * s * rng.uniform(0.88, 1.12)
        w = h * rng.uniform(0.20, 0.27)
        sh = crystal_shard(h, w, color, dark, light, s)
        sh = sh.rotate(ang * flip, resample=Image.BILINEAR, expand=True,
                       center=(w, h))
        img.alpha_composite(sh, (int(x + off * 95 * scale * s - sh.width / 2),
                                 int(y - sh.height + 8 * s)))
    # destellos pequenos en las puntas
    d = draw(img)
    for _ in range(3):
        px = x + rng.uniform(-70, 70) * scale * s
        py = y - rng.uniform(70, 155) * scale * s
        d.polygon(star_points(px, py, rng.uniform(7, 13) * s),
                  fill=(255, 255, 255, rng.randint(140, 230)))


def stalactite(d, x, w, length, base, s, down=True, y0=0):
    sign = 1 if down else -1
    tip = (x + w * 0.08, y0 + sign * length)
    l, r = (x - w / 2, y0), (x + w / 2, y0)
    m1 = (x - w * 0.20, y0 + sign * length * 0.52)
    m2 = (x + w * 0.24, y0 + sign * length * 0.46)
    spine = (x + w * 0.02, y0 + sign * length * 0.50)
    d.polygon([l, m1, tip, spine, (x, y0)], fill=rgba(mix(base, WHITE, 0.10)))
    d.polygon([(x, y0), spine, tip, m2, r], fill=rgba(mix(base, BLACK, 0.30)))
    d.line([l, m1, tip], fill=(190, 205, 255, 70), width=max(1, int(1.6 * s)))


def lantern(img, x, y, s):
    """Farol de mina colgando de una cadena, con halo ambar."""
    d = draw(img)
    for i in range(int(y / (13 * s)) + 1):          # cadena
        cy = i * 13 * s
        d.ellipse([x - 3.4 * s, cy - 5 * s, x + 3.4 * s, cy + 5 * s],
                  outline=(16, 14, 24, 255), width=max(1, int(2.2 * s)))
    add_glow(img, x, y + 40 * s, 170 * s, (255, 176, 70), 140)
    d = draw(img)
    w, h = 40 * s, 58 * s
    d.polygon([(x - w * 0.72, y + 8 * s), (x, y - 12 * s), (x + w * 0.72, y + 8 * s)],
              fill=(30, 26, 38, 255))                                  # tejadillo
    d.rounded_rectangle([x - w / 2, y + 8 * s, x + w / 2, y + 8 * s + h],
                        radius=7 * s, fill=(255, 196, 96, 255))         # cristal
    add_glow(img, x, y + 8 * s + h / 2, 30 * s, (255, 240, 200), 230, power=1.4)
    d = draw(img)
    d.rounded_rectangle([x - w / 2, y + 8 * s, x + w / 2, y + 8 * s + h],
                        radius=7 * s, outline=(24, 20, 32, 255),
                        width=max(2, int(4 * s)))
    for fx in (-0.25, 0.0, 0.25):                                       # barrotes
        d.line([x + w * fx, y + 9 * s, x + w * fx, y + 7 * s + h],
               fill=(24, 20, 32, 230), width=max(1, int(2.6 * s)))
    d.rounded_rectangle([x - w * 0.62, y + 8 * s + h, x + w * 0.62,
                         y + 16 * s + h], radius=4 * s, fill=(30, 26, 38, 255))


def vignette(img, strength=170, power=1.6):
    w, h = img.size
    mask = radial_mask(256, power).resize((w, h), Image.BILINEAR)
    mask = mask.point(lambda v: strength * (255 - v) // 255)
    layer = Image.new("RGBA", (w, h), (2, 1, 8, 255))
    layer.putalpha(mask)
    img.alpha_composite(layer)


# ------------------------------------------------------------------- fondo

def render_background(w=780, h=1688):
    s = 2
    W, H = w * s, h * s
    rng = random.Random(20261211)
    img = vertical_gradient((W, H), [(0.0, (13, 16, 38)), (0.30, (20, 18, 48)),
                                     (0.62, (16, 13, 38)), (1.0, (8, 7, 20))])
    img = img.convert("RGBA")
    # resplandor lejano de la galeria (cian) y bolsa violeta al fondo
    add_glow(img, W * 0.50, H * 0.26, 470 * s, (34, 120, 150), 92)
    add_glow(img, W * 0.50, H * 0.30, 250 * s, (70, 190, 205), 62)
    add_glow(img, W * 0.16, H * 0.78, 300 * s, (92, 46, 150), 58)
    add_glow(img, W * 0.86, H * 0.66, 280 * s, (26, 110, 110), 52)
    add_glow(img, W * 0.50, H * 1.02, 420 * s, (120, 70, 30), 46)

    # arco lejano de la caverna: silueta clara con borde iluminado
    d = draw(img)
    arch = []
    for i in range(41):
        a = math.pi + i * math.pi / 40
        r = 1 + 0.05 * math.sin(i * 2.7) + rng.uniform(-0.02, 0.02)
        arch.append((W * 0.5 + 318 * s * r * math.cos(a),
                     640 * s + 520 * s * r * math.sin(a)))
    silhouette = [(0, 0), (W, 0), (W, 660 * s)] + arch[::-1] + [(0, 660 * s)]
    rock_facets(img, silhouette, (38, 36, 70), rng, s, count=130, rmax=150)
    d = draw(img)
    d.line(arch, fill=(140, 220, 235, 120), width=3 * s, joint="curve")
    d.line([(x, y + 7 * s) for x, y in arch], fill=(70, 150, 180, 60),
           width=2 * s, joint="curve")

    # estalactitas lejanas dentro del arco
    for _ in range(16):
        x = rng.uniform(0.16, 0.84) * W
        top = 640 * s - 500 * s * math.sqrt(max(0.0, 1 - ((x - W / 2) / (318 * s)) ** 2))
        stalactite(d, x, rng.uniform(22, 54) * s, rng.uniform(60, 190) * s,
                   (44, 44, 82), s, y0=top - 6 * s)

    # paredes laterales en dos planos, con el canto iluminado
    for side in (0, 1):
        for depth, (base, inset, jag) in enumerate(
                [((34, 30, 62), 150, 46), ((20, 17, 40), 78, 34), ((11, 9, 26), 30, 22)]):
            edge = []
            y = -40
            while y < h + 60:
                bulge = 26 * math.sin(y / 260 + side * 2.1 + depth)
                x = inset + bulge + rng.uniform(-jag, jag)
                edge.append(((x if side == 0 else w - x) * s, y * s))
                y += rng.uniform(70, 150)
            wall = ([(-60 * s, -60 * s)] + edge + [(-60 * s, (h + 60) * s)]
                    if side == 0 else
                    [((w + 60) * s, -60 * s)] + edge + [((w + 60) * s, (h + 60) * s)])
            rock_facets(img, wall, base, rng, s, count=110, rmin=20, rmax=105)
            d = draw(img)
            d.line(edge, fill=(165, 190, 240, 66 - depth * 14), width=2 * s,
                   joint="curve")

    # techo y suelo cercanos, casi en silueta
    d = draw(img)
    x = -30
    while x < w + 40:                                    # estalactitas
        wd = rng.uniform(46, 120)
        stalactite(d, (x + wd / 2) * s, wd * s,
                   rng.uniform(70, 250) * (1.25 if x < 130 or x > w - 190 else 0.72) * s,
                   (17, 14, 34), s, y0=-8 * s)
        x += wd * rng.uniform(0.55, 0.85)
    floor = [(-40 * s, (h + 40) * s)]
    x = -40
    while x < w + 60:
        floor.append((x * s, (h - 96 - 44 * math.sin(x / 150) - rng.uniform(0, 34)) * s))
        x += rng.uniform(60, 120)
    floor.append(((w + 40) * s, (h + 40) * s))
    rock_facets(img, floor, (19, 16, 36), rng, s, count=90, rmin=18, rmax=90)
    d = draw(img)
    d.line(floor[1:-1], fill=(170, 195, 245, 62), width=2 * s, joint="curve")
    x = 10
    while x < w:                                         # estalagmitas
        wd = rng.uniform(40, 96)
        if rng.random() < 0.8:
            stalactite(d, x * s, wd * s, rng.uniform(50, 165) * s, (14, 11, 28),
                       s, down=False, y0=(h + 6) * s)
        x += wd * rng.uniform(0.8, 1.5)

    # vetas brillantes en las paredes
    for _ in range(46):
        side = rng.choice((0, 1))
        x = rng.uniform(6, 120)
        x = x if side == 0 else w - x
        y = rng.uniform(180, h - 160)
        c = rng.choice(CRYSTAL_COLORS)[0]
        r = rng.uniform(2.5, 6.5) * s
        add_glow(img, x * s, y * s, r * 5, c, 90)
        d = draw(img)
        d.polygon([(x * s, y * s - r * 1.7), (x * s + r, y * s),
                   (x * s, y * s + r * 1.7), (x * s - r, y * s)],
                  fill=rgba(mix(c, WHITE, 0.45), 235))

    # cristales: esquinas bajas grandes, nichos laterales discretos
    crystal_cluster(img, 86 * s, (h - 34) * s, 1.25, rng, s, CRYSTAL_COLORS[0])
    crystal_cluster(img, (w - 80) * s, (h - 30) * s, 1.15, rng, s,
                    CRYSTAL_COLORS[1], flip=-1)
    crystal_cluster(img, 196 * s, (h - 16) * s, 0.62, rng, s, CRYSTAL_COLORS[3])
    crystal_cluster(img, (w - 202) * s, (h - 14) * s, 0.58, rng, s, CRYSTAL_COLORS[2])
    crystal_cluster(img, 40 * s, 1010 * s, 0.52, rng, s, CRYSTAL_COLORS[1])
    crystal_cluster(img, (w - 38) * s, 790 * s, 0.50, rng, s, CRYSTAL_COLORS[0], flip=-1)
    crystal_cluster(img, (w - 44) * s, 1320 * s, 0.44, rng, s, CRYSTAL_COLORS[3], flip=-1)
    crystal_cluster(img, 46 * s, 560 * s, 0.42, rng, s, CRYSTAL_COLORS[2])

    lantern(img, 82 * s, 150 * s, s)
    lantern(img, (w - 82) * s, 150 * s, s)

    # polvo en suspension
    d = draw(img)
    for _ in range(150):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(0.8, 2.6) * s
        d.ellipse([x - r, y - r, x + r, y + r],
                  fill=(210, 225, 255, rng.randint(26, 120)))
    vignette(img, 165)
    return img.convert("RGB").resize((w, h), Image.LANCZOS)


# -------------------------------------------------------------------- panel

def render_panel(w=600, h=800):
    s = 2
    W, H = w * s, h * s
    rng = random.Random(777)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    outer = [3 * s, 3 * s, W - 3 * s, H - 3 * s]
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle(outer, radius=38 * s, fill=255)
    stone = vertical_gradient((W, H), [(0.0, (86, 76, 108)), (0.12, (62, 54, 84)),
                                       (0.55, (44, 38, 66)), (1.0, (26, 22, 44))])
    img.paste(stone.convert("RGBA"), (0, 0), mask)
    # bloques facetados del marco
    frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rock_facets(frame, [(0, 0), (W, 0), (W, H), (0, H)], (58, 50, 80), rng, s,
                count=150, rmin=16, rmax=74, light_amt=0.22)
    frame.putalpha(mask.point(lambda v: v * 190 // 255))
    img.alpha_composite(frame)

    d = draw(img)
    # juntas entre bloques del marco
    for x in range(96, w - 40, 104):
        for yy in (4, h - 30):
            d.line([x * s, yy * s, (x + rng.randint(-6, 6)) * s, (yy + 26) * s],
                   fill=(8, 6, 16, 165), width=3 * s)
    for y in range(110, h - 50, 116):
        for xx in (4, w - 30):
            d.line([xx * s, y * s, (xx + 26) * s, (y + rng.randint(-6, 6)) * s],
                   fill=(8, 6, 16, 165), width=3 * s)

    # losa interior oscura (sin celdas: las dibuja el codigo)
    inset = 27 * s
    inner = [inset, inset, W - inset, H - inset]
    imask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(imask).rounded_rectangle(inner, radius=24 * s, fill=255)
    slab = vertical_gradient((W, H), [(0.0, (24, 20, 42)), (0.5, (19, 16, 35)),
                                      (1.0, (13, 11, 26))]).convert("RGBA")
    texture = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rock_facets(texture, [(0, 0), (W, 0), (W, H), (0, H)], (21, 18, 38), rng, s,
                count=120, rmin=24, rmax=110, light_amt=0.10)
    slab.alpha_composite(texture)
    td = draw(slab)
    for _ in range(14):                                   # grietas finas
        x, y = rng.uniform(60, w - 60) * s, rng.uniform(60, h - 60) * s
        pts = [(x, y)]
        a = rng.uniform(0, math.tau)
        for _ in range(rng.randint(3, 6)):
            a += rng.uniform(-0.8, 0.8)
            x += rng.uniform(14, 42) * s * math.cos(a)
            y += rng.uniform(14, 42) * s * math.sin(a)
            pts.append((x, y))
        td.line(pts, fill=(4, 3, 10, 120), width=max(1, int(1.4 * s)), joint="curve")
        td.line([(p[0], p[1] + 2 * s) for p in pts], fill=(150, 160, 210, 34),
                width=max(1, s), joint="curve")
    for _ in range(420):                                  # grano de piedra
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(0.7, 1.9) * s
        td.ellipse([x - r, y - r, x + r, y + r],
                   fill=(190, 200, 240, rng.randint(10, 44)) if rng.random() < 0.5
                   else (0, 0, 0, rng.randint(20, 60)))
    img.paste(slab, (0, 0), imask)

    # sombra interior (la losa esta hundida) + luz en el labio inferior
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(inner, radius=24 * s,
                                             outline=(0, 0, 0, 235), width=13 * s)
    shadow = shadow.filter(ImageFilter.GaussianBlur(7 * s))
    shadow.putalpha(Image.composite(shadow.getchannel("A"),
                                    Image.new("L", (W, H), 0), imask))
    img.alpha_composite(shadow)
    d = draw(img)
    d.rounded_rectangle(inner, radius=24 * s, outline=(5, 4, 12, 255), width=3 * s)
    d.rounded_rectangle([inset - 6 * s, inset - 6 * s, W - inset + 6 * s,
                         H - inset + 6 * s], radius=28 * s,
                        outline=(206, 164, 92, 150), width=2 * s)   # filete de laton
    d.rounded_rectangle(outer, radius=38 * s, outline=(10, 8, 20, 255), width=4 * s)
    d.line([outer[0] + 40 * s, outer[1] + 4 * s, outer[2] - 40 * s, outer[1] + 4 * s],
           fill=(215, 225, 255, 130), width=3 * s)                    # luz superior
    d.line([outer[0] + 4 * s, outer[1] + 44 * s, outer[0] + 4 * s, outer[3] - 60 * s],
           fill=(215, 225, 255, 55), width=3 * s)

    # remaches de laton con gema incrustada en las esquinas
    inlay = [(204, 26, 52), (28, 94, 222), (8, 166, 94), (146, 62, 216)]
    for (cx, cy), c in zip([(27, 27), (w - 27, 27), (w - 27, h - 27), (27, h - 27)],
                           inlay):
        x, y, r = cx * s, cy * s, 15 * s
        d.ellipse([x - r, y - r + 3 * s, x + r, y + r + 3 * s], fill=(0, 0, 0, 140))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(150, 116, 62, 255),
                  outline=(52, 38, 16, 255), width=2 * s)
        d.ellipse([x - r * 0.82, y - r * 0.82, x + r * 0.82, y + r * 0.82],
                  fill=(206, 170, 98, 255))
        d.polygon([(x, y - r * 0.62), (x + r * 0.46, y), (x, y + r * 0.62),
                   (x - r * 0.46, y)], fill=rgba(c))
        d.polygon([(x, y - r * 0.62), (x, y), (x - r * 0.46, y)],
                  fill=rgba(mix(c, WHITE, 0.45)))
        d.ellipse([x - r * 0.30, y - r * 0.42, x - r * 0.10, y - r * 0.22],
                  fill=(255, 255, 255, 230))
    return img.resize((w, h), Image.LANCZOS)


# ------------------------------------------------------------------ destello

def render_spark(size=64):
    s = 8
    n = size * s
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    add_glow(img, n / 2, n / 2, n * 0.50, (255, 186, 70), 150, power=1.8)
    add_glow(img, n / 2, n / 2, n * 0.26, (255, 226, 160), 220, power=1.5)
    d = draw(img)
    d.polygon(star_points(n / 2, n / 2, n * 0.49, n * 0.055),
              fill=(255, 214, 130, 200))
    d.polygon(star_points(n / 2, n / 2, n * 0.34, n * 0.038, rot=math.pi / 4),
              fill=(255, 200, 110, 130))
    d.polygon(star_points(n / 2, n / 2, n * 0.40, n * 0.035),
              fill=(255, 255, 255, 245))
    add_glow(img, n / 2, n / 2, n * 0.13, WHITE, 255, power=1.2)
    return img.resize((size, size), Image.LANCZOS)


# --------------------------------------------------------------------- icono

def render_icon(size=1024):
    s = 2
    n = size * s
    rng = random.Random(4242)
    img = vertical_gradient((n, n), [(0.0, (26, 24, 64)), (0.45, (20, 16, 52)),
                                     (1.0, (9, 7, 26))]).convert("RGBA")
    add_glow(img, n / 2, n * 0.47, n * 0.46, (36, 130, 160), 110)
    add_glow(img, n / 2, n * 0.50, n * 0.30, (150, 60, 90), 80)
    d = draw(img)
    x = -20
    while x < size + 30:
        wd = rng.uniform(70, 170)
        stalactite(d, (x + wd / 2) * s, wd * s, rng.uniform(60, 190) * s,
                   (15, 12, 34), s, y0=-6 * s)
        x += wd * rng.uniform(0.6, 0.9)
    floor = [(-30 * s, (size + 30) * s)]
    x = -30
    while x < size + 60:
        floor.append((x * s, (size - 58 - 30 * math.sin(x / 130) - rng.uniform(0, 22)) * s))
        x += rng.uniform(70, 140)
    floor.append(((size + 30) * s, (size + 30) * s))
    rock_facets(img, floor, (18, 15, 38), rng, s, count=70, rmin=18, rmax=90)
    crystal_cluster(img, 92 * s, (size - 18) * s, 1.05, rng, s, CRYSTAL_COLORS[0])
    crystal_cluster(img, (size - 88) * s, (size - 16) * s, 0.95, rng, s,
                    CRYSTAL_COLORS[1], flip=-1)

    # flechas de gravedad girando alrededor de la gema
    cx = cy = n / 2
    r = 372 * s
    arrows = [((245, 184, 61), (140, 92, 16), 168, 332),     # dorada, por arriba
              ((62, 206, 238), (12, 96, 130), 352, 152)]     # cian, por abajo
    for pass_ in (0, 1):
        for color, dark, a0, a1 in arrows:
            off = 10 * s if pass_ == 0 else 0
            col = (4, 2, 12, 170) if pass_ == 0 else rgba(color)
            d = draw(img)
            box = [cx - r - 23 * s, cy - r - 23 * s + off, cx + r + 23 * s, cy + r + 23 * s + off]
            d.arc(box, a0, a1, fill=col, width=46 * s)
            for ang, cap in ((a0, True), (a1, False)):
                t = math.radians(ang)
                px, py = cx + r * math.cos(t), cy + r * math.sin(t) + off
                if cap:                                        # extremo redondo
                    d.ellipse([px - 23 * s, py - 23 * s, px + 23 * s, py + 23 * s],
                              fill=col)
                else:                                          # punta de flecha
                    tx, ty = -math.sin(t), math.cos(t)         # tangente horaria
                    rx, ry = math.cos(t), math.sin(t)
                    tip = (px + tx * 96 * s, py + ty * 96 * s)
                    b1 = (px - tx * 26 * s + rx * 68 * s, py - ty * 26 * s + ry * 68 * s)
                    b2 = (px - tx * 26 * s - rx * 68 * s, py - ty * 26 * s - ry * 68 * s)
                    d.polygon([tip, b1, (px + tx * 6 * s, py + ty * 6 * s), b2],
                              fill=col)
            if pass_ == 1:                                     # hilo de luz
                d.arc([cx - r - 17 * s, cy - r - 17 * s, cx + r + 17 * s,
                       cy + r + 17 * s], a0 + 4, a1 - 6,
                      fill=rgba(mix(color, WHITE, 0.55), 200), width=7 * s)

    gem = render_gem(GEMS[0], size=572 * s)
    img.alpha_composite(gem, (int(cx - gem.width / 2), int(cy - gem.height / 2)))
    for idx, (gx, gy, gs) in enumerate([(302, 752, 212), (724, 756, 200)]):
        small = render_gem(GEMS[1] if idx == 0 else GEMS[2], size=gs * s)
        img.alpha_composite(small, ((gx - gs // 2) * s, (gy - gs // 2) * s))
    d = draw(img)
    for px, py, pr in ((742, 168, 34), (250, 300, 22), (806, 700, 20)):
        d.polygon(star_points(px * s, py * s, pr * s), fill=(255, 255, 255, 230))
    vignette(img, 120)
    return img.convert("RGB").resize((size, size), Image.LANCZOS)


# -------------------------------------------------------------------- sonidos
SR = 44100


class Track:
    def __init__(self, seconds):
        self.buf = [0.0] * int(seconds * SR)

    def add(self, start, samples):
        i = int(start * SR)
        for j, v in enumerate(samples):
            if 0 <= i + j < len(self.buf):
                self.buf[i + j] += v

    def echo(self, delay=0.09, gain=0.28, repeats=2):
        src = list(self.buf)
        for k in range(1, repeats + 1):
            off = int(delay * k * SR)
            g = gain ** k
            for i in range(off, len(self.buf)):
                self.buf[i] += src[i - off] * g

    def save(self, path, peak=0.88):
        top = max(1e-9, max(abs(v) for v in self.buf))
        scale = peak / top
        frames = b"".join(
            struct.pack("<h", int(max(-1.0, min(1.0, v * scale)) * 32767))
            for v in self.buf)
        with wave.open(str(path), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(frames)


def _env(i, n, attack=0.005, decay_pow=2.2):
    t = i / SR
    a = min(1.0, t / attack) if attack else 1.0
    return a * (1.0 - i / n) ** decay_pow


def bell(freq, dur=0.55, gain=1.0):
    """Campana de cristal: fundamental + parciales inarmonicos suaves."""
    n = int(dur * SR)
    parts = [(1.0, 1.0, 2.0), (2.0, 0.42, 3.2), (3.01, 0.17, 4.5),
             (4.16, 0.07, 6.0), (5.43, 0.03, 8.0)]
    out = []
    for i in range(n):
        t = i / SR
        v = sum(g * math.sin(math.tau * freq * m * t) * _env(i, n, 0.003, p)
                for m, g, p in parts)
        out.append(v * gain * 0.62)
    return out


def tone(freq, dur, gain=1.0, harmonics=((1, 1.0), (2, 0.25), (3, 0.08)),
         attack=0.008, decay_pow=1.6, vibrato=0.0):
    n = int(dur * SR)
    out, phase = [], 0.0
    for i in range(n):
        t = i / SR
        f = freq * (1 + vibrato * math.sin(math.tau * 5.5 * t))
        phase += math.tau * f / SR
        out.append(sum(g * math.sin(phase * m) for m, g in harmonics)
                   * _env(i, n, attack, decay_pow) * gain * 0.7)
    return out


def glide(f0, f1, dur, gain=1.0, attack=0.01, decay_pow=1.2, harmonics=((1, 1.0), (2, 0.18))):
    n = int(dur * SR)
    out, phase = [], 0.0
    for i in range(n):
        t = i / n
        f = f0 * (f1 / f0) ** t
        phase += math.tau * f / SR
        out.append(sum(g * math.sin(phase * m) for m, g in harmonics)
                   * _env(i, n, attack, decay_pow) * gain * 0.75)
    return out


def noise_burst(dur, gain=1.0, lowpass=0.25, attack=0.004, decay_pow=2.0,
                seed=1, sweep=None, shape="decay"):
    rng = random.Random(seed)
    n = int(dur * SR)
    out, y = [], 0.0
    for i in range(n):
        a = lowpass if sweep is None else lowpass + (sweep - lowpass) * (i / n)
        y += a * (rng.uniform(-1, 1) - y)
        if shape == "swell":                       # sube y baja (whoosh)
            env = math.sin(math.pi * i / n) ** 1.4
        else:
            env = _env(i, n, attack, decay_pow)
        out.append(y * env * gain * 2.4)
    return out


def thud_samples(dur=0.34, f0=118, f1=52, gain=1.0, seed=3):
    body = glide(f0, f1, dur, gain, attack=0.003, decay_pow=2.6,
                 harmonics=((1, 1.0), (2, 0.30), (3, 0.07)))
    hit = noise_burst(0.09, gain * 0.55, lowpass=0.16, decay_pow=3.0, seed=seed)
    out = list(body)
    for i, v in enumerate(hit):
        out[i] += v
    return out


def semitone(base, n):
    return base * 2 ** (n / 12)


def make_sounds():
    sounds = {}

    t = Track(0.20)                                        # swap: deslizamiento
    t.add(0.0, noise_burst(0.15, 0.5, lowpass=0.10, sweep=0.55, shape="swell", seed=11))
    t.add(0.0, glide(420, 760, 0.13, 0.42, attack=0.012, decay_pow=1.4))
    t.add(0.10, bell(1568, 0.09, 0.18))
    sounds["swap"] = (t, 0.80)

    t = Track(0.26)                                        # denied: grave corto
    for st in (0.0, 0.085):
        t.add(st, tone(138, 0.13, 0.9, harmonics=((1, 1.0), (2, 0.5), (3, 0.28), (4, 0.10)),
                       attack=0.004, decay_pow=1.1))
        t.add(st, tone(146.5, 0.13, 0.35, attack=0.004, decay_pow=1.1))
    sounds["denied"] = (t, 0.82)

    # match1..5: arpegio de cristal que sube de tono y de notas con la cadena
    for chain in range(1, 6):
        base = semitone(523.25, [0, 2, 4, 7, 9][chain - 1])
        notes = [0, 4, 7, 12, 16, 19, 24][:3 + chain]
        step = 0.075 - chain * 0.006
        t = Track(step * len(notes) + 0.62)
        for i, st_ in enumerate(notes):
            t.add(i * step, bell(semitone(base, st_), 0.55, 0.85 - i * 0.05))
        t.add(0.0, noise_burst(0.10, 0.20, lowpass=0.8, decay_pow=3.0, seed=20 + chain))
        t.add(len(notes) * step, bell(semitone(base, 24), 0.5, 0.30))   # centelleo
        t.add(len(notes) * step + 0.05, bell(semitone(base, 28), 0.45, 0.18))
        if chain >= 3:
            t.add(0.0, tone(semitone(base, -12), 0.4, 0.35, decay_pow=2.0))
        t.echo(0.085, 0.24, 2)
        sounds[f"match{chain}"] = (t, 0.90)

    t = Track(0.42)                                        # thud: caida con peso
    t.add(0.0, thud_samples())
    t.add(0.012, noise_burst(0.16, 0.22, lowpass=0.45, decay_pow=2.4, seed=5))
    sounds["thud"] = (t, 0.92)

    t = Track(0.58)                                        # rotate: whoosh grave
    t.add(0.0, noise_burst(0.50, 0.85, lowpass=0.05, sweep=0.42, shape="swell", seed=31))
    t.add(0.02, glide(196, 392, 0.44, 0.30, attack=0.09, decay_pow=0.9))
    t.add(0.40, thud_samples(0.20, 96, 58, 0.55, seed=6))
    sounds["rotate"] = (t, 0.88)

    t = Track(0.52)                                        # warning: aviso
    for i, f in enumerate((880, 880, 659.25)):
        t.add(i * 0.13, tone(f, 0.16, 0.7, harmonics=((1, 1.0), (2, 0.35), (3, 0.10)),
                             attack=0.004, decay_pow=1.3, vibrato=0.004))
    sounds["warning"] = (t, 0.84)

    t = Track(1.5)                                         # gameover
    for i, st_ in enumerate((12, 7, 3, 0)):
        t.add(i * 0.21, bell(semitone(261.63, st_), 0.8, 0.8))
        t.add(i * 0.21, tone(semitone(130.81, st_), 0.7, 0.4, decay_pow=1.8))
    t.add(0.84, thud_samples(0.5, 92, 44, 0.8, seed=8))
    t.add(0.84, noise_burst(0.55, 0.28, lowpass=0.07, decay_pow=1.6, seed=9))
    t.echo(0.12, 0.22, 2)
    sounds["gameover"] = (t, 0.90)

    t = Track(0.12)                                        # click de piedra
    t.add(0.0, tone(1180, 0.07, 0.7, harmonics=((1, 1.0), (2.7, 0.3)),
                    attack=0.001, decay_pow=3.4))
    t.add(0.0, noise_burst(0.03, 0.4, lowpass=0.7, decay_pow=3.0, seed=13))
    sounds["click"] = (t, 0.78)

    t = Track(0.55)                                        # line: linea nueva
    t.add(0.0, noise_burst(0.30, 0.5, lowpass=0.06, decay_pow=1.0, seed=17,
                           shape="swell"))
    t.add(0.0, glide(74, 110, 0.30, 0.55, attack=0.05, decay_pow=1.0))
    t.add(0.26, thud_samples(0.26, 104, 56, 0.85, seed=18))
    for i, st_ in enumerate((0, 7, 12)):
        t.add(0.28 + i * 0.055, bell(semitone(392.0, st_), 0.24, 0.35))
    sounds["line"] = (t, 0.88)
    return sounds


# ------------------------------------------------------------------ preview

def font(size, bold=True):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)


def centered(d, cx, y, text, f, fill, tracking=0, shadow=(0, 0, 0, 200), dy=3):
    widths = [d.textlength(ch, font=f) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        if shadow:
            d.text((x, y + dy), ch, font=f, fill=shadow)
        d.text((x, y), ch, font=f, fill=fill)
        x += w + tracking
    return total


def render_preview(background, panel, gem_imgs, spark):
    img = background.convert("RGBA").copy()
    W, H = img.size
    rng = random.Random(99)
    d = draw(img)

    # HUD superior
    centered(d, W / 2, 58, "PROYECTO", font(30), (168, 200, 235, 255), tracking=14)
    centered(d, W / 2, 96, "GRAVEDAD", font(72), (250, 206, 110, 255), tracking=6, dy=5)
    d.line([W / 2 - 190, 196, W / 2 - 26, 196], fill=(206, 164, 92, 190), width=3)
    d.line([W / 2 + 26, 196, W / 2 + 190, 196], fill=(206, 164, 92, 190), width=3)
    d.polygon([(W / 2, 182), (W / 2 + 13, 196), (W / 2, 210), (W / 2 - 13, 196)],
              fill=(204, 26, 52, 255))
    d.polygon([(W / 2, 182), (W / 2, 196), (W / 2 - 13, 196)],
              fill=(255, 130, 140, 255))

    def pill(x0, x1, y, label, value, accent):
        d.rounded_rectangle([x0, y, x1, y + 76], radius=20, fill=(10, 9, 26, 205),
                            outline=(120, 130, 190, 110), width=2)
        centered(d, (x0 + x1) / 2, y + 9, label, font(19), (150, 165, 210, 255),
                 tracking=3, shadow=None)
        centered(d, (x0 + x1) / 2, y + 32, value, font(36), accent, shadow=None)

    pill(52, 288, 228, "PUNTOS", "12.480", (255, 255, 255, 255))
    pill(306, 474, 228, "CADENA", "x3", (255, 206, 110, 255))
    pill(492, 728, 228, "NIVEL", "3", (140, 230, 245, 255))

    # tablero 6x8 sobre el panel de piedra
    cols, rows, cell = 6, 8, 106
    bw, bh = cols * cell, rows * cell
    px, py = (W - (bw + 56)) // 2, 338
    img.alpha_composite(panel.resize((bw + 56, bh + 56), Image.LANCZOS), (px, py))
    bx, by = px + 28, py + 28
    d = draw(img)
    for r in range(rows):
        for c in range(cols):
            x, y = bx + c * cell, by + r * cell
            d.rounded_rectangle([x + 4, y + 4, x + cell - 4, y + cell - 4],
                                radius=16,
                                fill=(255, 255, 255, 16) if (r + c) % 2 == 0
                                else (0, 0, 0, 62),
                                outline=(170, 185, 235, 34), width=2)
    # linea de peligro
    for x in range(bx + 6, bx + bw - 18, 26):
        d.line([x, by + 2, x + 14, by + 2], fill=(255, 92, 92, 165), width=4)

    heights = [7, 8, 6, 8, 7, 8]        # columnas con distinta altura
    grid = [[None] * cols for _ in range(rows)]
    for r in range(rows - 1, -1, -1):
        for c in range(cols):
            if rows - r > heights[c]:
                continue
            choices = list(range(5))
            rng.shuffle(choices)
            for g in choices:            # sin tres iguales seguidas
                if c >= 2 and grid[r][c - 1] == grid[r][c - 2] == g:
                    continue
                if r <= rows - 3 and grid[r + 1][c] == grid[r + 2][c] == g:
                    continue
                grid[r][c] = g
                break
    gem_size = 100
    scaled = [g.resize((gem_size, gem_size), Image.LANCZOS) for g in gem_imgs]
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] is None:
                continue
            img.alpha_composite(scaled[grid[r][c]],
                                (bx + c * cell + (cell - gem_size) // 2,
                                 by + r * cell + (cell - gem_size) // 2))
    # gema seleccionada + destellos de una cadena
    d = draw(img)
    sx, sy = bx + 2 * cell, by + 5 * cell
    d.rounded_rectangle([sx + 2, sy + 2, sx + cell - 2, sy + cell - 2], radius=18,
                        outline=(255, 214, 110, 255), width=5)
    for (x, y, sz) in ((bx + 4 * cell + 20, by + 3 * cell + 14, 74),
                       (bx + 5 * cell + 66, by + 3 * cell + 60, 52),
                       (bx + 1 * cell + 76, by + 6 * cell + 20, 58),
                       (bx + 3 * cell + 30, by + 7 * cell + 74, 44)):
        img.alpha_composite(spark.resize((sz, sz), Image.LANCZOS), (x - sz // 2, y - sz // 2))

    # controles: girar la gravedad
    d = draw(img)
    cy = py + bh + 56 + 118
    for cx, glyph in ((150, "↺"), (W - 150, "↻")):
        d.ellipse([cx - 66, cy - 60, cx + 66, cy + 72], fill=(0, 0, 0, 130))
        d.ellipse([cx - 66, cy - 66, cx + 66, cy + 66], fill=(34, 30, 62, 235),
                  outline=(206, 164, 92, 220), width=4)
        d.ellipse([cx - 54, cy - 54, cx + 54, cy + 54],
                  outline=(170, 185, 235, 70), width=2)
        centered(d, cx, cy - 52, glyph, font(78, bold=False), (250, 214, 130, 255),
                 shadow=None)
    d.rounded_rectangle([W / 2 - 128, cy - 46, W / 2 + 128, cy + 46], radius=24,
                        fill=(10, 9, 26, 215), outline=(120, 130, 190, 120), width=2)
    centered(d, W / 2, cy - 38, "GRAVEDAD", font(19), (150, 165, 210, 255),
             tracking=4, shadow=None)
    centered(d, W / 2, cy - 14, "↓  ABAJO", font(38), (140, 230, 245, 255), shadow=None)
    centered(d, W / 2, H - 62, "VANKONIG STUDIOS", font(20), (150, 160, 205, 200),
             tracking=6)
    return img.convert("RGB")


# ---------------------------------------------------------------------- main

def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n")


def main():
    binaries = []          # (ruta absoluta, ruta relativa al repo)
    XCASSETS.mkdir(parents=True, exist_ok=True)
    SOUNDS.mkdir(parents=True, exist_ok=True)
    B64DIR.mkdir(parents=True, exist_ok=True)
    write_json(XCASSETS / "Contents.json",
               {"info": {"author": "xcode", "version": 1}})

    images = {}
    gem_imgs = []
    for gem in GEMS:
        images[gem["name"]] = render_gem(gem, 256)
        gem_imgs.append(images[gem["name"]])
    images["background"] = render_background()
    images["panel"] = render_panel()
    images["spark"] = render_spark()

    for name, img in images.items():
        folder = XCASSETS / f"{name}.imageset"
        folder.mkdir(parents=True, exist_ok=True)
        out = folder / f"{name}.png"
        if name == "background":
            # paleta de 256 colores con difuminado: mismo aspecto, mucho menos peso
            img.quantize(colors=256, method=Image.MEDIANCUT,
                         dither=Image.FLOYDSTEINBERG).save(out, optimize=True)
        else:
            img.save(out, optimize=True)
        write_json(folder / "Contents.json", {
            "images": [{"filename": f"{name}.png", "idiom": "universal",
                        "scale": "1x"}],
            "info": {"author": "xcode", "version": 1}})
        binaries.append(out)

    icon_dir = XCASSETS / "AppIcon.appiconset"
    icon_dir.mkdir(parents=True, exist_ok=True)
    render_icon().save(icon_dir / "icon-1024.png", optimize=True)
    write_json(icon_dir / "Contents.json", {
        "images": [{"filename": "icon-1024.png", "idiom": "ios-marketing",
                    "scale": "1x", "size": "1024x1024"}],
        "info": {"author": "xcode", "version": 1}})
    binaries.append(icon_dir / "icon-1024.png")

    for name, (track, peak) in make_sounds().items():
        out = SOUNDS / f"{name}.wav"
        track.save(out, peak)
        binaries.append(out)

    render_preview(images["background"], images["panel"], gem_imgs,
                   images["spark"]).save(ROOT / "preview-tablero.png", optimize=True)

    # .b64 para cada binario del app + verificacion byte a byte
    print(f"{'archivo':72} {'bytes':>9}  b64")
    total = 0
    for path in binaries:
        rel = path.relative_to(ROOT).as_posix()
        data = path.read_bytes()
        encoded = base64.encodebytes(data).decode()
        b64 = B64DIR / f"{path.name}.b64"
        b64.write_text(rel + "\n" + encoded)
        lines = b64.read_text().splitlines()
        assert lines[0] == rel, rel
        decoded = base64.b64decode("".join(lines[1:]))
        ok = hashlib.sha256(decoded).hexdigest() == hashlib.sha256(data).hexdigest()
        assert ok and decoded == data, f"verificacion fallida: {rel}"
        total += len(data)
        print(f"{rel:72} {len(data):9,}  OK sha256 {hashlib.sha256(data).hexdigest()[:12]}")
    preview = ROOT / "preview-tablero.png"
    print(f"{'preview-tablero.png (solo vista previa, sin .b64)':72} "
          f"{preview.stat().st_size:9,}")
    print(f"Total binarios del app: {len(binaries)} archivos, {total:,} bytes. "
          f"Todos los .b64 verificados byte a byte.")


if __name__ == "__main__":
    main()
