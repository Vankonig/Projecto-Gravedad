#!/usr/bin/env python3
"""Borikén 0.6.0 (build 8) — SOLO arte nuevo. NO toca código Swift ni
project.yml (la subida de versión la hace otro agente). NO sube a GitHub.

Piezas (13 PNG finales):
  mucaro-retrato.png 760 / mucaro-mapa.png 256
  sapo-retrato.png 760 / sapo-mapa.png 256
  sombra-spawn.png 512 (spawns + nodo pequeño de mapa)
  gema-cemi.png 192 (tablero, ~59 pt) / gema-cemi-grande.png 512
  intro-0.6.png 1170x2532 (SIN corazón, SIN fragmentos; título LIMPIO:
    el código sigue dibujando su label BORIKÉN encima)
  titulo-boriken.png (pieza aparte, transparente, por si el agente de
    escenas prefiere usarla en vez del label de código — nunca las dos)
  corazon-rojo.png 192 / corazon-rojo-vacio.png 192 (HUD, 10 corazones)
  bestiario-mucaro.png 512 / bestiario-sapo.png 512 (mismo medallón 0.3.0)

Reglas: piedra tallada moderna aprobada; Caona 2/3 y Kukú marrón 3 no se
tocan; patrones geométricos ORIGINALES (rombos); sin soles con cara, sin
caras en tallados, sin petroglifos reales; la piedra cemí es sagrada, sin
cara y sin chiste; Kukú marrón sin collar donde aparezca; Kukú dice «co-quí».

Crudos (modelo de imágenes, inspeccionados a ojo): concepts/0.6.0/_raw/
Uso:  python3 tools/boriken_060_assets.py
Después: python3 tools/make_assets_b64.py  (regenera assets-b64/ entero)
"""
import base64
import importlib.util
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
XC = ROOT / "ProyectoGravedad" / "Assets.xcassets"
B64 = ROOT / "AssetsBase64"
CON = ROOT / "concepts" / "0.6.0"
RAW = CON / "_raw"

_spec = importlib.util.spec_from_file_location(
    "boriken_030", ROOT / "tools" / "boriken_030_assets.py")
B30 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B30)
medallion, textured = B30.medallion, B30.textured
GOLD, GOLD_HI, GOLD_DK = B30.GOLD, B30.GOLD_HI, B30.GOLD_DK

TARGETS = {}


def raw(tag):
    hits = list(RAW.glob(f"*{tag}*"))
    hits = [h for h in hits if h.suffix.lower() in (".webp", ".png", ".jpg")]
    assert len(hits) == 1, (tag, hits)
    return Image.open(hits[0]).convert("RGB")


def emit(name, img):
    """PNG final en concepts/0.6.0/ + xcassets + su .b64 (patrón 0.3.0)."""
    fname = f"{name}.png"
    rel = f"ProyectoGravedad/Assets.xcassets/{name}.imageset/{fname}"
    local = XC / f"{name}.imageset" / fname
    local.parent.mkdir(parents=True, exist_ok=True)
    if not (local.parent / "Contents.json").exists():
        (local.parent / "Contents.json").write_text(json.dumps({
            "images": [{"filename": fname, "idiom": "universal",
                        "scale": "1x"}],
            "info": {"author": "xcode", "version": 1}}, indent=2) + "\n")
    B30.save_png(img, local)
    img.save(CON / fname, optimize=True)
    data = local.read_bytes()
    (B64 / f"{fname}.b64").write_text(
        rel + "\n" + base64.encodebytes(data).decode())
    TARGETS[fname] = (local, len(data), img.size, img.mode)
    return local


def smooth(a, blur=1.0):
    return Image.fromarray(np.clip(
        ndimage.gaussian_filter(a.astype(float), blur), 0, 255
    ).astype(np.uint8))


