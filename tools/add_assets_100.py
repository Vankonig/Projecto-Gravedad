#!/usr/bin/env python3
"""Borikén 1.0.0 — assets nuevos desde concepts/1.0.0/.

    python3 tools/add_assets_100.py
    python3 tools/make_assets_b64.py   # regenera assets-b64/ (pipeline)

- Icono D (concepts/1.0.0/icono-1.0.0.webp): recorte interior sin las
  esquinas negras redondeadas -> AppIcon completo (1024 + iPhone),
  PNG sin alfa, como en 0.9.0.
- Fotos pantalla completa JPG 720x1280 q82 (como historia-1..4 en
  0.9.7): intro-1.0.0, liberado-<animal> x10, quebrantador-derrotado,
  fin.
- Portraits de los 6 animales nuevos recortados de su foto de
  liberado (mismo animal/foto): <animal>-sano JPG 512x512
  (cotorra, murcielago, manati, carey, iguana, guaraguao).
- reloj-piedra-gema PNG 512 con alfa: cara de piedra del panel-piedra
  existente + marco de piedra marco-juey + agujas doradas + gema
  violeta gem4 en el centro (icono de Contra el Reloj).
- Galería: thumbs JPG 270x480 q80 desde fotos existentes:
  thumb-historia-1..4, thumb-intro-1.0.0, thumb-liberado-<animal> x10.

Instala binario en Assets.xcassets + AssetsBase64/*.b64 (primera
línea = ruta destino). Los chunks assets-b64/ los genera
tools/make_assets_b64.py: chunk-000 lleva SOLO la ruta destino y el
base64 va en chunk-001... de 120.000 caracteres. Idempotente.
No toca Swift ni sube nada a GitHub.
"""
import base64
import io
import json
import math
import pathlib
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parent.parent
XC = ROOT / "ProyectoGravedad/Assets.xcassets"
B64 = ROOT / "AssetsBase64"
SRC = ROOT / "concepts/1.0.0"

ANIMALES = ["juey", "culebron", "mucaro", "sapo-concho", "cotorra",
            "murcielago", "manati", "carey", "iguana", "guaraguao"]
# Recortes portrait (centro x, centro y, lado como fracción del
# ancho) medidos sobre cada foto de liberado 1152x2048.
PORTRAITS = {
    "cotorra": (0.55, 0.28, 0.88),
    "murcielago": (0.58, 0.34, 0.62),
    "manati": (0.45, 0.50, 0.88),
    "carey": (0.44, 0.46, 0.92),
    "iguana": (0.50, 0.40, 0.72),
    "guaraguao": (0.52, 0.27, 0.92),
}
CREADOS = []


def install(data: bytes, target: str, name: str) -> None:
    """Binario en su sitio + AssetsBase64/<name>.b64."""
    dest = ROOT / target
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    b = base64.b64encode(data).decode()
    (B64 / f"{name}.b64").write_text(
        target + "\n" + "\n".join(b[i:i + 76]
                                  for i in range(0, len(b), 76)) + "\n")
    CREADOS.append((name, target, len(data)))
    print(f"{name}: {len(data)} bytes -> {target}")


def imageset(name: str, ext: str, data: bytes) -> None:
    d = XC / f"{name}.imageset"
    d.mkdir(parents=True, exist_ok=True)
    (d / "Contents.json").write_text(json.dumps({
        "images": [{"filename": f"{name}.{ext}",
                    "idiom": "universal", "scale": "1x"}],
        "info": {"author": "xcode", "version": 1}}, indent=2) + "\n")
    install(data,
            f"ProyectoGravedad/Assets.xcassets/{name}.imageset/{name}.{ext}",
            f"{name}.{ext}")


def jpg(im: Image.Image, quality: int) -> bytes:
    buf = io.BytesIO()
    im.convert("RGB").save(buf, format="JPEG", quality=quality,
                           optimize=True)
    return buf.getvalue()


def foto(nombre: str, src: pathlib.Path) -> None:
    """Foto vertical pantalla completa 720x1280 (patrón historia)."""
    im = Image.open(src).convert("RGB")
    im.thumbnail((720, 1280), Image.LANCZOS)
    imageset(nombre, "jpg", jpg(im, 82))


def thumb(nombre: str, src: pathlib.Path) -> None:
    im = Image.open(src).convert("RGB").resize((270, 480), Image.LANCZOS)
    imageset(nombre, "jpg", jpg(im, 80))


def icono() -> None:
    im = Image.open(SRC / "icono-1.0.0.webp").convert("RGB")
    w, h = im.size
    inset = int(w * 0.122)  # fuera el negro de las esquinas redondeadas
    im = im.crop((inset, inset, w - inset, h - inset))
    sizes = {"icon-1024.png": 1024, "AppIcon60x60@3x.png": 180,
             "AppIcon60x60@2x.png": 120, "AppIcon40x40@3x.png": 120,
             "AppIcon40x40@2x.png": 80, "AppIcon29x29@3x.png": 87,
             "AppIcon29x29@2x.png": 58, "AppIcon20x20@3x.png": 60,
             "AppIcon20x20@2x.png": 40}
    for name, px in sizes.items():
        buf = io.BytesIO()
        im.resize((px, px), Image.LANCZOS).save(buf, format="PNG")
        install(buf.getvalue(),
                f"ProyectoGravedad/Assets.xcassets/AppIcon.appiconset/{name}",
                name)


