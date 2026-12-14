#!/usr/bin/env python3
"""Borikén 0.9.6 build 27 — portraits de Sombras aprobados por
William (un solo círculo por dificultad, sin círculos solapados):

- Normal: sombra negra sola
  concepts/0.9.6/sombra-negra-aprobada.webp
- Hard: dúo negra+violeta en UN portrait con marco negro/violeta
  concepts/0.9.6/sombra-duo-hard-aprobada.webp
- Caos: fusión negra/violeta en UN portrait (opción 1)
  concepts/0.9.6/sombra-fusion-caos-aprobada.webp

    python3 tools/add_assets_096.py

Frames Ceiba de Caona/Kukú: concepts/0.9.6/frames-ceiba-
aprobados.webp trae ambos (izquierdo con coquí = Kukú, derecho
con heliconia = Caona); se recorta cada uno con centro y
exterior transparentes. Cada fuente se reduce a PNG 512x512 (como sombra-spawn)
con alfa fuera del círculo del marco: sin esquinas cuadradas ni
halo cuadrado sobre la tarjeta/panel. Instala en xcassets +
AssetsBase64 + assets-b64 siguiendo el pipeline existente
(tools/make_assets_b64.py): chunk-000 lleva SOLO la ruta destino
y el base64 va en chunk-001, chunk-002... de 120.000 caracteres.
Idempotente; verifica SHA-256 reconstruyendo como el workflow CI
(chunk-000 = destino, datos desde chunk-001).
"""
import base64
import hashlib
import io
import json
import pathlib
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parent.parent
XCASSETS = ROOT / "ProyectoGravedad" / "Assets.xcassets"
B64DIR = ROOT / "AssetsBase64"
CHUNKDIR = ROOT / "assets-b64"
CHUNK = 120_000
SIZE = 512

# Frames Ceiba aprobados (una imagen con ambos): izquierdo con
# coquí = Kukú, derecho con heliconia = Caona. Centros/radios
# medidos sobre la fuente 1792x1344.
CEIBA = [
    ("marco-ceiba-kuku", 465, 635, 298, 415, "left"),
    ("marco-ceiba-caona", 1354, 637, 300, 421, "right"),
]
CEIBA_SIDE = 980  # lienzo cuadrado centrado en la abertura

ASSETS = [
    ("sombra-negra", "concepts/0.9.6/sombra-negra-aprobada.webp"),
    ("sombra-duo-hard", "concepts/0.9.6/sombra-duo-hard-aprobada.webp"),
    ("sombra-fusion-caos",
     "concepts/0.9.6/sombra-fusion-caos-aprobada.webp"),
]


