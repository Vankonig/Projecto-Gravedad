#!/usr/bin/env python3
"""Genera ProyectoGravedad/Sounds/button-stone.wav (0.8.0).

Golpe corto de piedra para los botones de menú, sintetizado por
nosotros (sin samples de nadie): un transitorio de ruido filtrado
(el «tac» de la piedra) + dos parciales graves que decaen rápido
(el cuerpo). 0.14 s, 44100 Hz, mono, 16-bit, pico 0.50: discreto,
debajo de los efectos de combate. Determinista (semilla fija):
re-correrlo produce el mismo archivo byte a byte.

También deja AssetsBase64/button-stone.wav.b64 y sus chunks en
assets-b64/, como el resto de sonidos del proyecto.
"""

import base64
import math
import pathlib
import random
import struct
import wave

ROOT = pathlib.Path(__file__).resolve().parent.parent
RATE = 44100
SECONDS = 0.14
PEAK = 0.50


def samples() -> list[float]:
    rng = random.Random(20261212)
    n = int(RATE * SECONDS)
    out = []
    low = 0.0  # paso bajo de un polo para el ruido (piedra, no papel)
    for i in range(n):
        t = i / RATE
        noise = rng.uniform(-1.0, 1.0)
        low += 0.18 * (noise - low)
        tac = low * math.exp(-t * 90.0) * 1.6
        cuerpo = (math.sin(2 * math.pi * 190 * t) * math.exp(-t * 55.0) * 0.55
                  + math.sin(2 * math.pi * 317 * t) * math.exp(-t * 80.0) * 0.30
                  + math.sin(2 * math.pi * 523 * t) * math.exp(-t * 130.0) * 0.14)
        ataque = min(1.0, i / 12.0)  # 12 muestras: sin clic digital
        out.append((tac + cuerpo) * ataque)
    peak = max(abs(v) for v in out)
    return [v / peak * PEAK for v in out]


def main() -> int:
    data = b"".join(struct.pack("<h", int(max(-1.0, min(1.0, v)) * 32767))
                    for v in samples())
    wav_path = ROOT / "ProyectoGravedad" / "Sounds" / "button-stone.wav"
    with wave.open(str(wav_path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(data)
    raw = wav_path.read_bytes()
    b64 = base64.b64encode(raw).decode()
    target = "ProyectoGravedad/Sounds/button-stone.wav"
    (ROOT / "AssetsBase64" / "button-stone.wav.b64").write_text(
        target + "\n" + "\n".join(
            b64[i:i + 76] for i in range(0, len(b64), 76)) + "\n")
    chunk_dir = ROOT / "assets-b64" / "button-stone.wav"
    chunk_dir.mkdir(parents=True, exist_ok=True)
    (chunk_dir / "chunk-000").write_text(target + "\n")
    pieces = [b64[i:i + 120_000] for i in range(0, len(b64), 120_000)]
    for i, piece in enumerate(pieces, start=1):
        (chunk_dir / f"chunk-{i:03d}").write_text(piece + "\n")
    print(f"{wav_path.name}: {len(raw)} bytes, {SECONDS} s, "
          f"{RATE} Hz, pico {PEAK}, {len(pieces)} chunk(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
