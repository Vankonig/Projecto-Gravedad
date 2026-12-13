#!/usr/bin/env python3
"""Borikén 0.9.0 — icono sol dorado (opción 10 de William), pantalla
del cemí y música original sintetizada por tramo.

    python3 tools/add_assets_090.py

- Icono: concepts/0.9.0/icono-sol-dorado.webp (1600x1600, esquinas
  redondeadas con blanco fuera) -> recorte interior 92% para que no
  quede blanco, PNG 1024 sin alfa + set iPhone completo.
- Cemí: concepts/0.8.2/splash-cemi-guardado.webp -> recorte superior
  sin el texto VANKONIG (la pantalla del cemí no lleva marca), JPG.
- Música: 5 loops originales sintetizados aquí (sin samples ni
  copyright): vereda lluvia, ceiba, cueva, noche múcaro, lodo sapo.
  12 s, 22050 Hz mono, fundido de loop en los extremos.
Instala en xcassets/Sounds + AssetsBase64 + assets-b64 (pipeline del
proyecto). Idempotente; verifica SHA-256 de chunks como CI.
"""
import base64
import hashlib
import io
import json
import math
import pathlib
import random
import struct
import sys
import wave

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
XCASSETS = ROOT / "ProyectoGravedad" / "Assets.xcassets"
SOUNDS = ROOT / "ProyectoGravedad" / "Sounds"
B64DIR = ROOT / "AssetsBase64"
CHUNKDIR = ROOT / "assets-b64"
CHUNK = 120_000


def install(data: bytes, target: str, b64_name: str) -> None:
    """Escribe el binario en su sitio + AssetsBase64 + chunks."""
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
    chunks = [b64[i:i + CHUNK] for i in range(0, len(b64), CHUNK)]
    for i, c in enumerate(chunks):
        body = (target + "\n" + c) if i == 0 else c
        (out / f"chunk-{i:03d}").write_text(body + "\n")
    # Verificación como CI: concatenar y decodificar.
    lines = (out / "chunk-000").read_text().strip().splitlines()
    joined = "".join(lines[1:]) + "".join(
        (out / f"chunk-{i:03d}").read_text().strip()
        for i in range(1, len(chunks)))
    assert hashlib.sha256(base64.b64decode(joined)).hexdigest() == \
        hashlib.sha256(data).hexdigest(), b64_name
    print(f"{b64_name}: {len(data)} bytes, {len(chunks)} chunks")


def icon() -> None:
    src = ROOT / "concepts" / "0.9.0" / "icono-sol-dorado.webp"
    im = Image.open(src).convert("RGB")
    w, h = im.size
    inset = int(w * 0.045)  # fuera las esquinas blancas redondeadas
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


def cemi() -> None:
    src = ROOT / "concepts" / "0.8.2" / "splash-cemi-guardado.webp"
    im = Image.open(src).convert("RGB")
    w, h = im.size
    im = im.crop((0, 0, w, int(h * 0.72)))  # sin el texto de abajo
    im = im.resize((900, int(900 * im.size[1] / im.size[0])), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=90, optimize=True)
    data = buf.getvalue()
    imageset = XCASSETS / "cemi-pantalla.imageset"
    imageset.mkdir(parents=True, exist_ok=True)
    (imageset / "Contents.json").write_text(json.dumps({
        "images": [{"filename": "cemi-pantalla.jpg", "idiom": "universal",
                    "scale": "1x"}],
        "info": {"author": "xcode", "version": 1}}, indent=2) + "\n")
    install(data,
            "ProyectoGravedad/Assets.xcassets/cemi-pantalla.imageset/cemi-pantalla.jpg",
            "cemi-pantalla.jpg")


# --- Música original sintetizada -------------------------------------
SR = 22050
SECONDS = 12.0


def tone(freq, t, dur, vol, decay=3.0, harmonics=(1.0, 0.35, 0.12)):
    if t < 0 or t > dur:
        return 0.0
    env = math.exp(-decay * t / dur) * min(1.0, t * 40)
    return vol * env * sum(
        a * math.sin(2 * math.pi * freq * (i + 1) * t)
        for i, a in enumerate(harmonics))


def render(events, noise_vol=0.0, noise_seed=1, drone=None):
    """events: (start, freq, dur, vol, decay). Loop con fundido cruzado."""
    n = int(SR * SECONDS)
    rng = random.Random(noise_seed)
    out = [0.0] * n
    lp = 0.0
    for i in range(n):
        t = i / SR
        v = 0.0
        if noise_vol:
            lp += 0.08 * (rng.uniform(-1, 1) - lp)  # lluvia suave
            v += noise_vol * lp
        if drone:
            f, vol = drone
            v += vol * (math.sin(2 * math.pi * f * t)
                        + 0.5 * math.sin(2 * math.pi * f * 1.5 * t))
        out[i] = v
    for start, freq, dur, vol, decay in events:
        i0 = int(start * SR)
        for j in range(int(dur * SR)):
            idx = (i0 + j) % n
            out[idx] += tone(freq, j / SR, dur, vol, decay)
    # Fundido de loop: 0.4 s cruzado entre cola y cabeza.
    fade = int(0.4 * SR)
    for i in range(fade):
        k = i / fade
        out[i] = out[i] * k + out[n - fade + i] * (1 - k)
    peak = max(0.01, max(abs(v) for v in out))
    scale = 0.62 / peak
    frames = b"".join(struct.pack("<h", int(max(-1, min(1, v * scale)) * 32767))
                       for v in out)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(frames)
    return buf.getvalue()


def music() -> None:
    # Escalas pentatónicas suaves, motivos distintos por tramo.
    vereda = [(i * 1.5, f, 1.4, 0.20, 2.2) for i, f in
              enumerate([392, 440, 523.25, 440, 392, 329.63, 392, 440])]
    ceiba = [(i * 1.0, f, 1.8, 0.22, 1.6) for i, f in
             enumerate([196, 261.63, 329.63, 392, 329.63, 261.63,
                        293.66, 196, 220, 261.63, 196, 164.81])]
    cueva = [(i * 2.0 + 0.3, f, 0.5, 0.16, 6.0) for i, f in
             enumerate([1318.5, 1046.5, 1568, 1318.5, 880, 1174.7])]
    mucaro = [(i * 1.5, f, 1.2, 0.15, 2.8) for i, f in
              enumerate([659.25, 587.33, 523.25, 587.33,
                         659.25, 783.99, 659.25, 587.33])]
    sapo = [(i * 0.75, f, 0.7, 0.24, 3.5) for i, f in
            enumerate([130.81, 130.81, 174.61, 130.81, 196, 174.61,
                       130.81, 98, 130.81, 130.81, 174.61, 146.83,
                       130.81, 196, 174.61, 130.81])]
    tracks = {
        "musica-vereda": render(vereda, noise_vol=0.55, noise_seed=11),
        "musica-ceiba": render(ceiba, drone=(98, 0.05)),
        "musica-cueva": render(cueva, drone=(65.41, 0.07)),
        "musica-mucaro": render(mucaro, noise_vol=0.10, noise_seed=23),
        "musica-sapo": render(sapo, noise_vol=0.18, noise_seed=37),
    }
    for name, data in tracks.items():
        install(data, f"ProyectoGravedad/Sounds/{name}.wav", f"{name}.wav")


def main() -> int:
    icon()
    cemi()
    music()
    return 0


if __name__ == "__main__":
    sys.exit(main())
