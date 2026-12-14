#!/usr/bin/env python3
"""Borikén 1.0.0 — música y sonidos originales sintetizados (sin samples).

    python3 tools/add_assets_100_audio.py

Música: loop de 11.6 s (lienzo 12 s con fundido cruzado de 0.4 s), 22050 Hz mono 16-bit (igual que musica-vereda etc.),
pico 0.62, fundido cruzado de loop. Efectos: 44100 Hz mono 16-bit
(igual que coqui/victory). Instala en ProyectoGravedad/Sounds/ +
AssetsBase64/<nombre>.wav.b64 (1ª línea = ruta destino) + assets-b64/
(chunk-000 SOLO la ruta destino; datos desde chunk-001, como espera
el workflow y genera tools/make_assets_b64.py). Idempotente.

Temas: Quebrantador épico, FIN suave con co-quí de dos notas puras
(co ~1568 Hz corto, quí ~2093 Hz largo; nunca croak grave), y 5 temas
de animales nuevos: cotorra, murciélago, manatí, carey, iguana.
Sonidos: reloj (Contra el Reloj), fin, galería, logro.
"""
import base64
import hashlib
import io
import pathlib
import struct
import sys
import wave

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOUNDS = ROOT / "ProyectoGravedad" / "Sounds"
B64DIR = ROOT / "AssetsBase64"
CHUNKDIR = ROOT / "assets-b64"
CHUNK = 120_000


def install(data: bytes, name: str) -> None:
    target = f"ProyectoGravedad/Sounds/{name}.wav"
    (ROOT / target).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / target).write_bytes(data)
    b64 = base64.b64encode(data).decode()
    wrapped = "\n".join(b64[i:i + 76] for i in range(0, len(b64), 76))
    (B64DIR / f"{name}.wav.b64").write_text(target + "\n" + wrapped + "\n")
    out = CHUNKDIR / f"{name}.wav"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("chunk-*"):
        old.unlink()
    (out / "chunk-000").write_text(target + "\n")  # SOLO la ruta destino
    pieces = [b64[i:i + CHUNK] for i in range(0, len(b64), CHUNK)]
    for i, piece in enumerate(pieces, start=1):
        (out / f"chunk-{i:03d}").write_text(piece + "\n")
    # Auditoría como CI: chunk-000 = destino, resto = base64 en orden.
    assert (out / "chunk-000").read_text().strip() == target
    joined = "".join((out / f"chunk-{i:03d}").read_text().strip()
                     for i in range(1, len(pieces) + 1))
    assert hashlib.sha256(base64.b64decode(joined)).digest() == \
        hashlib.sha256(data).digest(), name
    print(f"{name}.wav: {len(data)} bytes, {len(pieces)} chunks de datos")


def wav_bytes(samples: np.ndarray, sr: int, peak: float) -> bytes:
    p = max(1e-6, float(np.max(np.abs(samples))))
    x = np.clip(samples * (peak / p), -1, 1)
    frames = b"".join(struct.pack("<h", int(v * 32767)) for v in x)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(frames)
    return buf.getvalue()


