#!/usr/bin/env python3
"""Genera assets-b64/ en el formato que decodifica el workflow remoto.

Fuente: AssetsBase64/*.b64 (primera línea = ruta destino, resto = base64).
Salida, por asset: assets-b64/<nombre>/chunk-000 con SOLO la ruta destino
(el workflow hace read_text().strip() de todo el archivo) y chunk-001,
chunk-002... con el base64 en trozos, en orden de sorted().
"""
import base64
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "AssetsBase64"
DST = ROOT / "assets-b64"
CHUNK = 120_000  # caracteres base64 por chunk


def main() -> int:
    files = sorted(SRC.glob("*.b64"))
    if not files:
        print("No hay AssetsBase64/*.b64", file=sys.stderr)
        return 1
    if DST.exists():
        shutil.rmtree(DST)
    for f in files:
        text = f.read_text()
        target, _, rest = text.partition("\n")
        target = target.strip()
        b64 = "".join(rest.split())  # sin saltos ni espacios
        base64.b64decode(b64, validate=True)  # falla si la fuente está rota
        name = f.name[: -len(".b64")]  # p. ej. gem0.png
        out = DST / name
        out.mkdir(parents=True)
        (out / "chunk-000").write_text(target + "\n")
        pieces = [b64[i : i + CHUNK] for i in range(0, len(b64), CHUNK)] or [""]
        for i, piece in enumerate(pieces, start=1):
            (out / f"chunk-{i:03d}").write_text(piece + "\n")
        print(f"{name}: {target} ({len(pieces)} chunks de datos)")
    print(f"OK: {len(files)} assets en {DST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
