#!/usr/bin/env python3
"""Borikén 0.6.0 — maquetas de las escenas nuevas, 390x844.

    python3 tools/preview_060.py

Reutiliza Lienzo/Pincel/asset de tools/preview_040.py y el layout de
tools/layout_040.py, así las medidas son las del Swift y no un dibujo
libre. Enseña lo nuevo de la 0.6.0:

  1. intro: intro-0.6.png + sprite titulo-boriken.png (SIN label de
     código: nunca los dos, el título saldría duplicado).
  2. mapa: 55 nodos en 5 tramos de 11, serpiente de 2 columnas, 76 pt
     por fila; spawns con sombra-spawn, jefe con medallón mucaro-mapa,
     contador "Sombras liberadas: X/50".
  3. spawn: pelea de grupo (Sombras x2) con sombra-spawn.
  4. mucaro: jefe 4 con velo de oscuridad 4 s + cemí en el tablero.
  5. sapo: jefe 5 con lodo en 3 gemas + raíces.
  6. hud-corazones: fila de 10 corazones rojos (vertical 1x10 a 20 pt,
     lateral 2x5 a 17 pt) + escudo n/5.
  7. cemi: gema cemí (tipo 5) en el tablero y su texto de cobro.

Maquetas PIL, no capturas reales. Si algo se solapa aquí, se arregla en
el Swift, no en la maqueta. Los PNG salen en la raíz del proyecto y NO
se suben a GitHub.
"""

import random
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from layout_040 import layout
from preview_040 import (Lienzo, asset, font, Pincel, PIEDRA, HONDO,
                         ORO, ORO_LUZ, TINTA, ROJO, VERDE, AZUL, DORADO,
                         VIOLETA, NARANJA, CRISTAL, S)

ROOT = Path(__file__).parent.parent
OUT = ROOT


def boton(lz, cx, cy, texto, w=260, h=52, pt=17):
    lz.d.rounded_rectangle(lz.rect(cx, cy - 3, w, h), radius=14 * S,
                           fill=(0, 0, 0, 120))
    lz.d.rounded_rectangle(lz.rect(cx, cy, w, h), radius=14 * S,
                           fill=PIEDRA, outline=(206, 164, 92, 230),
                           width=int(1.5 * S))
    lz.d.rounded_rectangle(lz.rect(cx, cy, w - 6, h - 6), radius=11 * S,
                           outline=(246, 216, 154, 60), width=S)
    lz.texto(texto, cx, cy, pt, color=ORO_LUZ)


def escudo_pill(lz, cx, cy, w, h, n, pt=13):
    """Píldora de escudo n/5 con el escudo dibujado: el emoji 🛡 no existe
    en las fuentes de la maqueta (en iOS sí se ve) y saldría un cuadro."""
    lz.pildora(cx, cy, w, h, n / 5, AZUL)
    import math
    sx, sy = cx - w / 2 + 15, cy
    pts = [(sx - 6, sy + 6), (sx + 6, sy + 6), (sx + 6, sy - 1),
           (sx, sy - 8), (sx - 6, sy - 1)]
    lz.d.polygon([lz.xy(px, py) for px, py in pts],
                 fill=(255, 255, 255, 255), outline=ORO_LUZ)
    lz.texto(f"{n}/5", cx + 9, cy, pt, color=(255, 255, 255, 255))


