#!/usr/bin/env python3
"""Borikén 0.8.1 — arte splash Kukú. Solo procesa imágenes, no toca Swift."""
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import numpy as np, os

BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, "_raw")
FONDO_RAW = os.path.join(RAW, "media-generation-edit-the-first-image-into-the-0-f0a060cb-074a-4958-a881-f5f7b7520b4e.webp")
BRINCO_RAW = os.path.join(RAW, "media-generation-create-a-single-game-sprite-of-0-f76d7329-39a3-4c4e-a19e-e2a160bfa219.webp")
ATERRIZA_RAW = os.path.join(RAW, "media-generation-create-a-single-game-sprite-of-0-032c097f-700a-4e6c-b94a-0be2f2cea968.webp")
PANEL = os.path.join(BASE, "..", "0.8.0", "panel", "panel-piedra.png")

# ---------- fondo 1170x2532 (iPhone) con extensión espejada oscurecida ----------
def fondo():
    src = Image.open(FONDO_RAW).convert("RGB")  # 1152x2048
    W, H = 1170, 2532
    scaled = src.resize((W, round(src.height * W / src.width)), Image.LANCZOS)  # 1170x2080
    top_pad = 190
    bot_pad = H - scaled.height - top_pad
    canvas = Image.new("RGB", (W, H))
    # extensión superior: espejo vertical de la franja alta, oscurecida y desenfocada
    top_ext = scaled.crop((0, 0, W, top_pad)).transpose(Image.FLIP_TOP_BOTTOM)
    top_ext = ImageEnhance.Brightness(top_ext.filter(ImageFilter.GaussianBlur(6))).enhance(0.72)
    bot_ext = scaled.crop((0, scaled.height - bot_pad, W, scaled.height)).transpose(Image.FLIP_TOP_BOTTOM)
    bot_ext = ImageEnhance.Brightness(bot_ext.filter(ImageFilter.GaussianBlur(6))).enhance(0.66)
    canvas.paste(top_ext, (0, 0))
    canvas.paste(scaled, (0, top_pad))
    canvas.paste(bot_ext, (0, top_pad + scaled.height))
    # fundido suave en las costuras
    arr = np.asarray(canvas).astype(np.float32)
    for seam in (top_pad, top_pad + scaled.height):
        for i in range(-28, 29):
            y = seam + i
            if 0 < y < H:
                w = 0.5 + i / 56.0
                arr[y] = arr[y] * (1 - 0.35 * (1 - abs(i) / 28)) + arr[seam] * (0.35 * (1 - abs(i) / 28))
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    out.save(os.path.join(BASE, "splash-fondo.png"), optimize=True)
    # ancla de aterrizaje: superficie de la piedra en la fuente ~ y=1405/2048, x=576/1152
    ax = 0.50
    ay = (top_pad + scaled.height * (1405 / 2048)) / H
    print(f"splash-fondo.png {out.size} ancla_piedra=({ax:.3f},{ay:.3f}) top_pad={top_pad} bot_pad={bot_pad}")
    return out, ax, ay

# ---------- chroma magenta -> alfa, despill, recorte ----------
def chroma(path, out_name, target_w=880):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    # magenta: r y b altos, g bajo. distancia al magenta puro
    magenta = np.minimum(r, b) - g  # alto en fondo, bajo/negativo en Kukú marrón
    alpha = np.clip((90 - magenta) / 70.0, 0, 1)  # 1 dentro, 0 en fondo
    # despill: donde sobra magenta en el borde, baja r/b hacia g+offset cálido
    spill = np.clip(magenta - 10, 0, None) * (alpha > 0) * (alpha < 1)
    r2 = r - spill * 0.85
    b2 = b - spill * 0.95
    rgba = np.dstack([np.clip(r2, 0, 255), g, np.clip(b2, 0, 255), alpha * 255]).astype(np.uint8)
    img = Image.fromarray(rgba, "RGBA")
    # erosión leve del alfa para matar el halo, luego suavizado de borde
    al = img.split()[3].filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
    img.putalpha(al)
    bbox = img.getbbox()
    m = 28
    bbox = (max(0, bbox[0] - m), max(0, bbox[1] - m),
            min(img.width, bbox[2] + m), min(img.height, bbox[3] + m))
    img = img.crop(bbox)
    if img.width != target_w:
        img = img.resize((target_w, round(img.height * target_w / img.width)), Image.LANCZOS)
    img.save(os.path.join(BASE, out_name), optimize=True)
    print(f"{out_name} {img.size} bbox_raw={bbox}")
    return img

