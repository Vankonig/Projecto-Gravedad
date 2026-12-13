#!/usr/bin/env python3
"""Borikén 0.8.5 — maquetas (NO capturas) del feedback.

    python3 tools/preview_085.py

Genera preview-085-{mapa,mapa-es,mapa-boss,dificultad}.png +
lámina de 4 gravedades de cada una. MAQUETAS con PIL que espejan
MapLayout085: título ADVENTURE/AVENTURA 26 pt en y=192, completo
dentro del recuadro (marco interior ±231 x ±124) con aire y sin
pisar el adorno; filas desde y=168 (expandida 180, cerradas 38,
hueco 2, fondo -172); Back/Atrás 160x40 en y=-202. SIN bolitas en
el mapa: tabletas solo con número o candado CENTRADO, nombres de
bosses sin marcadores. Los checks se ven solo al escoger el nivel:
la maqueta de dificultad enseña la fila de checks centrada y el
check en cada botón completado.
"""
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from preview_080 import (Lienzo, checks3, isla, lamina_gravedades,
                         marco, panel, S, CRISTAL, ORO, ORO_LUZ, TINTA,
                         ROOT)
from preview_082 import candado, LOSA
from preview_083 import VERDE, ORO_TENUE, LOSA_TENUE
from preview_084 import boton084, texto_max, tarjeta084, marco_caona084
import preview_083 as p083
from preview_083 import (tablero, corazones, pildora, escudo_texto,
                         chip_corazon, chip_gravedad, LOSA)
from preview_080 import ORO_LUZ


def tableta085(lz, x, y, numero=None, disponible=False, liberada=False, mejor=None):
    """Tableta 46x40 sin bolitas: solo número 15 pt o candado 17,
    centrados horizontal y vertical."""
    abierta = numero is not None
    x0, y0 = lz.xy(x - 23, y + 20)
    x1, y1 = lz.xy(x + 23, y - 20)
    if disponible:
        lz.d.rounded_rectangle([x0 - 2 * S, y0 - 2 * S,
                                x1 + 2 * S, y1 + 2 * S],
                               radius=13 * S, outline=ORO_LUZ,
                               width=int(2.5 * S))
    rojo = (235, 76, 61, 255)
    filo = (ORO if mejor == "chaos" else rojo if mejor == "hard"
            else VERDE if (liberada or mejor == "normal")
            else ORO if abierta else ORO_TENUE)
    lz.d.rounded_rectangle(
        [x0, y0, x1, y1], radius=12 * S,
        fill=LOSA if abierta else LOSA_TENUE,
        outline=filo, width=int(2.2 * S))
    ix0, iy0 = lz.xy(x - 19, y + 16)
    ix1, iy1 = lz.xy(x + 19, y - 16)
    lz.d.rounded_rectangle(
        [ix0, iy0, ix1, iy1], radius=9 * S,
        outline=(ORO[0], ORO[1], ORO[2], 97 if abierta else 64),
        width=S)
    if mejor == "chaos":
        # Filo violeta por dentro (brillo suave se sugiere con el oro).
        vx0, vy0 = lz.xy(x - 19.5, y + 16.5)
        vx1, vy1 = lz.xy(x + 19.5, y - 16.5)
        lz.d.rounded_rectangle([vx0, vy0, vx1, vy1], radius=9 * S,
                               outline=(168, 92, 255, 255),
                               width=int(1.8 * S))
    if abierta:
        lz.texto(str(numero), x, y, 15, color=TINTA,
                 serif=False, bold=False)
    else:
        candado(lz, x, y, 17)


