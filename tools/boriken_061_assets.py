#!/usr/bin/env python3
"""Borikén 0.6.1 (build 9) — SOLO arte nuevo. NO toca código Swift ni
project.yml. NO sube a GitHub. Solo emite PNG en concepts/0.6.1/.

Piezas:
  gema-sol.png 192 / gema-sol-grande.png 512 (sol geométrico ORIGINAL,
    sin cara, dorado+naranja; tablero ~59 pt)
  fondo-menu-noche.png 1170x2532 (El Yunque de noche, sin texto)
  check-dorado.png / check-violeta.png / check-vacio.png 256
    (círculos de piedra, legibles a tamaño de nodo)
  caos-marca.png 512 (remolino violeta/negro, sin calavera)
  tinte-caos.png 512 (vignette violeta procedural, reutilizable)
  liberacion.png 1024x1280 (versión JUEY: el cangrejo sano emerge del
    cristal violeta roto con luz dorada)
  preview-061-arte.png (lámina de contacto)

Reglas: piedra tallada moderna aprobada; patrones geométricos ORIGINALES;
sin soles con cara, sin petroglifos reales; Caona 2/3 y Kukú marrón 3 no
se tocan; no se toca el icono.

Crudos (modelo de imágenes, inspeccionados a ojo): concepts/0.6.1/_raw/
Uso:  python3 tools/boriken_061_assets.py
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
CON = ROOT / "concepts" / "0.6.1"
RAW = CON / "_raw"

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def raw(tag):
    hits = [h for h in RAW.glob(f"*{tag}*")
            if h.suffix.lower() in (".webp", ".png", ".jpg")]
    assert len(hits) == 1, (tag, hits)
    return Image.open(hits[0]).convert("RGB")


def white_cut(img, thresh=238, span=48):
    """Quita el blanco plano, alfa suave en el filo (patrón 0.6.0)."""
    a = np.asarray(img).astype(float)
    white = np.min(a, axis=2)
    alpha = np.clip((thresh - white) / span, 0, 1)
    out = Image.fromarray(np.dstack(
        [np.clip(a, 0, 255), alpha * 255]).astype(np.uint8))
    m = out.getchannel("A").point(lambda v: 255 if v > 24 else 0)
    return out.crop(m.getbbox())


def emit(name, img):
    img.save(CON / f"{name}.png", optimize=True)
    print(f"{name}.png  {img.size}  {img.mode}  "
          f"{(CON / f'{name}.png').stat().st_size:,} bytes")


def audit(name, img, max_white=0):
    a = np.asarray(img.convert("RGBA"))
    alpha = a[:, :, 3]
    whiteish = ((np.min(a[:, :, :3], axis=2) > 245) & (alpha > 24)).sum()
    corners = (alpha[0, 0], alpha[0, -1], alpha[-1, 0], alpha[-1, -1])
    print(f"  audit {name}: px casi-blancos con alfa={whiteish} "
          f"esquinas alfa={corners}")
    assert whiteish <= max_white, (name, whiteish)


# --- 1. Gema del sol ------------------------------------------------------
sol = white_cut(raw("gem-asset"))
audit("gema-sol (crudo recortado)", sol)
emit("gema-sol", sol.resize((192, 192), Image.LANCZOS))
emit("gema-sol-grande", sol.resize((512, 512), Image.LANCZOS))

# --- 2. Fondo de menús ----------------------------------------------------
fondo = raw("menu-back")
assert fondo.size == (1170, 2532), fondo.size
fondo.save(CON / "fondo-menu-noche.png", optimize=True)
arr = np.asarray(fondo.convert("L")).astype(float)
print(f"fondo-menu-noche.png  {fondo.size}  RGB  "
      f"{(CON / 'fondo-menu-noche.png').stat().st_size:,} bytes  "
      f"brillo medio={arr.mean():.1f}  "
      f"tercio superior={arr[:844].mean():.1f}  "
      f"tercio inferior={arr[1688:].mean():.1f}")

# --- 3. Checks: la lámina trae 3 discos en fila, se parten en tercios ----
sheet = raw("hand-car")
w, h = sheet.size
third = w // 3
names = ["check-dorado", "check-violeta", "check-vacio"]
for i, name in enumerate(names):
    disc = white_cut(sheet.crop((i * third, 0, (i + 1) * third, h)))
    audit(name, disc)
    emit(name, disc.resize((256, 256), Image.LANCZOS))

# --- 4. Marca Caos (remolino; la calavera no hizo falta) ------------------
caos = white_cut(raw("map-marker"))
audit("caos-marca (crudo recortado)", caos)
emit("caos-marca", caos.resize((512, 512), Image.LANCZOS))

# --- 4b. Tinte Caos: vignette violeta procedural ---------------------------
S = 512
yy, xx = np.mgrid[0:S, 0:S]
cx = (xx - S / 2) / (S / 2)
cy = (yy - S / 2) / (S / 2)
r = np.sqrt(cx ** 2 + cy ** 2)  # 0 centro, ~1.41 esquinas
alpha = np.clip((r - 0.45) / 0.95, 0, 1) ** 1.6 * 175
rgba = np.zeros((S, S, 4), dtype=np.uint8)
rgba[:, :, 0] = 48
rgba[:, :, 1] = 12
rgba[:, :, 2] = 96
rgba[:, :, 3] = alpha.astype(np.uint8)
tinte = Image.fromarray(rgba, "RGBA")
tinte.save(CON / "tinte-caos.png", optimize=True)
print(f"tinte-caos.png  {tinte.size}  RGBA  "
      f"{(CON / 'tinte-caos.png').stat().st_size:,} bytes  "
      f"alfa centro={alpha[S//2, S//2]:.0f}  alfa esquina={alpha[0, 0]:.0f}")

# --- 5. Liberación (versión JUEY) ------------------------------------------
lib = raw("liberation-celebra")
assert lib.size == (1024, 1280), lib.size
lib.save(CON / "liberacion.png", optimize=True)
print(f"liberacion.png  {lib.size}  RGB  "
      f"{(CON / 'liberacion.png').stat().st_size:,} bytes")

print("OK: 10 PNG finales en concepts/0.6.1/")
