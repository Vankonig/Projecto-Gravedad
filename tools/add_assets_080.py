#!/usr/bin/env python3
"""Borikén 0.8.0 (build 12) — instala el arte de concepts/0.8.0/ en
xcassets + AssetsBase64 (después: `python3 tools/make_assets_b64.py`).

    python3 tools/add_assets_080.py

14 assets: marcos elementales x5, Caona x3 (normal/dolor/celebra),
checks x3 (verde / caos verde con filo violeta / vacío, este último
REEMPLAZA el check-vacio viejo), panel-piedra y boton-piedra/-activo.

Por qué panel y botón se reescalan al instalar (9-slice de SpriteKit):
las esquinas de un `centerRect` NO se escalan: se dibujan al tamaño en
puntos de la textura. La fuente del botón (1024x432 a 1x) dejaría
esquinas de 174 pt y el botón se rompería. Se instala a 780x156
declarado 3x (260x52 pt, el botón típico): esquinas de 44x12,5 pt con
centerRect (0,17, 0,24, 0,66, 0,52), y el centro estira para anchos
118-300 y altos 44-62 sin deformar los rombos laterales.
El panel se instala a 662x1040 declarado 2x (331x520 pt, el panel
contenido típico: 85% de 390): esquinas de ~40x36 pt con centerRect
(0,12, 0,07, 0,76, 0,86); el aplastado vertical es del 9% y no se nota
en piedra tallada. El resto va tal cual salió de concepts/0.8.0/.

Idempotente: vuelve a escribir los mismos bytes.
"""
import base64
import io
import json
import pathlib
import sys

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "concepts" / "0.8.0"
XCASSETS = ROOT / "ProyectoGravedad" / "Assets.xcassets"
B64DIR = ROOT / "AssetsBase64"

# nombre -> (ruta fuente, escala declarada, tamaño instalado o None=tal cual)
ASSETS = {
    "marco-juey": ("marcos/marco-juey.png", "1x", None),
    "marco-guaba": ("marcos/marco-guaba.png", "1x", None),
    "marco-culebron": ("marcos/marco-culebron.png", "1x", None),
    "marco-mucaro": ("marcos/marco-mucaro.png", "1x", None),
    "marco-sapo": ("marcos/marco-sapo.png", "1x", None),
    "caona-normal": ("caona/caona-normal.png", "1x", None),
    "caona-dolor": ("caona/caona-dolor.png", "1x", None),
    "caona-celebra": ("caona/caona-celebra.png", "1x", None),
    "check-verde": ("checks/check-verde.png", "1x", None),
    "check-caos": ("checks/check-caos.png", "1x", None),
    "check-vacio": ("checks/check-vacio.png", "1x", None),
    "panel-piedra": ("panel/panel-piedra.png", "2x", (662, 1040)),
    "boton-piedra": ("panel/boton-piedra.png", "3x", (780, 156)),
    "boton-piedra-activo": ("panel/boton-piedra-activo.png", "3x", (780, 156)),
}


def contents_json(name: str, scale: str) -> dict:
    return {
        "images": [
            {"filename": f"{name}.png", "idiom": "universal", "scale": scale}
        ],
        "info": {"author": "xcode", "version": 1},
    }


def main() -> int:
    for name, (rel, scale, size) in ASSETS.items():
        src = SRC / rel
        if not src.exists():
            print(f"FALTA: {src}", file=sys.stderr)
            return 1
        if size is None:
            data = src.read_bytes()
        else:
            im = Image.open(src).convert("RGBA").resize(size, Image.LANCZOS)
            buf = io.BytesIO()
            im.save(buf, format="PNG", optimize=True)
            data = buf.getvalue()
        imageset = XCASSETS / f"{name}.imageset"
        imageset.mkdir(parents=True, exist_ok=True)
        (imageset / f"{name}.png").write_bytes(data)
        (imageset / "Contents.json").write_text(
            json.dumps(contents_json(name, scale), indent=2) + "\n")
        target = f"ProyectoGravedad/Assets.xcassets/{name}.imageset/{name}.png"
        b64 = base64.b64encode(data).decode("ascii")
        wrapped = "\n".join(b64[i:i + 76] for i in range(0, len(b64), 76))
        (B64DIR / f"{name}.png.b64").write_text(target + "\n" + wrapped + "\n")
        print(f"{name}: {len(data)} bytes @{scale} -> xcassets + AssetsBase64")
    print(f"OK: {len(ASSETS)} assets enganchados; ahora make_assets_b64.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