class Track:
    """Lienzo mono con eventos; loop=True envuelve y cruza los extremos."""

    def __init__(self, sr: int, seconds: float, loop: bool = True):
        self.sr, self.loop = sr, loop
        self.x = np.zeros(int(sr * seconds))
        self.rng = np.random.default_rng(100)

    def add(self, start: float, sig: np.ndarray) -> None:
        i0 = int(start * self.sr)
        if self.loop:
            idx = (i0 + np.arange(len(sig))) % len(self.x)
            np.add.at(self.x, idx, sig)
        else:
            end = min(len(self.x), i0 + len(sig))
            if end > i0:
                self.x[i0:end] += sig[:end - i0]

    def tone(self, start, freq, dur, vol, decay=3.0,
             harmonics=(1.0, 0.35, 0.12), attack=0.01, glide_to=None):
        n = int(dur * self.sr)
        t = np.arange(n) / self.sr
        if glide_to:
            phase = 2 * np.pi * np.cumsum(
                np.linspace(freq, glide_to, n)) / self.sr
        else:
            phase = 2 * np.pi * freq * t
        env = np.exp(-decay * t / dur) * np.minimum(1.0, t / attack)
        sig = sum(a * np.sin(phase * (i + 1))
                  for i, a in enumerate(harmonics))
        self.add(start, vol * env * sig)

    def pad(self, start, freqs, dur, vol):
        """Acorde suave que entra y sale (senos con leve desafine)."""
        n = int(dur * self.sr)
        t = np.arange(n) / self.sr
        env = np.sin(np.pi * np.minimum(1.0, t / dur)) ** 1.5
        sig = np.zeros(n)
        for f in freqs:
            sig += np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2 * t)
            sig += 0.5 * np.sin(2 * np.pi * f * 1.003 * t)
        self.add(start, vol * env * sig / max(1, len(freqs)))

    def drum(self, start, vol=0.5, freq=110.0, dur=0.35):
        """Golpe grave tipo tambor de piedra: seno que cae + toque de ruido."""
        n = int(dur * self.sr)
        t = np.arange(n) / self.sr
        f = freq * np.exp(-3.0 * t / dur) + 38
        sig = np.sin(2 * np.pi * np.cumsum(f) / self.sr) * np.exp(-6 * t / dur)
        sig += 0.25 * self.rng.uniform(-1, 1, n) * np.exp(-40 * t / dur)
        self.add(start, vol * sig)

    def noise(self, vol, smooth=0.08, swell_hz=0.0):
        """Ruido filtrado (lluvia/mar) sobre todo el lienzo."""
        raw = self.rng.uniform(-1, 1, len(self.x))
        lp = np.zeros_like(raw)
        a = smooth
        for i in range(1, len(raw)):
            lp[i] = lp[i - 1] + a * (raw[i] - lp[i - 1])
        if swell_hz:
            t = np.arange(len(self.x)) / self.sr
            lp *= 0.6 + 0.4 * np.sin(2 * np.pi * swell_hz * t)
        self.x += vol * lp

    def coqui(self, start, vol=0.16):
        """Co-quí: dos notas puras ascendentes, suaves. Nunca croak."""
        self.tone(start, 1567.98, 0.16, vol, decay=2.0,
                  harmonics=(1.0, 0.08), attack=0.02)          # co
        self.tone(start + 0.22, 2093.0, 0.42, vol * 1.15, decay=2.4,
                  harmonics=(1.0, 0.08), attack=0.02)          # quí

    def render(self, peak=0.62) -> bytes:
        x = self.x.copy()
        if self.loop:  # fundido cruzado 0.4 s cola->cabeza (loop 11.6 s)
            fade = int(0.4 * self.sr)
            k = np.arange(fade) / fade
            x = x[:-fade].copy()
            x[:fade] = x[:fade] * k + self.x[-fade:] * (1 - k)
        return wav_bytes(x, self.sr, peak)


SR_M, DUR_M = 22050, 12.0   # música, igual que los 5 temas existentes
SR_FX = 44100               # efectos, igual que coqui/victory


def musica_quebrantador() -> bytes:
    """Épica: Re menor, tambores de piedra, motivo grave, coro de fondo."""
    tr = Track(SR_M, DUR_M)
    tr.pad(0, [73.42, 110.0, 146.83], 12.0, 0.30)          # Re2-La2-Re3
    for bar in range(4):                                    # 4 compases de 3 s
        b = bar * 3.0
        tr.pad(b, [146.83, 174.61, 220.0] if bar % 2 == 0
               else [130.81, 164.81, 196.0], 3.0, 0.22)     # Dm / C
        for beat in (0.0, 0.75, 1.5, 2.25):
            tr.drum(b + beat, 0.55 if beat == 0 else 0.38)
        tr.drum(b + 2.625, 0.30, freq=90)
    motif = [293.66, 349.23, 440.0, 587.33, 523.25, 440.0, 349.23, 329.63,
             293.66, 349.23, 440.0, 698.46, 659.25, 587.33, 440.0, 293.66]
    for i, f in enumerate(motif):                           # metal grave
        tr.tone(i * 0.75, f, 0.85, 0.30, decay=2.2,
                harmonics=(1.0, 0.5, 0.28, 0.12), attack=0.03)
        tr.tone(i * 0.75, f / 2, 0.85, 0.16, decay=2.2,
                harmonics=(1.0, 0.3), attack=0.03)
    return tr.render(peak=0.68)