def portrait_png(src: pathlib.Path) -> bytes:
    """512x512 con alfa circular (borde suavizado a 4x)."""
    im = Image.open(src).convert("RGB")
    if im.size[0] != im.size[1]:
        lado = min(im.size)
        x = (im.size[0] - lado) // 2
        y = (im.size[1] - lado) // 2
        im = im.crop((x, y, x + lado, y + lado))
    im = im.resize((SIZE, SIZE), Image.LANCZOS).convert("RGBA")
    escala = 4
    mascara = Image.new("L", (SIZE * escala, SIZE * escala), 0)
    radio = SIZE * escala * 0.498
    centro = SIZE * escala / 2
    ImageDraw.Draw(mascara).ellipse(
        [centro - radio, centro - radio,
         centro + radio, centro + radio], fill=255)
    mascara = mascara.resize((SIZE, SIZE), Image.LANCZOS)
    im.putalpha(mascara)
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def ceiba_frame_png(src: pathlib.Path, cx: int, cy: int,
                    inner: int, outer: int, half: str) -> bytes:
    """Recorta un frame Ceiba: centro y exterior transparentes,
    anillo de piedra/raíces intacto y hojas fuera del anillo
    por clave de luminancia (el fondo es casi negro)."""
    im = Image.open(src).convert("RGB")
    side = CEIBA_SIDE
    x0, y0 = cx - side // 2, cy - side // 2
    canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    sx0, sy0 = max(0, x0), max(0, y0)
    sx1, sy1 = min(im.size[0], x0 + side), min(im.size[1], y0 + side)
    canvas.paste(im.crop((sx0, sy0, sx1, sy1)),
                 (sx0 - x0, sy0 - y0))
    centro = side / 2
    def elipse(radio):
        return [centro - radio, centro - radio,
                centro + radio, centro + radio]
    # Anillo geométrico completo.
    anillo = Image.new("L", (side, side), 0)
    d = ImageDraw.Draw(anillo)
    d.ellipse(elipse(outer + 8), fill=255)
    d.ellipse(elipse(inner - 2), fill=0)
    # Hojas/raíces/ornamento fuera del anillo por luminancia.
    lum = canvas.convert("L").point(
        lambda v: max(0, min(255, int((v - 30) * 255 / 45))))
    fuera = Image.new("L", (side, side), 255)
    ImageDraw.Draw(fuera).ellipse(elipse(outer + 8), fill=0)
    alpha = ImageChops.lighter(
        anillo, ImageChops.multiply(lum, fuera))
    # Centro limpio (la abertura) y sin contaminar del otro frame.
    d = ImageDraw.Draw(alpha)
    d.ellipse(elipse(inner - 2), fill=0)
    if half == "left":
        d.rectangle([896 - x0, 0, side, side], fill=0)
    else:
        d.rectangle([0, 0, 896 - x0, side], fill=0)
    alpha = alpha.filter(ImageFilter.GaussianBlur(1.2))
    canvas.putalpha(alpha)
    canvas = canvas.resize((SIZE, SIZE), Image.LANCZOS)
    buf = io.BytesIO()
    canvas.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def install(data: bytes, target: str, b64_name: str) -> None:
    """Binario en su sitio + AssetsBase64 + chunks (make_assets_b64)."""
    dest = ROOT / target
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    b64 = base64.b64encode(data).decode()
    wrapped = "\n".join(b64[i:i + 76] for i in range(0, len(b64), 76))
    (B64DIR / f"{b64_name}.b64").write_text(target + "\n" + wrapped + "\n")
    out = CHUNKDIR / b64_name
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("chunk-*"):
        old.unlink()
    # chunk-000: SOLO la ruta destino (auditoría 0.9.6). El
    # workflow hace read_text().strip() de chunk-000 como ruta y
    # concatena chunk-001... como base64.
    (out / "chunk-000").write_text(target + "\n")
    pieces = [b64[i:i + CHUNK] for i in range(0, len(b64), CHUNK)]
    for i, piece in enumerate(pieces, start=1):
        (out / f"chunk-{i:03d}").write_text(piece + "\n")
    # Verificación como CI: destino de chunk-000 + datos 001...
    destino = (out / "chunk-000").read_text().strip()
    assert destino == target and "\n" not in destino, b64_name
    joined = "".join(
        (out / f"chunk-{i:03d}").read_text().strip()
        for i in range(1, len(pieces) + 1))
    assert hashlib.sha256(base64.b64decode(joined)).hexdigest() == \
        hashlib.sha256(data).hexdigest(), b64_name
    print(f"{b64_name}: {len(data)} bytes, "
          f"chunk-000 + {len(pieces)} chunks de datos, "
          f"sha256 {hashlib.sha256(data).hexdigest()[:12]}")


def main() -> int:
    for name, cx, cy, inner, outer, half in CEIBA:
        fuente = "concepts/0.9.6/frames-ceiba-aprobados.webp"
        src = ROOT / fuente
        if not src.exists():
            print(f"Falta la fuente aprobada: {fuente}",
                  file=sys.stderr)
            return 1
        imageset = XCASSETS / f"{name}.imageset"
        imageset.mkdir(parents=True, exist_ok=True)
        (imageset / "Contents.json").write_text(json.dumps({
            "images": [{"filename": f"{name}.png",
                        "idiom": "universal", "scale": "1x"}],
            "info": {"author": "xcode", "version": 1}},
            indent=2) + "\n")
        install(ceiba_frame_png(src, cx, cy, inner, outer, half),
                f"ProyectoGravedad/Assets.xcassets/"
                f"{name}.imageset/{name}.png",
                f"{name}.png")
    for name, fuente in ASSETS:
        src = ROOT / fuente
        if not src.exists():
            print(f"Falta la fuente aprobada: {fuente}",
                  file=sys.stderr)
            return 1
        imageset = XCASSETS / f"{name}.imageset"
        imageset.mkdir(parents=True, exist_ok=True)
        (imageset / "Contents.json").write_text(json.dumps({
            "images": [{"filename": f"{name}.png",
                        "idiom": "universal", "scale": "1x"}],
            "info": {"author": "xcode", "version": 1}},
            indent=2) + "\n")
        install(portrait_png(src),
                f"ProyectoGravedad/Assets.xcassets/"
                f"{name}.imageset/{name}.png",
                f"{name}.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
