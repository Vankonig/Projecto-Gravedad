#!/usr/bin/env python3
"""Borikén 0.6.0 (build 8) — versiones SANAS de los 5 animales del Bestiario.
SOLO arte nuevo. NO toca código Swift ni project.yml. NO sube a GitHub.

Piezas (10 PNG finales):
  juey-sano.png 760 / bestiario-juey-sano.png 512
  guaba-sana.png 760 / bestiario-guaba-sana.png 512
  culebron-sano.png 760 / bestiario-culebron-sano.png 512
  mucaro-sano.png 760 / bestiario-mucaro-sano.png 512
  sapo-sano.png 760 / bestiario-sapo-sano.png 512

Método (igual que boriken_060_assets.py): el modelo de imágenes editó
solo el INTERIOR de cada medallón corrupto (misma pose/composición, sin
cristales violetas, sin brillo poseído, colores vivos de día, sin collar
ni gema en múcaro/sapo); aquí se reaplica el mismo medallón procedural
0.3.0 (piedra oscura + oro, rombos originales) en 760 y 512, con acento
SANO por animal (nada violeta). Los corruptos NO se tocan:
bestiario-juey/guaba/culebron (0.5.0, 512), mucaro-retrato/sapo-retrato
y bestiario-mucaro/sapo (0.6.0).

Regla del Bestiario: antes de liberar al animal solo se muestra su
versión corrupta; la sana aparece bloqueada con candado/sombra hasta
liberarlo, y después se muestra también al lado (o al tocarla). Eso lo
implementa el agente de escenas; aquí solo se entregan los nombres.

Crudos editados: concepts/0.6.0/_sanos_src/<animal>-sano-raw.webp
(interiores corruptos de origen: <animal>-corrupto-interior.png).
Uso:  python3 tools/boriken_060_sanos.py
Después: python3 tools/make_assets_b64.py  (regenera assets-b64/ entero)
"""
import importlib.util
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
XC = ROOT / "ProyectoGravedad" / "Assets.xcassets"
B64 = ROOT / "AssetsBase64"
CON = ROOT / "concepts" / "0.6.0"
SRC = CON / "_sanos_src"

_spec = importlib.util.spec_from_file_location(
    "boriken_030", ROOT / "tools" / "boriken_030_assets.py")
B30 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B30)
medallion = B30.medallion

# animal: (crudo sano, acento sano RGB, etiqueta)
ANIMALS = {
    "juey": ("juey-sano-raw.webp", (200, 64, 40), "Juey (cangrejo)"),
    "guaba": ("guaba-sana-raw.webp", (46, 158, 140), "Guabá (araña látigo)"),
    "culebron": ("culebron-sano-raw.webp", (198, 140, 60), "Culebrón (boa)"),
    "mucaro": ("mucaro-sano-raw.webp", (190, 120, 50), "Múcaro (búho)"),
    "sapo": ("sapo-sano-raw.webp", (96, 160, 74), "Sapo Concho"),
}

# nombre de retrato sano por animal (femenino donde toca)
PORTRAIT = {"juey": "juey-sano", "guaba": "guaba-sana",
            "culebron": "culebron-sano", "mucaro": "mucaro-sano",
            "sapo": "sapo-sano"}

TARGETS = {}


def emit(name, img):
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
    import base64
    data = local.read_bytes()
    (B64 / f"{fname}.b64").write_text(
        rel + "\n" + base64.encodebytes(data).decode())
    TARGETS[fname] = (local, len(data), img.size, img.mode)
    return local


FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def label(d, xy, txt, n=26):
    d.text(xy, txt, font=ImageFont.truetype(FB, n), fill=(250, 238, 214),
           anchor="mm")


def contact_sheet(A, corrupt):
    """Antes/después por animal: corrupto 512 | sano 760 (a 360) |
    medallón sano 512 (a 360) | medallón sano a 60 px."""
    W, H = 1560, 2400
    img = Image.new("RGB", (W, H), (26, 26, 36))
    d = ImageDraw.Draw(img)
    label(d, (W // 2, 40), "Borikén 0.6.0 — versiones SANAS del Bestiario (5)", 34)
    label(d, (W // 2, 78),
          "corrupto (izq.) vs sano (der.) — misma pose, sin cristales violetas",
          22)
    y = 120
    for name, (_, _, tag) in ANIMALS.items():
        p = PORTRAIT[name]
        label(d, (W // 2, y), tag, 26)
        row = y + 30
        for j, (im, cap) in enumerate((
                (corrupt[name], "corrupto 512"),
                (A[p], "sano 760"),
                (A[f"bestiario-{p}"], "bestiario sano 512"))):
            t = im.copy()
            t.thumbnail((360, 360), Image.LANCZOS)
            img.paste(t, (30 + j * 400 + (360 - t.width) // 2,
                          row + (360 - t.height) // 2),
                      t if t.mode == "RGBA" else None)
            label(d, (210 + j * 400, row + 392), cap, 22)
        # medallón sano a 60 px reales, como se ve en la lista del Bestiario
        small = A[f"bestiario-{p}"].resize((60, 60), Image.LANCZOS)
        img.paste(small, (1330, row + 150), small)
        label(d, (1360, row + 250), "a 60 px", 22)
        y = row + 430
    d.text((W // 2, H - 24), "Sanos bloqueados con candado hasta liberar "
           "al animal — lo pone el código, no el PNG · Sin soles con cara",
           font=ImageFont.truetype(FB, 22), fill=(180, 170, 150),
           anchor="mm")
    return img


def main():
    A = {}
    corrupt = {}
    for name, (rawfile, accent, _tag) in ANIMALS.items():
        raw = Image.open(SRC / rawfile).convert("RGB")
        p = PORTRAIT[name]
        A[p] = medallion(raw, accent, size=760)
        A[f"bestiario-{p}"] = medallion(raw, accent, size=512)
        # corrupto de referencia para la lámina antes/después
        if name in ("juey", "guaba", "culebron"):
            corrupt[name] = Image.open(
                ROOT / "concepts" / "0.5.0" / f"bestiario-{name}.png")
        else:
            corrupt[name] = Image.open(CON / f"{name}-retrato.png")
    for fname_name, im in A.items():
        emit(fname_name, im)
    contact_sheet(A, corrupt).save(CON / "preview-060-sanos.png")
    for fname, (local, size, dims, mode) in sorted(TARGETS.items()):
        print(f"{fname:28} {dims[0]}x{dims[1]:<6} {mode:5} {size:>10,} bytes")
    print("Lámina: concepts/0.6.0/preview-060-sanos.png")
    print("Después: python3 tools/make_assets_b64.py")


if __name__ == "__main__":
    main()