def musica_fin() -> bytes:
    """FIN suave: Do mayor cálido, arpegio lento y co-quí dos notas."""
    tr = Track(SR_M, DUR_M)
    chords = [[261.63, 329.63, 392.0], [196.0, 246.94, 293.66],
              [220.0, 261.63, 329.63], [174.61, 220.0, 261.63]]  # C G Am F
    for i, ch in enumerate(chords):
        tr.pad(i * 3.0, ch, 3.4, 0.30)
        for j, f in enumerate([ch[0] * 2, ch[1] * 2, ch[2] * 2, ch[1] * 2]):
            tr.tone(i * 3.0 + j * 0.75, f, 1.1, 0.13, decay=2.6,
                    harmonics=(1.0, 0.25, 0.06))
    tr.coqui(2.0, vol=0.20)
    tr.coqui(8.0, vol=0.20)
    return tr.render(peak=0.55)


def musica_cotorra() -> bytes:
    """Cotorra del Yunque: marimba brillante, saltos alegres, monte."""
    tr = Track(SR_M, DUR_M)
    tr.noise(0.10, smooth=0.05)
    tr.pad(0, [196.0, 246.94, 293.66], 12.0, 0.16)
    notes = [587.33, 739.99, 880.0, 739.99, 659.25, 880.0, 987.77, 880.0,
             739.99, 587.33, 659.25, 739.99, 880.0, 659.25, 587.33, 493.88]
    for i, f in enumerate(notes):
        tr.tone(i * 0.75, f, 0.55, 0.24, decay=4.5,
                harmonics=(1.0, 0.18, 0.05), attack=0.005)
        if i % 4 == 2:  # gorjeo corto de cotorra, agudo y breve
            tr.tone(i * 0.75 + 0.38, f * 1.5, 0.14, 0.07, decay=5.0,
                    harmonics=(1.0, 0.1), glide_to=f * 1.8)
    return tr.render()


def musica_murcielago() -> bytes:
    """Murciélago: cueva oscura, ecolocalización aguda que desciende."""
    tr = Track(SR_M, DUR_M)
    tr.pad(0, [55.0, 82.41, 110.0], 12.0, 0.30)
    tr.noise(0.05, smooth=0.02)
    for i, start in enumerate([0.4, 1.7, 3.1, 4.4, 5.9, 7.2, 8.6, 9.9, 11.1]):
        for k in range(3):  # ráfaga de pings
            tr.tone(start + k * 0.16, 3200 - 300 * k, 0.09, 0.10,
                    decay=6.0, harmonics=(1.0,), glide_to=2100 - 200 * k)
        tr.tone(start + 0.6, [220.0, 261.63, 196.0][i % 3], 1.2, 0.12,
                decay=2.4, harmonics=(1.0, 0.3, 0.08))
    return tr.render(peak=0.58)


def musica_manati() -> bytes:
    """Manatí: lento y cálido, oleaje suave, melodía que respira."""
    tr = Track(SR_M, DUR_M)
    tr.noise(0.22, smooth=0.015, swell_hz=1 / 6)
    for i, ch in enumerate([[174.61, 220.0, 261.63], [146.83, 220.0, 293.66]]):
        tr.pad(i * 6.0, ch, 6.6, 0.34)
    for i, f in enumerate([349.23, 440.0, 523.25, 440.0,
                           392.0, 349.23, 293.66, 349.23]):
        tr.tone(i * 1.5, f, 1.8, 0.16, decay=1.8,
                harmonics=(1.0, 0.22, 0.05), attack=0.12)
    return tr.render(peak=0.58)


def musica_carey() -> bytes:
    """Carey: arpegio que va y viene como oleaje, brillo de mar."""
    tr = Track(SR_M, DUR_M)
    tr.noise(0.16, smooth=0.03, swell_hz=1 / 4)
    wave_notes = [329.63, 392.0, 493.88, 659.25, 493.88, 392.0,
                  293.66, 369.99, 440.0, 587.33, 440.0, 369.99,
                  329.63, 392.0, 493.88, 659.25, 783.99, 659.25,
                  493.88, 392.0, 329.63, 392.0, 493.88, 392.0]
    for i, f in enumerate(wave_notes):
        tr.tone(i * 0.5, f, 0.9, 0.17, decay=3.0,
                harmonics=(1.0, 0.28, 0.07), attack=0.02)
    tr.pad(0, [164.81, 246.94], 12.0, 0.14)
    return tr.render()


