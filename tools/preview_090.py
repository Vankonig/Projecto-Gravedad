#!/usr/bin/env python3
"""Maquetas 0.9.0 (NO screenshots): combate barra supers, amuletos,
Journal, cemí, mapa Caos dorado, icono. Salida en previews-090/."""
import pathlib
from PIL import Image, ImageDraw, ImageFont
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "previews-090"; OUT.mkdir(exist_ok=True)
W, H = 390, 844
STONE, GOLD, INK, BG = (53, 47, 38), (255, 209, 89), (240, 230, 200), (18, 16, 24)
def font(n):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if pathlib.Path(p).exists(): return ImageFont.truetype(p, n)
    return ImageFont.load_default()
def base(titulo):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.rounded_rectangle([30, 90, W - 30, H - 90], 24, fill=STONE, outline=GOLD, width=3)
    d.text((W // 2, 140), titulo, font=font(28), fill=GOLD, anchor="mm")
    d.text((W // 2, H - 60), "MAQUETA 0.9.0 — no screenshot", font=font(13),
           fill=INK, anchor="mm")
    return im, d
def boton(d, y, texto, color=GOLD):
    d.rounded_rectangle([70, y - 25, W - 70, y + 25], 12, fill=(40, 35, 28),
                        outline=color, width=2)
    d.text((W // 2, y), texto, font=font(19), fill=INK, anchor="mm")

# 1 combate barra supers
im, d = base("Combate")
d.ellipse([55, 185, 115, 245], outline=GOLD, width=4)
d.text((85, 215), "Caona", font=font(13), fill=INK, anchor="mm")
d.rounded_rectangle([55, 258, 180, 272], 6, outline=GOLD, width=2)
d.rounded_rectangle([57, 260, 150, 270], 5, fill=(70, 140, 255))
d.line([117, 256, 117, 274], fill=(255, 255, 255), width=3)
d.text((195, 265), "mitad: Tiempo Quieto", font=font(13), fill=INK, anchor="lm")
for r in range(6):
    for c in range(6):
        col = [(220, 60, 60), (70, 140, 255), (60, 200, 110),
               (255, 209, 89), (170, 90, 255)][(r + c) % 5]
        d.ellipse([65 + c * 45, 330 + r * 45, 100 + c * 45, 365 + r * 45], fill=col)
d.text((W // 2, 650), "♥♥♥♥♥  escudo 2/5", font=font(20), fill=INK, anchor="mm")
im.save(OUT / "1-combate-supers.png")
# 2 amuletos
im, d = base("Amuletos")
for i, t in enumerate(["+1 escudo", "barra +25%", "líneas lentas"]):
    x = 55 + i * 100
    d.rounded_rectangle([x, 300, x + 90, 360], 12, fill=(40, 35, 28),
                        outline=GOLD if i == 0 else (120, 110, 90), width=3)
    d.text((x + 45, 330), t, font=font(12), fill=INK, anchor="mm")
boton(d, 520, "¡A liberar!")
im.save(OUT / "2-amuletos.png")
# 3 journal
im, d = base("DIARIO")
d.ellipse([145, 200, 245, 300], outline=GOLD, width=4)
d.text((W // 2, 340), "Caona", font=font(24), fill=INK, anchor="mm")
d.text((W // 2, 430), "Cose el corazón roto\ny libera a los animales.", font=font(17),
       fill=INK, anchor="mm", align="center")
boton(d, 620, "Atrás")
im.save(OUT / "3-journal.png")
# 4 cemí (imagen real recortada si existe)
im, d = base("El cemí despierta")
cemi = ROOT / "ProyectoGravedad/Assets.xcassets/cemi-pantalla.imageset/cemi-pantalla.jpg"
if cemi.exists():
    foto = Image.open(cemi).convert("RGB"); foto.thumbnail((260, 420))
    im.paste(foto, ((W - foto.width) // 2, 190))
for i in range(5):
    d.line([90 + i * 52, 660, 90 + i * 52, 620], fill=GOLD, width=5)
im.save(OUT / "4-cemi.png")
# 5 mapa caos dorado
im, d = base("Mapa — Caos dorado")
for i, (t, c) in enumerate([("Normal", (60, 200, 110)), ("Hard", (220, 60, 60)),
                            ("Caos", GOLD)]):
    boton(d, 280 + i * 90, t, color=c)
d.text((W // 2, 580), "sin filo violeta · sin sombra verde", font=font(14),
       fill=INK, anchor="mm")
im.save(OUT / "5-mapa-caos-dorado.png")
# 6 icono
icono = Image.open(ROOT / "ProyectoGravedad/Assets.xcassets/AppIcon.appiconset/icon-1024.png")
icono.convert("RGB").resize((512, 512)).save(OUT / "6-icono-sol-dorado.png")
print("maquetas en", OUT)
