#!/usr/bin/env python3
"""Borikén 0.6.1 (build 9) — versiones "el boss te mira" de los 5 animales.
SOLO arte nuevo. NO toca código Swift ni project.yml. NO sube a GitHub.

Piezas (5 PNG finales, 512x512, fondo oscuro RGB, sin alfa):
  boss-mira-juey.png / boss-mira-guaba.png / boss-mira-culebron.png /
  boss-mira-mucaro.png / boss-mira-sapo.png

Método: el modelo de imágenes editó el INTERIOR corrupto de cada
medallón (concepts/0.6.0/_sanos_src/<animal>-corrupto-interior.png,
misma pose/composición): el animal queda tragado por la oscuridad,
casi una silueta de piedra oscura con un filo violeta apenas
insinuado, y sus dos ojos brillan violetas mirando al espectador —
ese es el detalle que cuenta la historia (el boss te mira antes de
pelear). Sin marco circular ni medallón, sin texto. Aquí solo se
reducen los crudos 1024 a 512 y se auditan.

Crudos (modelo de imágenes, inspeccionados a ojo):
concepts/0.6.1/_raw/media-generation-edit-the-first-image-keep-the-0-*.webp
Uso:  python3 tools/boriken_061_boss_mira.py
Después: python3 tools/boriken_061_preview.py  (lámina con la sección 5)
"""
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CON = ROOT / "concepts" / "0.6.1"
RAW = CON / "_raw"

# crudo (por hash del nombre de archivo) -> nombre final
MAP = {
    "dfe72066": ("boss-mira-juey", "Juey (cangrejo)"),
    "1fbcecc1": ("boss-mira-guaba", "Guabá (araña látigo)"),
    "9dba8eba": ("boss-mira-culebron", "Culebrón (boa)"),
    "a7a317cc": ("boss-mira-mucaro", "Múcaro (búho)"),
    "aab893cd": ("boss-mira-sapo", "Sapo Concho"),
}


def raw(tag):
    hits = [h for h in RAW.glob(f"*{tag}*")
            if h.suffix.lower() in (".webp", ".png", ".jpg")]
    assert len(hits) == 1, (tag, hits)
    return Image.open(hits[0]).convert("RGB")


def audit(name, img):
    """Brillo medio (debe ser muy oscuro) y píxeles de brillo violeta
    (B alto, R bajo, G bajo): los ojos brillantes + cristales."""
    a = np.asarray(img).astype(int)
    lum = a.mean(axis=2)
    violet = ((a[:, :, 2] > 120) & (a[:, :, 2] > a[:, :, 0] + 40)
              & (a[:, :, 1] < 140)).sum()
    print(f"  audit {name}: brillo medio={lum.mean():.1f}/255  "
          f"px violeta brillante={violet:,}")
    assert img.size == (512, 512), (name, img.size)
    assert lum.mean() < 45, (name, "demasiado claro para ser sombra")
    assert violet > 200, (name, "sin brillo violeta visible")


for tag, (name, label) in MAP.items():
    src = raw(tag)
    assert src.size == (1024, 1024), (tag, src.size)
    out = src.resize((512, 512), Image.LANCZOS)
    out.save(CON / f"{name}.png", optimize=True)
    print(f"{name}.png  {out.size}  {out.mode}  "
          f"{(CON / f'{name}.png').stat().st_size:,} bytes  [{label}]")
    audit(name, out)

print("OK: 5 PNG finales en concepts/0.6.1/")