def mapa(idioma="en", boss_despierto=False):
    en = idioma == "en"
    lz = Lienzo("fondo-menu-noche")
    panel(lz, 510)
    # Título bajado y centrado dentro del recuadro (y=192, 26 pt).
    lz.texto("ADVENTURE" if en else "AVENTURA", 0, 192, 26, color=ORO)
    # Expandido: filas desde 168, alto 180, centro cy=78.
    cy = 168 - 180 / 2
    if boss_despierto:
        velo = Image.new("RGBA", lz.img.size, (0, 0, 0, 0))
        gx, gy = lz.xy(-81, cy + 58)
        ImageDraw.Draw(velo).ellipse(
            [gx - 42 * S, gy - 42 * S, gx + 42 * S, gy + 42 * S],
            fill=(168, 92, 255, 77))
        velo = velo.filter(ImageFilter.GaussianBlur(10 * S))
        lz.img.alpha_composite(velo)
        lz.d = ImageDraw.Draw(lz.img)
    marco(lz, "boss-mira-juey", 1, -81, cy + 58, 36)
    # Nombre centrado con el medallón, sin checks debajo.
    texto_max(lz, "Tangled Juey" if en else "Juey Enredado",
              36.5, cy + 58, 16.5, 150)
    for i in range(10):
        fila, col = divmod(i, 5)
        x = (-98, -49, 0, 49, 98)[col]
        y = cy + (6 if fila == 0 else -36)
        if boss_despierto:
            tableta085(lz, x, y, numero=i + 1, liberada=True,
                       mejor=(None, 'normal', 'hard', 'chaos')[min(i, 3)] if i else None)
        elif i == 0:
            tableta085(lz, x, y, numero=1, disponible=True)
        else:
            tableta085(lz, x, y)
    if boss_despierto:
        boton084(lz, "CHALLENGE THE BOSS ›" if en else "RETAR AL JEFE ›",
                 0, cy - 74, w=228, h=28, pt=16, activo=True,
                 color=CRISTAL)
    # Cerrados (38 de alto): grupo medallón+nombre centrado sin
    # checks; marco 41x36 en x=-91, nombre centrado x=26,5 máx 170.
    cerrados = [
        (2, "boss-mira-guaba",
         "Guabá of the Roots" if en else "Guabá de las Raíces"),
        (3, "boss-mira-culebron",
         "The Culebrón" if en else "El Culebrón"),
        (4, "boss-mira-mucaro", "Múcaro"),
        (5, "boss-mira-sapo", "Sapo Concho"),
    ]
    y = 168 - 180 - 2
    for nivel, img, nombre in cerrados:
        cyy = y - 19
        marco(lz, img, nivel, -91, cyy, 24, alpha=0.55)
        candado(lz, -91, cyy, 16)
        texto_max(lz, nombre, 26.5, cyy, 15.5, 170)
        y -= 40
    boton084(lz, "Back" if en else "Atrás", 0, -202, w=160, h=40, pt=17)
    isla(lz)
    return lz.img


def dificultad():
    """Al escoger el nivel SÍ se ven los checks: fila centrada
    (20 pt, hueco 8, y=64) y check en cada botón completado.
    Ejemplo ilustrativo: nodo 1 con Normal completado."""
    lz = Lienzo("fondo-menu-noche")
    panel(lz, 500)
    marco(lz, "sombra-spawn", 1, 0, 176, 58)
    lz.texto("Sombras del Quebrantador", 0, 116, 20, color=ORO)
    lz.texto("Nodo 1 · Tramo 1", 0, 90, 15.5, color=TINTA,
             serif=False, bold=False)
    checks3(lz, ["verde", "vacio", "vacio"], 0, 64, lado=20, gap=8)
    # Normal completado (check), Hard abierto, Caos bloqueado.
    boton084(lz, "Normal", 0, 18, w=248, h=52, pt=20, activo=True)
    checks3(lz, ["verde"], 96, 36, lado=26, gap=0)
    boton084(lz, "Difícil", 0, -42, w=248, h=52, pt=20)
    boton084(lz, "Caos", 0, -102, w=248, h=52, pt=20, color=CRISTAL)
    candado(lz, 96, -102, 20)
    lz.texto("Completa Difícil para abrir Caos.", 0, -148, 14.5,
             color=TINTA, serif=False, bold=False, wrap=248)
    boton084(lz, "Atrás", 0, -198, w=160, h=48, pt=17)
    isla(lz)
    return lz.img