def green_cut(img):
    """Sombra: quita el verde puro, despill, alfa suave en los humos."""
    a = np.asarray(img).astype(float)
    R, G, B = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    green = G - np.maximum(R, B)
    alpha = np.clip((70 - green) / 60, 0, 1)
    spill = np.clip(green, 0, None) * (alpha > 0)
    a[:, :, 1] -= spill * 0.85
    out = Image.fromarray(np.dstack(
        [np.clip(a, 0, 255), alpha * 255]).astype(np.uint8))
    m = out.getchannel("A").point(lambda v: 255 if v > 24 else 0)
    return out.crop(m.getbbox())


def white_cut(img, thresh=238, span=48):
    """Cemí / corazón rojo: quita el blanco plano, alfa suave en el filo."""
    a = np.asarray(img).astype(float)
    white = np.min(a, axis=2)
    alpha = np.clip((thresh - white) / span, 0, 1)
    out = Image.fromarray(np.dstack(
        [np.clip(a, 0, 255), alpha * 255]).astype(np.uint8))
    m = out.getchannel("A").point(lambda v: 255 if v > 24 else 0)
    return out.crop(m.getbbox())


def enhance(img, color=1.05, bright=1.03, contrast=1.03, sharp=1.25):
    img = ImageEnhance.Color(img).enhance(color)
    img = ImageEnhance.Brightness(img).enhance(bright)
    img = ImageEnhance.Contrast(img).enhance(contrast)
    return ImageEnhance.Sharpness(img).enhance(sharp)


def place(piece, canvas, max_dim, shadow_alpha=95, shadow_blur=6):
    return B30.place(piece, canvas, max_dim, shadow_alpha, shadow_blur)


def map_node(art, size=256):
    """Nodo pequeño de mapa: recorte circular limpio + filete de oro fino
    (sin los 16 rombos del medallón: a 40-60 pt estorbarían)."""
    s = 2
    n = size * s
    c = n / 2
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    sh = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([c - n * 0.48, c - n * 0.48,
                                c + n * 0.48, c + n * 0.48],
                               fill=(4, 3, 8, 150))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5 * s)))
    art = enhance(art, color=1.07, bright=1.05, contrast=1.04, sharp=1.3) \
        .resize((n, n), Image.LANCZOS).convert("RGBA")
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    r = np.hypot(xx - c, yy - c)
    vig = 1 - 0.30 * np.clip((r / (n * 0.47) - 0.72) / 0.28, 0, 1) ** 1.5
    a = np.asarray(art).astype(float)
    a[:, :, :3] *= vig[:, :, None]
    art = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    mask = Image.new("L", (n, n), 0)
    ImageDraw.Draw(mask).ellipse([c - n * 0.47, c - n * 0.47,
                                  c + n * 0.47, c + n * 0.47], fill=255)
    img.paste(art, (0, 0), mask)
    d = ImageDraw.Draw(img)
    for rr, col, wd in ((n * 0.47, GOLD_DK + (255,), 5),
                        (n * 0.47, GOLD + (255,), 3),
                        (n * 0.485, (12, 9, 8, 255), 2)):
        d.ellipse([c - rr, c - rr, c + rr, c + rr], outline=col,
                  width=max(1, int(wd * s)))
    return img.resize((size, size), Image.LANCZOS)


# ------------------------------------------------------------------ título
# Letras de piedra tallada con incrustación dorada, dibujadas por código
# (el modelo de imágenes no deletrea fiable): filete de oro + cara de
# piedra con luz arriba + filete interior fino + borde geométrico ORIGINAL
# de rombos y triángulos. Sin soles, sin caras, sin petroglifos.

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"


