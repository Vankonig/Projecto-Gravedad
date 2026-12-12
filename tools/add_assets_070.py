#!/usr/bin/env python3
"""Borikén 0.7.0 — engancha el arte nuevo de concepts/0.6.1/ en xcassets + AssetsBase64.

    python3 tools/add_assets_070.py

14 PNG de concepts/0.6.1/ (ver INVENTARIO-061.md; preview-061-arte.png
NO es un asset y no se engancha):
  gema-sol, gema-sol-grande, fondo-menu-noche, check-dorado,
  check-violeta, check-vacio, caos-marca, tinte-caos, liberacion,
  boss-mira-juey, boss-mira-guaba, boss-mira-culebron, boss-mira-mucaro,
  boss-mira-sapo.

Por asset escribe:
  ProyectoGravedad/Assets.xcassets/<nombre>.imageset/<nombre>.png
  ProyectoGravedad/Assets.xcassets/<nombre>.imageset/Contents.json
  AssetsBase64/<nombre>.png.b64   (1a linea = ruta destino en el repo,
                                   resto = base64 del PNG)
Después hay que correr `python3 tools/make_assets_b64.py` para
regenerar assets-b64/ (chunks) y verificar el decode como CI.
Idempotente: vuelve a copiar y sobrescribe los mismos bytes.
"""
import base64
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "concepts" / "0.6.1"
XCASSETS = ROOT / "ProyectoGravedad" / "Assets.xcassets"
B64DIR = ROOT / "AssetsBase64"

ASSETS = [
    "gema-sol", "gema-sol-grande", "fondo-menu-noche",
    "check-dorado", "check-violeta", "check-vacio",
    "caos-marca", "tinte-caos", "liberacion",
    "boss-mira-juey", "boss-mira-guaba", "boss-mira-culebron",
    "boss-mira-mucaro", "boss-mira-sapo",
]


def contents_json(name: str) -> dict:
    return {
        "images": [
            {"filename": f"{name}.png", "idiom": "universal", "scale": "1x"}
        ],
        "info": {"author": "xcode", "version": 1},
    }


def main() -> int:
    for name in ASSETS:
        src = SRC / f"{name}.png"
        if not src.exists():
            print(f"FALTA: {src}", file=sys.stderr)
            return 1
        data = src.read_bytes()
        imageset = XCASSETS / f"{name}.imageset"
        imageset.mkdir(parents=True, exist_ok=True)
        (imageset / f"{name}.png").write_bytes(data)
        (imageset / "Contents.json").write_text(
            json.dumps(contents_json(name), indent=2) + "\n")
        target = f"ProyectoGravedad/Assets.xcassets/{name}.imageset/{name}.png"
        b64 = base64.b64encode(data).decode("ascii")
        # 76 caracteres por linea, como los .b64 existentes.
        wrapped = "\n".join(b64[i:i + 76] for i in range(0, len(b64), 76))
        (B64DIR / f"{name}.png.b64").write_text(target + "\n" + wrapped + "\n")
        print(f"{name}: {len(data)} bytes -> xcassets + AssetsBase64")
    print(f"OK: {len(ASSETS)} assets enganchados")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