# ---------- flecha piedra monumental (textura del panel 0.8.0) ----------
def flecha():
    # medallón redondo piedra+oro con chevron tallado (v2; el chevron suelto leía como "play")
    S = 384
    panel = Image.open(PANEL).convert("RGB")
    tex = panel.crop((140, 400, 628, 888)).resize((S, S), Image.LANCZOS)
    tex = ImageEnhance.Brightness(tex).enhance(0.95)
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).ellipse([14, 14, S - 14, S - 14], fill=255)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste(tex, (0, 0), mask.filter(ImageFilter.GaussianBlur(1.2)))
    d = ImageDraw.Draw(out)
    d.ellipse([16, 16, S - 16, S - 16], outline=(212, 160, 74, 255), width=12)
    d.ellipse([40, 40, S - 40, S - 40], outline=(120, 84, 36, 220), width=5)
    d.arc([16, 16, S - 16, S - 16], start=200, end=330, fill=(255, 224, 160, 255), width=6)
    pts = [(150, 104), (248, 192), (150, 280)]
    d.line([(x + 5, y + 7) for x, y in pts], fill=(0, 0, 0, 170), width=44, joint="curve")
    d.line(pts, fill=(216, 166, 80, 255), width=40, joint="curve")
    d.line([(x - 3, y - 5) for x, y in pts], fill=(255, 226, 165, 235), width=10, joint="curve")
    for cy in (62, S - 62):
        d.polygon([(192, cy - 15), (207, cy), (192, cy + 15), (177, cy)],
                  fill=(58, 44, 28, 255), outline=(212, 160, 74, 255), width=4)
    out.save(os.path.join(BASE, "flecha-piedra-derecha.png"), optimize=True)
    out.transpose(Image.FLIP_LEFT_RIGHT).save(
        os.path.join(BASE, "flecha-piedra-izquierda.png"), optimize=True)
    chk = Image.new("RGB", (840, 440), (16, 20, 18))
    for i, n in enumerate(["flecha-piedra-izquierda.png", "flecha-piedra-derecha.png"]):
        im = Image.open(os.path.join(BASE, n))
        chk.paste(im, (20 + i * 410, 28), im)
    chk.save(os.path.join(BASE, "check-081-flechas.png"), optimize=True)
    print(f"flecha-piedra-derecha/izquierda.png {(S, S)}")
    return out

if __name__ == "__main__":
    fondo_img, ax, ay = fondo()
    brinco = chroma(BRINCO_RAW, "kuku-splash-brinca.png")
    aterriza = chroma(ATERRIZA_RAW, "kuku-splash-aterriza.png")
    flecha()

    # ---------- preview composición (3 tiempos) ----------
    W, H = fondo_img.size
    frames = []
    # 1: brinca entrando desde arriba-izquierda sobre el logo
    for sprite, disp_w, cx, feet_y in [
        (brinco, 760, 0.42, 0.565),
        (brinco, 700, 0.50, ay - 0.045),
        (aterriza, 560, 0.50, ay + 0.012),
    ]:
        f = fondo_img.convert("RGBA")
        sp = sprite.resize((disp_w, round(sprite.height * disp_w / sprite.width)), Image.LANCZOS)
        # sombra suave bajo Kukú en el aterrizaje
        if sprite is aterriza:
            sh = Image.new("RGBA", (560, 90), (0, 0, 0, 0))
            ImageDraw.Draw(sh).ellipse([20, 15, 540, 75], fill=(0, 0, 0, 110))
            f.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)),
                              (int(W * cx - 280), int(H * feet_y - 42)))
        f.alpha_composite(sp, (int(W * cx - disp_w / 2), int(H * feet_y - sp.height)))
        frames.append(f.convert("RGB").resize((390, 844), Image.LANCZOS))
    prev = Image.new("RGB", (390 * 3 + 24, 844), (10, 10, 12))
    for i, fr in enumerate(frames):
        prev.paste(fr, (i * (390 + 12), 0))
    prev.save(os.path.join(BASE, "preview-081-splash.png"), optimize=True)
    print("preview-081-splash.png", prev.size)

    # check de halo: sprites sobre fondo oscuro y claro
    chk = Image.new("RGB", (900, 500), (18, 24, 20))
    for i, sp in enumerate([brinco, aterriza]):
        s = sp.resize((420, round(sp.height * 420 / sp.width)), Image.LANCZOS)
        chk.paste(s, (15 + i * 450, 250 - s.height // 2), s)
    chk.save(os.path.join(BASE, "check-081-sprites-oscuro.png"), optimize=True)
    print("check-081-sprites-oscuro.png", chk.size)