def stone_text(size, text, font_path, font_px, stone_base=(96, 80, 64),
               seed=5):
    """Devuelve (img RGBA, mask) del texto con cara de piedra + filete oro."""
    s = 2
    W, H = size
    w2, h2 = W * s, H * s
    f = ImageFont.truetype(font_path, font_px * s)
    mask = Image.new("L", (w2, h2), 0)
    d = ImageDraw.Draw(mask)
    d.text((w2 // 2, h2 // 2), text, font=f, fill=255, anchor="mm")
    m = np.asarray(mask) > 0
    if not m.any():
        raise ValueError(f"texto vacío: {text!r}")
    # filete de oro: corona alrededor de la máscara (dilatación − máscara)
    dil = ndimage.binary_dilation(m, np.ones((3, 3)), iterations=5 * s)
    ring = dil & ~m
    ero = ndimage.binary_erosion(m, np.ones((3, 3)), iterations=4 * s)
    inner = m & ~ero
    stone = textured((w2, h2), stone_base, seed=seed, amount=0.45, warm=1.0)
    yy = np.linspace(1.25, 0.85, h2)[:, None, None]
    stone = Image.fromarray(np.clip(
        np.asarray(stone).astype(float) * yy, 0, 255).astype(np.uint8))
    img = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    # halo dorado suave detrás (legibilidad sobre cielo claro)
    halo = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    ImageDraw.Draw(halo).text((w2 // 2, h2 // 2), text, font=f,
                              fill=(20, 14, 8, 255), anchor="mm")
    halo.putalpha(smooth(np.asarray(
        ndimage.binary_dilation(m, np.ones((3, 3)),
                                iterations=10 * s)).astype(float) * 255,
        6 * s).point(lambda v: v * 110 // 255))
    img.alpha_composite(halo)
    gold = np.zeros((h2, w2, 4), np.uint8)
    grad = np.linspace(246, 180, h2)[:, None]
    gold[:, :, 0] = np.clip(grad + 10, 0, 255)
    gold[:, :, 1] = np.clip(grad * 0.82, 0, 255)
    gold[:, :, 2] = np.clip(grad * 0.42, 0, 255)
    gold[:, :, 3] = (ring * 255).astype(np.uint8)
    img.alpha_composite(Image.fromarray(gold))
    face = stone.convert("RGBA")
    face.putalpha(Image.fromarray((m * 255).astype(np.uint8)))
    img.alpha_composite(face)
    # luz en el filo superior de cada letra: mitad superior de la cara
    top = np.zeros((h2, w2, 4), np.uint8)
    top[:, :, :3] = 255
    top[:, :, 3] = ((m & (np.mgrid[0:h2, 0:w2][0] < h2 // 2)) * 46
                    ).astype(np.uint8)
    img.alpha_composite(Image.fromarray(top))
    inner_gold = np.zeros((h2, w2, 4), np.uint8)
    inner_gold[:, :, 0], inner_gold[:, :, 1], inner_gold[:, :, 2] = 246, 216, 154
    inner_gold[:, :, 3] = (inner * 150).astype(np.uint8)
    img.alpha_composite(Image.fromarray(inner_gold))
    return img.resize(size, Image.LANCZOS), mask


def make_title():
    W, H = 1400, 560
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    title, _ = stone_text((W, 300), "BORIKÉN", SERIF_B, 215, seed=5)
    img.alpha_composite(title, (0, 10))
    # subtítulo en oro, sin piedra (legible y sin competir con el título)
    sub = Image.new("RGBA", (W, 110), (0, 0, 0, 0))
    f = ImageFont.truetype(SERIF, 62)
    d = ImageDraw.Draw(sub)
    d.text((W // 2 + 3, 58), "El Corazón Roto", font=f,
           fill=(20, 14, 8, 200), anchor="mm")
    d.text((W // 2, 55), "El Corazón Roto", font=f,
           fill=(238, 204, 128, 255), anchor="mm")
    img.alpha_composite(sub, (0, 300))
    # borde geométrico original: rombos y triángulos alternos, oro
    d = ImageDraw.Draw(img)
    y = 448
    d.line([120, y, W - 120, y], fill=GOLD + (255,), width=3)
    d.line([120, y + 26, W - 120, y + 26], fill=GOLD + (160,), width=2)
    x = 150
    i = 0
    while x < W - 150:
        if i % 2 == 0:
            d.polygon([(x, y + 13), (x + 11, y + 2), (x + 22, y + 13),
                       (x + 11, y + 24)], fill=GOLD + (255,))
        else:
            d.polygon([(x + 4, y + 22), (x + 11, y + 4), (x + 18, y + 22)],
                      outline=GOLD + (255,), width=2)
        x += 34
        i += 1
    cx = W // 2
    d.polygon([(cx, y - 12), (cx + 16, y + 13), (cx, y + 38), (cx - 16, y + 13)],
              fill=(246, 216, 154, 255), outline=GOLD_DK + (255,), width=2)
    bbox = img.getchannel("A").getbbox()
    return img.crop((max(0, bbox[0] - 8), max(0, bbox[1] - 8),
                     min(W, bbox[2] + 8), min(H, bbox[3] + 8)))


def make_empty_heart(filled):
    """Corazón apagado: misma silueta, piedra oscura sin brillo, rombo
    dorado apenas insinuado. Se lee como 'vacío' junto al lleno."""
    a = np.asarray(filled)
    mask = a[:, :, 3] > 24
    stone = textured(filled.size[::-1], (62, 56, 52), seed=9, amount=0.4)
    out = np.zeros_like(a)
    out[:, :, :3] = np.asarray(stone)
    # tinte rojo apagado, solo un 12%: sigue siendo un corazón rojo
    out[:, :, 0] = np.clip(out[:, :, 0] * 0.88 + 26, 0, 255)
    out[:, :, 3] = (mask * 255).astype(np.uint8)
    img = Image.fromarray(out)
    d = ImageDraw.Draw(img)
    w, h = filled.size
    cx, cy = w // 2, int(h * 0.52)
    r = int(w * 0.16)
    d.polygon([(cx, cy - r), (cx + r * 0.64, cy), (cx, cy + r),
               (cx - r * 0.64, cy)], outline=(206, 164, 92, 110), width=3)
    edge = Image.new("RGBA", filled.size, (0, 0, 0, 0))
    ed = ImageDraw.Draw(edge)
    dil = ndimage.binary_dilation(mask, np.ones((3, 3)), iterations=2)
    ring = dil & ~mask
    ea = np.zeros((h, w, 4), np.uint8)
    ea[:, :, :3] = 18
    ea[:, :, 3] = (ring * 255).astype(np.uint8)
    edge.alpha_composite(Image.fromarray(ea))
    img.alpha_composite(edge)
    return img


# ------------------------------------------------------------------- lámina

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def label(d, xy, txt, n=26):
    d.text(xy, txt, font=ImageFont.truetype(FB, n), fill=(250, 238, 214),
           anchor="mm")


def contact_sheet(A):
    W, H = 1560, 3040
    img = Image.new("RGB", (W, H), (26, 26, 36))
    d = ImageDraw.Draw(img)
    label(d, (W // 2, 40), "Borikén 0.6.0 — arte nuevo (13 PNG)", 34)

    def paste(im, x, y, w=None, h=None):
        t = im.copy()
        if w:
            t.thumbnail((w, h or w), Image.LANCZOS)
        img.paste(t, (x + ((w or t.width) - t.width) // 2,
                      y + ((h or t.height) - t.height) // 2),
                  t if t.mode == "RGBA" else None)
        return t.size

    y = 90
    paste(A["mucaro-retrato"], 30, y, 360, 360)
    paste(A["sapo-retrato"], 420, y, 360, 360)
    paste(A["sombra-spawn"], 810, y, 360, 360)
    paste(A["gema-cemi-grande"], 1200, y, 330, 330)
    label(d, (210, y + 392), "mucaro-retrato 760", 22)
    label(d, (600, y + 392), "sapo-retrato 760", 22)
    label(d, (990, y + 392), "sombra-spawn 512", 22)
    label(d, (1365, y + 392), "gema-cemi-grande 512", 22)

    y = 540
    paste(A["bestiario-mucaro"], 30, y, 300, 300)
    paste(A["bestiario-sapo"], 350, y, 300, 300)
    paste(A["mucaro-mapa"], 670, y, 300, 300)
    paste(A["sapo-mapa"], 990, y, 300, 300)
    paste(A["gema-cemi"], 1290, y, 260, 260)
    label(d, (180, y + 322), "bestiario-mucaro 512", 22)
    label(d, (500, y + 322), "bestiario-sapo 512", 22)
    label(d, (820, y + 322), "mucaro-mapa 256", 22)
    label(d, (1140, y + 322), "sapo-mapa 256", 22)
    label(d, (1420, y + 322), "gema-cemi 192", 22)

    # tablero: la cemí a 59 pt (177 px @3x) junto a las 5 gemas de siempre
    y = 920
    label(d, (W // 2, y), "tablero: cemí a 177 px junto a gem0-4 a 177 px", 26)
    strip = Image.new("RGB", (7 * 196, 196), (36, 44, 70))
    for i, name in enumerate(("gem0", "gem1", "gem2", "gem3", "gem4")):
        g = Image.open(XC / f"{name}.imageset" / f"{name}.png") \
            .resize((176, 176), Image.LANCZOS)
        strip.paste(g, (i * 196 + 10, 10), g)
    g = A["gema-cemi"].resize((176, 176), Image.LANCZOS)
    strip.paste(g, (5 * 196 + 10, 10), g)
    # sexta celda: la cemí a 59 px reales, como se ve en el tablero
    small = A["gema-cemi"].resize((59, 59), Image.LANCZOS)
    strip.paste(small, (6 * 196 + 68, 68), small)
    img.paste(strip, (94, y + 30))
    label(d, (W // 2, y + 262), "orden: hematita, crisocola, serpentinita, "
          "guanín, amatista, CEMÍ (177 px) y cemí a 59 px", 22)

    # HUD: 10 corazones rojos en fila, a 48 y a 24 px
    y = 1260
    label(d, (W // 2, y), "HUD: 10 corazones de Caona (llenos y vacíos)", 26)
    for row, (name, yy) in enumerate((("corazon-rojo", y + 40),
                                      ("corazon-rojo-vacio", y + 150))):
        for k in range(10):
            h = A[name].resize((48, 48), Image.LANCZOS)
            img.paste(h, (180 + k * 62, yy), h)
            h2 = A[name].resize((24, 24), Image.LANCZOS)
            img.paste(h2, (900 + k * 34, yy + 12), h2)
        label(d, (1400, yy + 24), "48 px / 24 px", 22)
    label(d, (300, y + 110), "llenos", 22)
    label(d, (300, y + 220), "vacíos", 22)

    # mapa: nodos pequeños a 60 px + sombra a 60 px, sobre fondo de mapa
    y = 1560
    label(d, (W // 2, y), "mapa: nodos a 60 px", 26)
    bg = Image.open(XC / "bg_map.imageset" / "bg_map.jpg") \
        .resize((560, 220), Image.LANCZOS)
    img.paste(bg, (120, y + 40))
    for i, name in enumerate(("mucaro-mapa", "sapo-mapa", "sombra-spawn")):
        t = A[name].resize((60, 60), Image.LANCZOS)
        img.paste(t, (220 + i * 130, y + 120), t)
    label(d, (1000, y + 150), "múcaro · sapo · sombra (60 px)", 24)

    # intro + título
    y = 1860
    label(d, (W // 2, y), "intro-0.6 (sin corazón) + titulo-boriken", 26)
    intro = A["intro-0.6"].resize((390, 844), Image.LANCZOS)
    img.paste(intro, (60, y + 40))
    label(d, (255, y + 920), "intro-0.6 1170x2532", 22)
    dark = Image.new("RGB", (1000, 300), (24, 18, 40))
    img.paste(dark, (500, y + 60))
    tit = A["titulo-boriken"]
    tit.thumbnail((940, 280))
    img.paste(tit, (530, y + 80), tit)
    label(d, (1000, y + 400), "titulo-boriken (transparente)", 22)
    # título sobre la intro, como quedaría con el label de código quitado
    mock = intro.copy()
    t2 = A["titulo-boriken"].copy()
    t2.thumbnail((330, 140))
    mock.paste(t2, ((390 - t2.width) // 2, 40), t2)
    img.paste(mock, (500, y + 420))
    label(d, (695, y + 920), "mock: título sobre intro-0.6", 22)
    d.text((W // 2, H - 30), "Caona 2/3 y Kukú marrón 3 NO se tocan · "
           "sin soles con cara · Kukú dice «co-quí»",
           font=ImageFont.truetype(FB, 22), fill=(180, 170, 150),
           anchor="mm")
    return img


def main():
    mucaro = raw("14104668")
    sapo = raw("b9ce522c")
    sombra_raw = raw("cc9d7394")
    cemi_raw = raw("0bfdb64b")
    intro_raw = raw("37f36da1")
    heart_raw = raw("b41207d2")

    A = {}
    # retratos grandes: mismo medallón 0.3.0 que enemy/bestiario
    A["mucaro-retrato"] = medallion(mucaro, (142, 66, 205), size=760)
    A["sapo-retrato"] = medallion(sapo, (198, 140, 60), size=760)
    A["bestiario-mucaro"] = medallion(mucaro, (142, 66, 205), size=512)
    A["bestiario-sapo"] = medallion(sapo, (198, 140, 60), size=512)
    A["mucaro-mapa"] = map_node(mucaro)
    A["sapo-mapa"] = map_node(sapo)
    # sombra: croma verde + despill, sin sombra propia (humo) y SIN halo
    # horneado: los dos intentos de halo (radial y por alfa) dejaban borde
    # visible — rectángulo en el primero, contorno de pegatina en el segundo.
    # El humo ya trae vetas violetas y ojos dorados que se leen sobre fondo
    # oscuro; si hace falta brillo, que lo ponga el código (tinte/pulso).
    sombra = green_cut(enhance(sombra_raw, color=1.04, bright=1.02,
                               contrast=1.03, sharp=1.1))
    A["sombra-spawn"] = place(sombra, 512, 470, shadow_alpha=0)
    # cemí: croma blanco; tablero 192 (gema mayor 176, como gem0-4)
    cemi = white_cut(enhance(cemi_raw, color=1.05, bright=1.02,
                             contrast=1.04, sharp=1.25))
    A["gema-cemi"] = place(cemi, 192, 176, shadow_alpha=100, shadow_blur=5)
    A["gema-cemi-grande"] = place(cemi, 512, 470, shadow_alpha=110,
                                  shadow_blur=9)
    # corazón rojo HUD: croma blanco; vacío procedural desde el lleno
    heart = white_cut(enhance(heart_raw, color=1.06, bright=1.02,
                              contrast=1.04, sharp=1.25))
    A["corazon-rojo"] = place(heart, 192, 176, shadow_alpha=90,
                              shadow_blur=5)
    A["corazon-rojo-vacio"] = make_empty_heart(A["corazon-rojo"])
    # intro: sin corazón ni fragmentos; el código pone su label encima
    A["intro-0.6"] = enhance(intro_raw, color=1.02, bright=1.01,
                             contrast=1.02, sharp=1.1).convert("RGB")
    A["titulo-boriken"] = make_title()

    for name, im in A.items():
        emit(name, im)
    contact_sheet(A).save(CON / "preview-060-arte.png")
    for fname, (local, size, dims, mode) in sorted(TARGETS.items()):
        print(f"{fname:24} {dims[0]}x{dims[1]:<6} {mode:5} {size:>10,} bytes")
    print("Lámina: concepts/0.6.0/preview-060-arte.png")
    print("Después: python3 tools/make_assets_b64.py")


if __name__ == "__main__":
    main()