def portrait(animal: str) -> None:
    cx, cy, lado_frac = PORTRAITS[animal]
    im = Image.open(SRC / "liberados" / f"{animal}.webp").convert("RGB")
    w, h = im.size
    lado = int(w * lado_frac)
    x = min(max(int(w * cx - lado / 2), 0), w - lado)
    y = min(max(int(h * cy - lado / 2), 0), h - lado)
    crop = im.crop((x, y, x + lado, y + lado)).resize((512, 512),
                                                       Image.LANCZOS)
    imageset(f"{animal}-sano", "jpg", jpg(crop, 85))


def reloj() -> None:
    """Reloj de piedra con gema, desde assets existentes."""
    S = 1024
    c = S // 2
    canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    # Cara: textura central del panel-piedra, en círculo.
    panel = Image.open(XC / "panel-piedra.imageset/panel-piedra.png")
    panel = panel.convert("RGB")
    pw, ph = panel.size
    lado = int(pw * 0.72)
    cara = panel.crop(((pw - lado) // 2, (ph - lado) // 2,
                       (pw + lado) // 2, (ph + lado) // 2))
    cara = cara.resize((860, 860), Image.LANCZOS)
    cara = ImageEnhance.Brightness(cara).enhance(1.15)
    mascara = Image.new("L", (860, 860), 0)
    ImageDraw.Draw(mascara).ellipse([0, 0, 860, 860], fill=255)
    canvas.paste(cara, (c - 430, c - 430), mascara)
    d = ImageDraw.Draw(canvas)
    # Aro dorado interior + marcas de hora.
    d.ellipse([c - 428, c - 428, c + 428, c + 428],
              outline=(201, 154, 74, 255), width=10)
    for i in range(12):
        a = math.radians(i * 30 - 90)
        r0, r1 = (212, 260) if i % 3 == 0 else (232, 260)
        ancho = 26 if i % 3 == 0 else 14
        d.line([c + r0 * math.cos(a), c + r0 * math.sin(a),
                c + r1 * math.cos(a), c + r1 * math.sin(a)],
               fill=(232, 190, 106, 255), width=ancho)
    # Agujas doradas: minutero a las 12, horario hacia las 4.
    def aguja(grados, largo, ancho):
        a = math.radians(grados - 90)
        px, py = math.cos(a), math.sin(a)
        nx, ny = -py, px
        cola = 70
        puntos = [(c + px * largo, c + py * largo),
                  (c + nx * ancho, c + ny * ancho),
                  (c - px * cola, c - py * cola),
                  (c - nx * ancho, c - ny * ancho)]
        d.polygon(puntos, fill=(240, 200, 110, 255),
                  outline=(90, 60, 20, 255), width=6)
    aguja(120, 172, 32)   # horario
    aguja(0, 238, 24)     # minutero
    # Marco de piedra existente sobre el borde.
    marco = Image.open(XC / "marco-juey.imageset/marco-juey.png")
    marco = marco.convert("RGBA").resize((S, int(S * marco.size[1] /
                                                 marco.size[0])),
                                         Image.LANCZOS)
    canvas.alpha_composite(marco, (0, (S - marco.size[1]) // 2))
    # Resplandor + gema violeta en el centro.
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([c - 150, c - 150, c + 150, c + 150],
                                 fill=(150, 60, 255, 110))
    canvas.alpha_composite(glow.filter(ImageFilter.GaussianBlur(45)))
    gema = Image.open(XC / "gem4.imageset/gem4.png").convert("RGBA")
    gema = gema.resize((176, 176), Image.LANCZOS)
    canvas.alpha_composite(gema, (c - 88, c - 88))
    canvas = canvas.resize((512, 512), Image.LANCZOS)
    buf = io.BytesIO()
    canvas.save(buf, format="PNG", optimize=True)
    imageset("reloj-piedra-gema", "png", buf.getvalue())


def main() -> int:
    fuentes = [SRC / "icono-1.0.0.webp", SRC / "intro-1.0.0.webp",
               SRC / "quebrantador-derrotado.webp", SRC / "fin.webp"] + \
              [SRC / "liberados" / f"{a}.webp" for a in ANIMALES]
    for f in fuentes:
        if not f.exists():
            print(f"Falta la fuente: {f}", file=sys.stderr)
            return 1
    icono()
    foto("intro-1.0.0", SRC / "intro-1.0.0.webp")
    for a in ANIMALES:
        foto(f"liberado-{a}", SRC / "liberados" / f"{a}.webp")
    foto("quebrantador-derrotado", SRC / "quebrantador-derrotado.webp")
    foto("fin", SRC / "fin.webp")
    for a in PORTRAITS:
        portrait(a)
    reloj()
    historia = ROOT / "concepts/historia"
    for i, src in enumerate(sorted(historia.glob("*.webp")), start=1):
        thumb(f"thumb-historia-{i}", src)
    thumb("thumb-intro-1.0.0", SRC / "intro-1.0.0.webp")
    for a in ANIMALES:
        thumb(f"thumb-liberado-{a}", SRC / "liberados" / f"{a}.webp")
    total = sum(n for _, _, n in CREADOS)
    print(f"OK: {len(CREADOS)} archivos, {total} bytes en total. "
          f"Ahora: python3 tools/make_assets_b64.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