def musica_iguana() -> bytes:
    """Iguana de Mona: seco y soleado, punteado sincopado, güiro leve."""
    tr = Track(SR_M, DUR_M)
    tr.pad(0, [146.83, 220.0], 12.0, 0.15)
    pattern = [(0.0, 440.0), (0.375, 523.25), (0.75, 440.0), (1.125, 659.25),
               (1.5, 587.33), (2.25, 523.25), (2.625, 440.0)]
    for bar in range(4):
        for off, f in pattern:
            tr.tone(bar * 3.0 + off, f, 0.4, 0.22, decay=5.0,
                    harmonics=(1.0, 0.4, 0.15), attack=0.004)
        for k in range(8):  # raspado corto tipo güiro
            tr.drum(bar * 3.0 + k * 0.375, 0.05, freq=900, dur=0.06)
    return tr.render()


def sonido_reloj() -> bytes:
    """Contra el Reloj: tic-tac de piedra y campanita de gema reloj."""
    tr = Track(SR_FX, 0.7, loop=False)
    tr.drum(0.0, 0.55, freq=1400, dur=0.07)
    tr.drum(0.25, 0.45, freq=1050, dur=0.07)
    tr.tone(0.45, 1567.98, 0.25, 0.22, decay=4.0, harmonics=(1.0, 0.3, 0.1))
    return tr.render(peak=0.8)


def sonido_fin() -> bytes:
    """FIN: acorde cálido que resuelve y co-quí de dos notas puras."""
    tr = Track(SR_FX, 3.0, loop=False)
    tr.pad(0.0, [261.63, 329.63, 392.0, 523.25], 2.8, 0.38)
    for i, f in enumerate([523.25, 659.25, 783.99]):
        tr.tone(i * 0.28, f, 1.4, 0.16, decay=2.2, harmonics=(1.0, 0.25, 0.06))
    tr.coqui(1.55, vol=0.32)
    return tr.render(peak=0.8)


def sonido_galeria() -> bytes:
    """Galería: pasar página suave y destello dorado."""
    tr = Track(SR_FX, 1.0, loop=False)
    n = int(0.35 * SR_FX)
    swish = tr.rng.uniform(-1, 1, n)
    lp = np.cumsum(swish) / np.arange(1, n + 1)  # suavizado burdo
    env = np.sin(np.pi * np.arange(n) / n)
    tr.add(0.0, 0.5 * env * (swish * 0.3 + lp * 2.0))
    for i, f in enumerate([1046.5, 1318.5, 1568.0]):
        tr.tone(0.32 + i * 0.11, f, 0.5, 0.16, decay=4.0,
                harmonics=(1.0, 0.2, 0.05))
    return tr.render(peak=0.75)


def sonido_logro() -> bytes:
    """Logro: fanfarria dorada corta con brillo final."""
    tr = Track(SR_FX, 1.7, loop=False)
    for i, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
        tr.tone(i * 0.14, f, 0.9, 0.26, decay=2.6,
                harmonics=(1.0, 0.45, 0.18, 0.06), attack=0.015)
    tr.pad(0.56, [523.25, 659.25, 783.99, 1046.5], 1.1, 0.30)
    tr.tone(0.56, 2093.0, 0.7, 0.08, decay=3.5, harmonics=(1.0, 0.1))
    return tr.render(peak=0.85)


ASSETS = {
    "musica-quebrantador": musica_quebrantador,
    "musica-fin": musica_fin,
    "musica-cotorra": musica_cotorra,
    "musica-murcielago": musica_murcielago,
    "musica-manati": musica_manati,
    "musica-carey": musica_carey,
    "musica-iguana": musica_iguana,
    "reloj": sonido_reloj,
    "fin": sonido_fin,
    "galeria": sonido_galeria,
    "logro": sonido_logro,
}


def main() -> int:
    for name, fn in ASSETS.items():
        install(fn(), name)
    print(f"OK: {len(ASSETS)} assets de audio 1.0.0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
