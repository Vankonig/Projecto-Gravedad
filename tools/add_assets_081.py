#!/usr/bin/env python3
"""Borikén 0.8.1 (build 13) — instala el arte de concepts/0.8.1/ en
xcassets + AssetsBase64 + assets-b64 (pipeline del proyecto).

    python3 tools/add_assets_081.py

5 assets: splash-fondo (selva nocturna Vankonig Studios, piedra
vacía; PNG 3,6 MB -> JPG calidad 88 al integrar, sin alfa que
perder), kuku-splash-brinca / kuku-splash-aterriza (Kukú marrón
sin collar, RGBA) y flecha-piedra-izquierda / -derecha (medallones
del Bestiario). `splash-sol-guardado.webp` NO se instala: es el
segundo favorito de William, guardado para un build futuro.

Solo escribe estos 5 (no regenera assets-b64 entero: ver la nota
del chunk obsoleto de check-vacio en NOTAS-0.8.0.md). Idempotente.
Verifica decode SHA de lo escrito en AssetsBase64 y en los chunks.
"""
import base64
import hashlib
import io
import json
import pathlib
import sys

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "concepts" / "0.8.1"
XCASSETS = ROOT / "ProyectoGravedad" / "Assets.xcassets"
B64DIR = ROOT / "AssetsBase64"
CHUNKDIR = ROOT / "assets-b64"
CHUNK = 120_000  # caracteres base64 por chunk (make_assets_b64.py)

# nombre -> (archivo fuente, extensión instalada, escala declarada)
ASSETS = {
    "splash-fondo": ("splash-fondo.png", "jpg", "1x"),
    "kuku-splash-brinca": ("kuku-splash-brinca.png", "png", "3x"),
    "kuku-splash-aterriza": ("kuku-splash-aterriza.png", "png", "3x"),
    "flecha-piedra-izquierda": ("flecha-piedra-izquierda.png", "png", "3x"),
    "flecha-piedra-derecha": ("flecha-piedra-derecha.png", "png", "3x"),
}


def installed_bytes(name: str, src: pathlib.Path, ext: str) -> bytes:
    if ext == "jpg":
        im = Image.open(src).convert("RGB")
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=88, optimize=True)
        return buf.getvalue()
    return src.read_bytes()


def main() -> int:
    for name, (rel, ext, scale) in ASSETS.items():
        src = SRC / rel
        if not src.exists():
            print(f"FALTA: {src}", file=sys.stderr)
            return 1
        data = installed_bytes(name, src, ext)
        sha = hashlib.sha256(data).hexdigest()

        imageset = XCASSETS / f"{name}.imageset"
        imageset.mkdir(parents=True, exist_ok=True)
        (imageset / f"{name}.{ext}").write_bytes(data)
        contents = {
            "images": [{"filename": f"{name}.{ext}",
                        "idiom": "universal", "scale": scale}],
            "info": {"author": "xcode", "version": 1},
        }
        (imageset / "Contents.json").write_text(
            json.dumps(contents, indent=2) + "\n")

        target = (f"ProyectoGravedad/Assets.xcassets/"
                  f"{name}.imageset/{name}.{ext}")
        b64 = base64.b64encode(data).decode()
        wrapped = "\n".join(b64[i:i + 76] for i in range(0, len(b64), 76))
        (B64DIR / f"{name}.{ext}.b64").write_text(target + "\n" + wrapped + "\n")

        out = CHUNKDIR / f"{name}.{ext}"
        out.mkdir(parents=True, exist_ok=True)
        for old in out.glob("chunk-*"):
            old.unlink()
        (out / "chunk-000").write_text(target + "\n")
        pieces = [b64[i:i + CHUNK] for i in range(0, len(b64), CHUNK)]
        for i, piece in enumerate(pieces, start=1):
            (out / f"chunk-{i:03d}").write_text(piece + "\n")

        # Verificación: lo que decodifica el pipeline = lo instalado.
        text = (B64DIR / f"{name}.{ext}.b64").read_text()
        _, _, rest = text.partition("\n")
        assert hashlib.sha256(
            base64.b64decode("".join(rest.split()))).hexdigest() == sha
        joined = "".join(
            (out / f"chunk-{i:03d}").read_text().strip()
            for i in range(1, len(pieces) + 1))
        assert hashlib.sha256(base64.b64decode(joined)).hexdigest() == sha
        print(f"{name}.{ext}: {len(data)} B, {len(pieces)} chunks, "
              f"SHA {sha[:12]} OK")
    print("OK: 5 assets 0.8.1 instalados (xcassets + b64 + chunks)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