def medallon_pausa085(lz, x, y):
    """Pausa medallón de piedra evidente (PauseStone085): disco
    r=23, filo de oro 3,5, anillo r=19, rombitos y glifo 22."""
    cx, cy = lz.xy(x, y)
    r = 23 * S
    lz.d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=LOSA,
                 outline=ORO, width=int(3.5 * S))
    ri = 19 * S
    capa = Image.new("RGBA", lz.img.size, (0, 0, 0, 0))
    ImageDraw.Draw(capa).ellipse(
        [cx - ri, cy - ri, cx + ri, cy + ri], fill=(20, 17, 15, 140))
    lz.img.alpha_composite(capa)
    lz.d = ImageDraw.Draw(lz.img)
    lz.d.ellipse([cx - ri, cy - ri, cx + ri, cy + ri],
                 outline=(ORO[0], ORO[1], ORO[2], 140),
                 width=int(1.4 * S))
    for signo in (-1, 1):
        dx, dy = lz.xy(x, y + signo * 20)
        d = 4.6 * S
        lz.d.polygon([(dx, dy - d), (dx + d, dy), (dx, dy + d),
                      (dx - d, dy)], fill=ORO)
    lz.texto("❚❚", x, y, 22, color=ORO_LUZ, serif=False)


def combate():
    """Combate vertical sin botones de virar: chips a todo ancho,
    pausa medallón de piedra evidente y Caona con marco. Espeja
    placeCombatVertical 085 (tarjeta jugador cy=-321, filas
    -293/-346; chipW=172, centros ±89; pausa x=149)."""
    p083.tarjeta_piedra = tarjeta084
    p083.marco_caona = marco_caona084
    lz = Lienzo("bg_n2")
    tablero(lz, 6, 8)
    tarjeta084(lz, 0, 308.5, 374, 103)
    marco(lz, "enemy2", 2, -129.5, 308.5, 83 * 0.72)
    x0, y0 = lz.xy(-129.5 - 45.5, 308.5 + 45.5)
    x1, y1 = lz.xy(-129.5 + 45.5, 308.5 - 45.5)
    lz.d.arc([x0, y0, x1, y1], start=-90, end=120,
             fill=(255, 158, 51, 255), width=3 * S)
    lz.texto("Guabá de las Raíces", 51.5, 344, 18)
    pildora(lz, 51.5, 318, 247, 24, 0.45, (217, 56, 51, 255),
            texto="450 / 1000", cuartos=True)
    lz.texto("Ataca en 4 s · raíces", 51.5, 295, 13,
             color=TINTA, serif=False, bold=False)
    lz.texto("LÍNEA", -50, 271, 10.5, color=TINTA, serif=False)
    pildora(lz, 76.5, 271, 197, 12, 0.6, (255, 199, 64, 255))
    tarjeta084(lz, 0, -321, 374, 104)
    # Sin ↺ ↻: los chips ocupan toda la fila de manos.
    chip_corazon(lz, -89, -346, 172, 44)
    chip_gravedad(lz, 89, -346, 172, 44)
    corazones(lz, -48, -293, 154, 15.4, 10)
    pildora(lz, 86, -293, 78, 24, 0.4, (51, 140, 230, 255))
    escudo_texto(lz, 86, -293)
    medallon_pausa085(lz, 149, -293)
    marco_caona084(lz, -153, -293, 44)
    # Ayudita de girar (primera pelea): letrero de piedra/oro con
    # telefonito virando, discreto sobre el tablero.
    from preview_084 import boton084 as _b
    _b(lz, "", 0, -394, w=196, h=36, pt=15)
    # Telefonito inclinado a la izquierda del letrero.
    import math as _m
    cx, cy = lz.xy(-68, -394)
    ang = 0.45
    pts = []
    for dx, dy in [(-10, -17), (10, -17), (10, 17), (-10, 17)]:
        rx = dx * _m.cos(ang) - dy * _m.sin(ang)
        ry = dx * _m.sin(ang) + dy * _m.cos(ang)
        pts.append((cx + rx * S, cy - ry * S))
    lz.d.polygon(pts, fill=LOSA, outline=ORO)
    lz.texto("Gira el celular", 18, -394, 15, color=ORO)
    isla(lz)
    return lz.img


if __name__ == "__main__":
    pantallas = [("mapa", mapa("en")),
                 ("mapa-es", mapa("es")),
                 ("mapa-boss", mapa("es", boss_despierto=True)),
                 ("dificultad", dificultad()),
                 ("combate", combate())]
    for nombre, img in pantallas:
        img.convert("RGB").save(ROOT / f"preview-085-{nombre}.png")
        hoja = (p083.lamina_combate(img) if nombre == "combate"
                else lamina_gravedades(img, False))
        hoja.convert("RGB").save(
            ROOT / f"preview-085-{nombre}-gravedades.png")
        print(f"preview-085-{nombre}.png + lámina de 4 gravedades "
              f"(maqueta, no captura)")