def estrella(lz, cx, cy, r):
    """Estrella de 5 puntas dorada (el glifo ★ tampoco está en Noto)."""
    import math
    pts = []
    for i in range(10):
        ang = math.radians(-90 + i * 36)
        rr = r if i % 2 == 0 else r * 0.45
        pts.append(lz.xy(cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    lz.d.polygon(pts, fill=DORADO, outline=ORO_LUZ)


def candado(lz, cx, cy):
    """Candado dibujado (el emoji 🔒 tampoco está en Noto)."""
    lz.d.arc(lz.rect(cx, cy + 3, 14, 14), start=180, end=360,
             fill=ORO_LUZ, width=int(2 * S))
    lz.d.rounded_rectangle(lz.rect(cx, cy - 5, 16, 13), radius=3 * S,
                           fill=(58, 46, 30, 255), outline=ORO_LUZ,
                           width=int(1.5 * S))


def fragmentos(lz, cx, cy, n, size=22):
    """Fila de 5 fragmentos: llenos en oro, vacíos solo contorno."""
    paso = size + 8
    x0 = cx - paso * 2
    for i in range(5):
        x = x0 + paso * i
        if i < n:
            lz.d.polygon([lz.xy(x, cy + size / 2), lz.xy(x + size / 2, cy),
                          lz.xy(x, cy - size / 2), lz.xy(x - size / 2, cy)],
                         fill=DORADO, outline=ORO_LUZ)
        else:
            lz.d.polygon([lz.xy(x, cy + size / 2), lz.xy(x + size / 2, cy),
                          lz.xy(x, cy - size / 2), lz.xy(x - size / 2, cy)],
                         outline=(206, 164, 92, 160), width=int(1.5 * S))


def corazones(lz, cx, cy, vida, size=20, por_fila=10):
    """Fila de 10 corazones: llenos corazon-rojo, vacíos corazon-rojo-vacio.
    Espejo de layoutHeartsRow: paso = min(size+1, ancho/por_fila)."""
    lleno = asset("corazon-rojo")
    vacio = asset("corazon-rojo-vacio")
    paso = size + 1
    total = paso * (por_fila - 1)
    for i in range(10):
        fila, col = divmod(i, por_fila)
        x = cx - total / 2 + col * paso
        y = cy - fila * (size + 2)
        lz.paste(lleno if i < vida else vacio, x, y, size)


def tablero_060(lz, L, alturas, cemi=(), lodo=(), raices=()):
    """Tablero con gemas 0-4, cemí (tipo 5), lodo y raíces. Sin matches
    iniciales, como el juego real."""
    c = L["cell"]
    _, _, pw, pd = L["panel"]
    panel = asset("panel")
    if not L["vertical"]:
        panel = panel.rotate(-90, expand=True)
    lz.paste(panel, 0, 0, pw, pd)
    cols = len(alturas)
    filas = 8 if L["vertical"] else 6
    rng = random.Random(6060)
    tipos = {}
    for x in range(cols):
        for y in range(filas):
            cx = (x - (cols - 1) / 2) * c
            cy = (y - (filas - 1) / 2) * c
            lado = c - 5
            lz.d.rounded_rectangle(lz.rect(cx, cy, lado, lado), radius=9 * S,
                                   fill=(0, 0, 0, 97),
                                   outline=(255, 255, 255, 18), width=S)
            if y < alturas[x]:
                if (x, y) in cemi:
                    lz.paste(asset("gema-cemi"), cx, cy, c * 0.96)
                    continue
                while True:
                    t = rng.randrange(5)
                    if not (tipos.get((x - 1, y)) == t == tipos.get((x - 2, y))
                            or tipos.get((x, y - 1)) == t == tipos.get((x, y - 2))):
                        break
                tipos[(x, y)] = t
                lz.paste(asset(f"gem{t}"), cx, cy, c * 0.96)
                if (x, y) in raices:
                    lz.paste(asset("roots"), cx, cy, c * 1.08)
                if (x, y) in lodo:
                    # Círculo marrón de lodo sobre la gema, como
                    # refreshMudOverlays() en GameScene.swift.
                    lz.d.ellipse(lz.rect(cx, cy, c * 0.92, c * 0.92),
                                 fill=(101, 67, 33, 190),
                                 outline=(139, 90, 43, 255), width=int(2 * S))
                    lz.texto("LODO", cx, cy, 9, color=(245, 237, 219, 255))
    lz.d.rectangle(lz.rect(0, -pd / 2 + 3, pw - 18, 6),
                   fill=(255, 204, 0, 230))


def tarjeta_enemigo(lz, L, retrato, nombre, hp_txt, hp_frac, estado,
                    linea_frac, linea_txt, anillo=0.64, cuenta="4s"):
    """Tarjeta del animal en vertical, espejo de placeCombatVertical."""
    _, cy, cw, ch = L["enemy"]
    lz.tarjeta(0, cy, cw, ch)
    portrait = min(ch - 20, 92.0)
    r = portrait / 2 + 4
    px = -cw / 2 + 12 + r
    col_x0 = px + r + 12
    col_w = cw / 2 - 12 - col_x0
    col_x = col_x0 + col_w / 2
    lz.d.ellipse(lz.rect(px, cy, (r + 5) * 2, (r + 5) * 2),
                 fill=(168, 92, 255, 23))
    lz.d.ellipse(lz.rect(px, cy, r * 2, r * 2), outline=(0, 0, 0, 191),
                 width=6 * S)
    lz.paste(asset(retrato), px, cy, portrait)
    lz.d.arc(lz.rect(px, cy, r * 2, r * 2), start=-90,
             end=-90 + 360 * anillo, fill=NARANJA, width=5 * S)
    chip_y = cy - (r - 5)
    lz.d.rounded_rectangle(lz.rect(px, chip_y, 36, 19), radius=9.5 * S,
                           fill=HONDO, outline=(206, 164, 92, 230),
                           width=int(1.2 * S))
    lz.texto(cuenta, px, chip_y, 12)
    lz.texto(nombre, col_x, cy + ch / 2 - 16, 18, color=ORO_LUZ)
    lz.pildora(col_x, cy + ch / 2 - 42, col_w, 24, hp_frac, ROJO, hp_txt)
    lz.texto(estado, col_x, cy + ch / 2 - 65, 13,
             color=(245, 237, 219, 217), bold=False)
    lz.texto("LÍNEA", col_x0 + 22, cy - ch / 2 + 14, 10.5,
             color=(245, 237, 219, 184))
    lw = col_w - 50
    lz.pildora(col_x0 + 50 + lw / 2, cy - ch / 2 + 14, lw, 12,
               linea_frac, DORADO)
    lz.texto(linea_txt, col_x, cy - ch / 2 + 14, 10,
             color=(255, 255, 255, 255))


def tarjeta_jugador(lz, L, vida, escudo):
    """Tarjeta del jugador en vertical con la fila de 10 corazones."""
    _, cy, cw, ch = L["player_card"]
    lz.tarjeta(0, cy, cw, ch)
    x0 = -cw / 2 + 12
    fila1 = cy + ch / 2 - 24
    fila2 = cy - ch / 2 + 27
    vida_w = cw - 24 - 78 - 42 - 16
    corazones(lz, x0 + vida_w / 2, fila1, vida, size=20, por_fila=10)
    escudo_pill(lz, x0 + vida_w + 8 + 39, fila1, 78, 24, escudo)
    lz.boton(cw / 2 - 12 - 21, fila1, "❚❚")
    lz.boton(x0 + 21, fila2, "↺")
    lz.chip_corazon(x0 + 48 + ((cw - 24 - 84 - 18) / 2) / 2, fila2,
                    (cw - 24 - 84 - 18) / 2, 44, 4)
    lz.chip_gravedad(x0 + 48 + (cw - 24 - 84 - 18) / 2 + 6
                     + ((cw - 24 - 84 - 18) / 2) / 2, fila2,
                     (cw - 24 - 84 - 18) / 2, 44, 7, "×2")
    lz.boton(cw / 2 - 12 - 21, fila2, "↻")


def isla(lz, ph):
    lz.d.rounded_rectangle(lz.rect(0, ph / 2 - 29.5, 126, 37), radius=18 * S,
                           fill=(0, 0, 0, 255))
    lz.d.rounded_rectangle(lz.rect(0, -ph / 2 + 8, 139, 5), radius=2 * S,
                           fill=(255, 255, 255, 200))


# ----------------------------------------------------------------------
# 1. Intro nueva
# ----------------------------------------------------------------------
def intro():
    pw, ph = 390, 844
    lz = Lienzo(pw, ph, "intro-0.6")
    half = ph / 2
    titulo = asset("titulo-boriken")
    # Sprite 330 de ancho (~130 de alto); SIN label de código.
    lz.paste(titulo, 0, half - 200, 330, 330 * 490 / 1245)
    lz.texto("0.6.0 · 5 niveles · Vankonig Studios", 0, half - 290, 14,
             color=ORO_LUZ)
    fragmentos(lz, 0, half - 322, 0)
    lz.texto("Fragmentos 0 de 5", 0, half - 352, 13,
             color=(245, 237, 219, 217), bold=False)
    for i, txt in enumerate(("AVENTURA", "MINA LIBRE", "DESAFÍO DIARIO",
                             "BESTIARIO", "AJUSTES")):
        boton(lz, 0, half - 430 - i * 64, txt)
    isla(lz, ph)
    return lz.img


# ----------------------------------------------------------------------
# 2. Mapa de 55 nodos (tramo 1)
# ----------------------------------------------------------------------
def mapa():
    pw, ph = 390, 844
    lz = Lienzo(pw, ph, "bg_map")
    # Velo 0.38 como showMap().
    capa = Image.new("RGBA", lz.img.size, (0, 0, 0, 97))
    lz.img.alpha_composite(capa)
    lz.d = Pincel(lz)
    half = ph / 2
    lz.texto("AVENTURA", 0, half - 64, 33, color=ORO)
    lz.texto("Sombras liberadas: 12/50", 0, half - 96, 15, color=ORO)
    fragmentos(lz, 0, half - 122, 2)
    for t in range(5):
        x = (t - 2) * 66
        lz.d.rounded_rectangle(lz.rect(x, half - 158, 60, 36), radius=10 * S,
                               fill=PIEDRA if t else (58, 46, 30, 255),
                               outline=(206, 164, 92, 230 if t == 0 else 120),
                               width=int(1.5 * S))
        lz.texto(f"TRAMO {t + 1}", x, half - 158, 12,
                 color=ORO_LUZ if t == 0 else TINTA)
    lz.d.rectangle(lz.rect(-132, half - 180, 52, 3), fill=ORO)
    # 11 nodos en serpiente de 2 columnas, 76 pt por fila.
    top_y = half - 214
    spots = []
    for i in range(11):
        row = i // 2
        col = i % 2 if row % 2 == 0 else 1 - i % 2
        p = (-82 if col == 0 else 82, top_y - row * 76)
        spots.append(p)
    for i in range(10):
        for step in (1, 2):
            f = step / 3
            x = spots[i][0] + (spots[i + 1][0] - spots[i][0]) * f
            y = spots[i][1] + (spots[i + 1][1] - spots[i][1]) * f
            lz.d.ellipse(lz.rect(x, y, 6, 6), fill=(206, 164, 92, 217),
                         outline=(0, 0, 0, 115))
    # Estados del tramo 1: 1-7 liberados, 8 en juego, 9-10 con candado,
    # 11 jefe con medallón del Múcaro.
    estrellas = {1: 3, 2: 2, 3: 3, 4: 1, 5: 2, 6: 3, 7: 2}
    for i, (x, y) in enumerate(spots):
        n = i + 1
        jefe = n == 11
        if jefe:
            lz.paste(asset("mucaro-mapa"), x, y, 56)
            lz.texto("JEFE", x, y - 34, 11, color=ORO_LUZ)
        else:
            r = 23
            lz.d.ellipse(lz.rect(x, y, r * 2, r * 2),
                         fill=(58, 46, 30, 255) if n <= 8 else (20, 17, 15, 255),
                         outline=ORO if n <= 8 else (120, 110, 100, 255),
                         width=int(2 * S))
            if n <= 7:
                lz.texto(str(n), x, y + 4, 16, color=ORO_LUZ)
                for k in range(estrellas[n]):
                    estrella(lz, x + (k - (estrellas[n] - 1) / 2) * 13,
                             y - 18, 5.5)
            elif n == 8:
                lz.texto(str(n), x, y, 16, color=TINTA)
            else:
                candado(lz, x, y)
        if n == 8:
            lz.texto("EN JUEGO", x, y - 34, 10, color=ORO_LUZ)
    boton(lz, 0, -half + 64, "‹  VOLVER", w=260, h=52)
    isla(lz, ph)
    return lz.img


# ----------------------------------------------------------------------
# 3-5. Peleas
# ----------------------------------------------------------------------
def pelea(retrato, nombre, hp_txt, hp_frac, estado, linea_frac, linea_txt,
          fondo, alturas, cemi=(), lodo=(), raices=(), velo=False,
          vida=7, escudo=3, banner=None):
    L = layout(390, 844, 59, 34, "down")
    pw, ph = L["player"]
    lz = Lienzo(pw, ph, fondo)
    tablero_060(lz, L, alturas, cemi=cemi, lodo=lodo, raices=raices)
    if velo:
        # Velo de oscuridad del Múcaro: 4 s, solo visual, HUD por encima.
        capa = Image.new("RGBA", lz.img.size, (8, 6, 16, 150))
        lz.img.alpha_composite(capa)
        lz.d = Pincel(lz)
        lz.texto("OSCURIDAD · 4 s · solo visual, el HUD sigue arriba",
                 0, 0, 13, color=(245, 237, 219, 230))
    tarjeta_enemigo(lz, L, retrato, nombre, hp_txt, hp_frac, estado,
                    linea_frac, linea_txt)
    tarjeta_jugador(lz, L, vida, escudo)
    if banner:
        lz.texto(banner, 0, 60, 22, color=DORADO)
    isla(lz, ph)
    return lz.img


def spawn():
    return pelea("sombra-spawn", "Sombras ×2", "120 / 120", 1.0,
                 "Atacan en 5 s · grupo", 0.55, "3,5 s",
                 "bg_n1", [6, 5, 7, 5, 6, 4], vida=7, escudo=3)


def mucaro():
    return pelea("enemy4", "Múcaro", "330 / 330", 1.0,
                 "Oscuridad cada 25 s", 0.4, "3,5 s",
                 "bg_n4", [6, 5, 7, 5, 6, 4], cemi={(2, 3)}, lodo={(4, 1)},
                 raices={(1, 2)}, velo=True, vida=8, escudo=4,
                 banner="¡CEMÍ! 40 perforante")


def sapo():
    return pelea("enemy5", "Sapo Concho", "260 / 260", 1.0,
                 "Lodo cada 14 s · 3 gemas", 0.4, "3,5 s",
                 "bg_n5", [6, 5, 7, 5, 6, 4],
                 lodo={(1, 1), (3, 2), (4, 4)}, raices={(2, 2)},
                 vida=6, escudo=2)


# ----------------------------------------------------------------------
# 6. HUD de 10 corazones, detalle
# ----------------------------------------------------------------------
def hud_corazones():
    pw, ph = 390, 844
    lz = Lienzo(pw, ph, "bg_n2")
    capa = Image.new("RGBA", lz.img.size, (0, 0, 0, 140))
    lz.img.alpha_composite(capa)
    lz.d = Pincel(lz)
    lz.texto("HUD · 10 CORAZONES", 0, 340, 24, color=ORO_LUZ)
    lz.texto("vertical · 1 fila de 10 a 20 pt", 0, 306, 14,
             color=(245, 237, 219, 217), bold=False)
    # Tarjeta vertical real: 374 x 104, vida 6 de 10.
    cw, ch, cy = 374, 104, 225
    lz.tarjeta(0, cy, cw, ch)
    x0 = -cw / 2 + 12
    fila1 = cy + ch / 2 - 24
    vida_w = cw - 24 - 78 - 42 - 16
    corazones(lz, x0 + vida_w / 2, fila1, 6, size=20, por_fila=10)
    escudo_pill(lz, x0 + vida_w + 8 + 39, fila1, 78, 24, 3)
    lz.texto("6 llenos · 4 vacíos · escudo 3/5", 0, cy - ch / 2 + 22, 13,
             color=(245, 237, 219, 217), bold=False)
    # Tarjeta lateral real: 103 x 340, 2 filas de 5 a 17 pt.
    lz.texto("lateral · 2 filas de 5 a 17 pt", 0, 140, 14,
             color=(245, 237, 219, 217), bold=False)
    cw2, ch2, cy2 = 103, 340, -120
    lz.tarjeta(0, cy2, cw2, ch2)
    corazones(lz, 0, cy2 + ch2 / 2 - 76, 6, size=17, por_fila=5)
    escudo_pill(lz, 0, cy2 + ch2 / 2 - 130, cw2 - 18, 22, 3, pt=12)
    lz.texto("la misma vida, girada", 0, cy2 - ch2 / 2 - 22, 13,
             color=(245, 237, 219, 217), bold=False)
    isla(lz, ph)
    return lz.img


# ----------------------------------------------------------------------
# 7. Gema cemí, detalle
# ----------------------------------------------------------------------
def cemi():
    L = layout(390, 844, 59, 34, "down")
    pw, ph = L["player"]
    lz = Lienzo(pw, ph, "bg_n2")
    tablero_060(lz, L, [6, 5, 7, 5, 6, 4], cemi={(2, 3)},
                raices={(1, 2)})
    # Resalta el match junto a la cemí: rectángulo dorado.
    c = L["cell"]
    cx = (2 - 2.5) * c
    cy = (3 - 3.5) * c
    lz.d.rounded_rectangle(lz.rect(cx, cy, c * 3 + 8, c + 8), radius=10 * S,
                           outline=DORADO, width=int(3 * S))
    lz.texto("¡CEMÍ! 40 perforante", 0, 300, 22, color=DORADO)
    lz.texto("la cemí es el tipo 5 · se cobra con un match adyacente",
             0, 268, 13, color=(245, 237, 219, 217), bold=False)
    lz.paste(asset("gema-cemi-grande"), 0, -330, 90)
    lz.texto("gema-cemi-grande · 192 px", 0, -388, 12,
             color=(245, 237, 219, 184), bold=False)
    isla(lz, ph)
    return lz.img


if __name__ == "__main__":
    trabajos = (("preview-060-intro.png", intro),
                ("preview-060-mapa.png", mapa),
                ("preview-060-spawn.png", spawn),
                ("preview-060-mucaro.png", mucaro),
                ("preview-060-sapo.png", sapo),
                ("preview-060-hud-corazones.png", hud_corazones),
                ("preview-060-cemi.png", cemi))
    for nombre, hacer in trabajos:
        img = hacer()
        img.convert("RGB").save(OUT / nombre)
        print(f"{nombre}: {img.width}x{img.height} px")
