#!/usr/bin/env python3
"""Borikén 0.7.0 — maquetas de las pantallas nuevas, 390x844.

    python3 tools/preview_070.py

Espeja el Swift de GameSceneMenus.swift (mismas medidas y posiciones,
en coordenadas del jugador): menú a pantalla completa con fondo de la
isla de noche + panel grande de piedra con filo de oro grueso, mapa
agrupado de 5 nodos grandes, Bestiario con la Piedra del Sol, victoria
"¡Completado!" con check, derrota con reintento, selector de 3
dificultades, pausa, título, pelea en Caos y gema del sol en el tablero.

ANCLAS: el contenido se ancla a los bordes seguros de la gravedad
actual (GameSceneMenus.swift: `top`/`bot`). En gravedad down
(top=360, bot=385 en estas maquetas) la isla tapa los 62 pt de arriba
y el indicador de inicio los 8 de abajo: la isla se dibuja para
probar que nada la roza. En lateral NO hay otro layout: hudNode y el
overlay giran, así que la maqueta lateral es el mismo layout girado
90° (preview-070-*-giro.png), con la isla en el borde izquierdo.

Maquetas PIL, no capturas reales. Si algo se solapa aquí, se arregla en
el Swift, no en la maqueta. Los PNG salen en la raíz del proyecto y NO
se suben a GitHub. Estados enseñados:

  menu:   Caona + 4 botones + tarjeta del Desafío Diario (nodo 49).
  mapa:   tramo 1 expandido; nodos 1-7 liberados (el 1 también en Caos,
          el 3 también en Hard), el 8 disponible y pulsando, 9-10 con
          candado, boss con 7/10; tramos 2-5 cerrados.
  bestiario: juey liberado (corrupta + sana), dato real y línea del sol.
  victoria: boss 1 en Normal, check dorado, "Ver en el Bestiario ›".
  caos:   culebrón en Caos (HP 2000, línea 2,0 s), tinte + marca violetas.
  sol:    gema del sol en el tablero + "¡LUZ DEL SOL! 25 perforante".
"""

import base64
import io
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
from layout_040 import layout
import preview_040
import preview_060
from preview_040 import (Lienzo, asset as asset_xcassets, Pincel, PIEDRA, HONDO,
                         ORO, ORO_LUZ, TINTA, ROJO, VERDE, AZUL, DORADO,
                         VIOLETA, NARANJA, CRISTAL, S)
from preview_060 import (boton, fragmentos, candado, corazones,
                         tablero_060, tarjeta_enemigo, tarjeta_jugador,
                         pelea)

ROOT = Path(__file__).parent.parent
OUT = ROOT

# Bordes seguros en gravedad down (iPhone 18 Pro Max: top 59, bottom 34).
# OJO: `top`/`bot` del Swift NO son menuTop/menuBottom: top = 422-18 =
# 404 (top - 52 = borde seguro superior) y bot = 422-0 = 422
# (-bot + 52 = 52 pt sobre el borde inferior). Espejo exacto de
# `top`/`bot` en GameSceneMenus.swift.
TOP, BOT = 404.0, 422.0

# Esta copia no es un checkout git: 12 PNG viejos solo viven en
# AssetsBase64/*.b64 (CI los decodifica antes de compilar). El preview
# los decodifica en memoria cuando el PNG no está en xcassets.
_CACHE = {}


def asset070(name):
    if name in _CACHE:
        return _CACHE[name]
    try:
        im = asset_xcassets(name)
    except FileNotFoundError:
        p = ROOT / "AssetsBase64" / f"{name}.png.b64"
        text = p.read_text()
        _, _, rest = text.partition("\n")
        im = Image.open(io.BytesIO(base64.b64decode("".join(rest.split())))).convert("RGBA")
    _CACHE[name] = im
    return im


asset = asset070
preview_040.asset = asset070
preview_060.asset = asset070

GOLD = ORO
PIEDRA_PANEL = (20, 18, 38, 247)


def panel_grande(lz, pw, ph):
    """Panel grande a pantalla completa: margen 8, filo de oro 3,5."""
    lz.d.rounded_rectangle(lz.rect(0, -3, pw - 16, ph - 16), radius=22 * S,
                           fill=(0, 0, 0, 140))
    lz.d.rounded_rectangle(lz.rect(0, 0, pw - 16, ph - 16), radius=22 * S,
                           fill=PIEDRA_PANEL, outline=GOLD, width=int(3.5 * S))
    lz.d.rounded_rectangle(lz.rect(0, 0, pw - 26, ph - 26), radius=18 * S,
                           outline=(246, 216, 154, 26), width=S)


def boton2(lz, cx, cy, texto, w=260, h=52, pt=19, color=ORO_LUZ,
           outline=GOLD):
    lz.d.rounded_rectangle(lz.rect(cx, cy - 3, w, h), radius=14 * S,
                           fill=(0, 0, 0, 120))
    lz.d.rounded_rectangle(lz.rect(cx, cy, w, h), radius=14 * S,
                           fill=PIEDRA, outline=outline, width=int(1.8 * S))
    lz.d.rounded_rectangle(lz.rect(cx, cy, w - 7, h - 7), radius=11 * S,
                           outline=(246, 216, 154, 33), width=S)
    lz.texto(texto, cx, cy, pt, color=color)


def check(lz, cx, cy, estado, lado=16):
    """Check dorado / violeta / vacío (assets check-*)."""
    nombre = {"dorado": "check-dorado", "violeta": "check-violeta",
              "vacio": "check-vacio"}[estado]
    lz.paste(asset(nombre), cx, cy, lado)


def checks_row(lz, cx, cy, estados, lado=16, gap=6):
    total = 3 * lado + 2 * gap
    for i, e in enumerate(estados):
        check(lz, cx - total / 2 + lado / 2 + i * (lado + gap), cy, e, lado)


def medallon(lz, cx, cy, imagen, r, anillo=GOLD, pulso=False):
    """Medallón circular: imagen recortada en círculo + anillo."""
    im = asset(imagen).convert("RGBA")
    lado_px = max(2, int(r * 2 * S))
    im = im.resize((lado_px, lado_px), Image.LANCZOS)
    mascara = Image.new("L", im.size, 0)
    ImageDraw.Draw(mascara).ellipse([0, 0, lado_px, lado_px], fill=255)
    x, y = lz.xy(cx - r, cy + r)
    lz.img.paste(im, (int(x), int(y)), mascara)
    lz.d = Pincel(lz)
    lz.d.ellipse(lz.rect(cx, cy, r * 2, r * 2), outline=anillo,
                 width=int(2.5 * S))
    if pulso:
        lz.d.ellipse(lz.rect(cx, cy, (r + 6) * 2, (r + 6) * 2),
                     outline=(246, 216, 154, 160), width=int(2 * S))


def sombra_nodo(lz, cx, cy, n, abierto, hecho, estados, disponible=False):
    """Nodo sombra del tramo: círculo + número/candado + 3 checks."""
    r = 19
    lz.d.ellipse(lz.rect(cx, cy, r * 2, r * 2),
                 fill=(18, 15, 36, 230),
                 outline=GOLD if hecho else (TINTA if abierto else (120, 110, 100, 255)),
                 width=int(2.5 * S if (hecho or abierto) else 1.5 * S))
    if abierto:
        lz.texto(str(n), cx, cy + 7, 12, color=TINTA, bold=False)
    else:
        candado(lz, cx, cy + 3)
    checks_row(lz, cx, cy - 9, estados, lado=11, gap=2)
    if disponible:
        lz.d.ellipse(lz.rect(cx, cy, (r + 5) * 2, (r + 5) * 2),
                     outline=(246, 216, 154, 180), width=int(2 * S))


def isla(lz, ph):
    """Isla dinámica (arriba) + indicador de inicio (abajo), en
    coordenadas de pantalla para gravedad down: lo que tapa el aparato."""
    lz.d.rounded_rectangle(lz.rect(0, ph / 2 - 29.5, 126, 37), radius=18 * S,
                           fill=(0, 0, 0, 255))
    lz.d.rounded_rectangle(lz.rect(0, -ph / 2 + 8, 139, 5), radius=2 * S,
                           fill=(255, 255, 255, 200))


def isla_lado(img):
    """Isla en el borde izquierdo (gravedad lateral): el aparato no gira."""
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4, img.height // 2 - 63 * S, 41 * S,
                         img.height // 2 + 63 * S], radius=18 * S, fill=(0, 0, 0, 255))
    return img


def titulo_pantalla(lz, texto, y, pt=34):
    lz.texto(texto, 0, y, pt, color=ORO)


def girar(img):
    """El mismo layout, girado 90°: así se ve de lado (hudNode gira)."""
    return img.rotate(90, expand=True)


# ----------------------------------------------------------------------
# 1. Título (fondo intro-0.6, versión 0.7.0)
# ----------------------------------------------------------------------
def titulo():
    pw, ph = 390, 844
    lz = Lienzo(pw, ph, "intro-0.6")
    panel_grande(lz, pw, ph)
    lz.paste(asset("titulo-boriken"), 0, TOP - 150, 330, 330 * 490 / 1245)
    lz.texto("0.7.0 · 5 niveles · Vankonig Studios", 0, TOP - 150 - 65 - 26,
             14, color=ORO_LUZ, bold=False)
    fragmentos(lz, 0, TOP - 150 - 65 - 60, 0)
    lz.texto("Fragmentos  0 de 5", 0, TOP - 150 - 65 - 98, 13,
             color=(245, 237, 219, 217), bold=False)
    boton2(lz, 0, -70, "PRESS START", w=248, h=58, pt=25)
    lz.paste(asset("kuku"), -pw / 2 + 62, -BOT + 92, 66, 66 * 805 / 969)
    lz.paste(asset("quebrantador-sombra"), pw / 2 - 54, -BOT + 92, 52, 77)
    return lz.img


# ----------------------------------------------------------------------
# 2. Menú principal
# ----------------------------------------------------------------------
def menu():
    pw, ph = 390, 844
    lz = Lienzo(pw, ph, "fondo-menu-noche")
    panel_grande(lz, pw, ph)
    lz.paste(asset("caona-retrato"), -112, TOP - 80, 92, 92)
    lz.texto("CAONA", 16, TOP - 52, 24, color=ORO)
    lz.texto("La que cose el corazón", 16, TOP - 82, 14,
             color=(245, 237, 219, 217), bold=False)
    fragmentos(lz, 16, TOP - 116, 1)
    for i, txt in enumerate(("AVENTURA", "MODO LIBRE", "BESTIARIO", "AJUSTES")):
        boton2(lz, 0, TOP - 226 - i * 60, txt)
    # Tarjeta del Desafío Diario (aparte, no quinto botón).
    lz.d.rounded_rectangle(lz.rect(0, TOP - 226 - 180 - 72, 300, 76),
                           radius=16 * S, fill=HONDO,
                           outline=GOLD, width=int(2 * S))
    lz.texto("DESAFÍO DIARIO", 0, TOP - 226 - 180 - 72 + 16, 19, color=ORO)
    lz.texto("La sombra ataca más despacio hoy · Nodo 49", 0,
             TOP - 226 - 180 - 72 - 18, 13,
             color=(245, 237, 219, 217), bold=False)
    lz.texto("Vira el teléfono: la gravedad obedece", 0, -BOT + 52, 14,
             color=(245, 237, 219, 204), bold=False)
    lz.paste(asset("kuku"), -pw / 2 + 56, -BOT + 120, 60, 60 * 805 / 969)
    return lz.img


# ----------------------------------------------------------------------
# 3. Mapa agrupado
# ----------------------------------------------------------------------
def mapa():
    pw, ph = 390, 844
    lz = Lienzo(pw, ph, "fondo-menu-noche")
    panel_grande(lz, pw, ph)
    boton2(lz, -pw / 2 + 60, TOP - 48, "‹ Título", w=96, h=36, pt=15)
    titulo_pantalla(lz, "AVENTURA", TOP - 50, pt=30)
    lz.texto("Sombras liberadas: 12/50", 0, TOP - 86, 15, color=ORO)
    fragmentos(lz, 0, TOP - 116, 0)
    # Estados del tramo 1: 1-7 liberados (1 también Caos, 3 también Hard),
    # 8 disponible y pulsando, 9-10 con candado, boss con 7/10.
    estados = {1: ("dorado", "vacio", "violeta"), 2: ("dorado", "vacio", "vacio"),
               3: ("dorado", "dorado", "vacio"), 4: ("dorado", "vacio", "vacio"),
               5: ("dorado", "vacio", "vacio"), 6: ("dorado", "vacio", "vacio"),
               7: ("dorado", "vacio", "vacio"), 8: ("vacio", "vacio", "vacio"),
               9: ("vacio", "vacio", "vacio"), 10: ("vacio", "vacio", "vacio")}
    y = TOP - 140
    nombres = ["Juey Enredado", "Guabá de las Raíces", "El Culebrón",
               "Múcaro", "Sapo Concho"]
    miras = ["boss-mira-juey", "boss-mira-guaba", "boss-mira-culebron",
             "boss-mira-mucaro", "boss-mira-sapo"]
    for seg in range(5):
        expandido = seg == 0
        h = 260 if expandido else 72
        cy = y - h / 2
        if expandido:
            medallon(lz, 0, cy + 87, miras[0], 42)
            lz.texto(nombres[0], 0, cy + 30, 20, color=ORO)
            lz.texto("Sombras liberadas: 7/10", -70, cy + 2, 13,
                     color=(245, 237, 219, 217), bold=False)
            checks_row(lz, 75, cy + 2, ("vacio", "vacio", "vacio"))
            for i, n in enumerate(range(1, 11)):
                row, col = divmod(i, 5)
                sombra_nodo(lz, (col - 2) * 44, cy - 32 - row * 48, n,
                            abierto=n <= 8, hecho=n <= 7, estados=estados[n],
                            disponible=(n == 8))
            lz.texto("El jefe se reta con 10/10 sombras", 0, cy - 112, 13,
                     color=(245, 237, 219, 191), bold=False)
        else:
            medallon(lz, -140, cy, miras[seg], 30,
                     anillo=(120, 110, 100, 255))
            candado(lz, -140, cy)
            lz.texto(nombres[seg], 10, cy + 18, 19, color=ORO)
            lz.texto("Sombras liberadas: 0/10", 10, cy - 6, 12,
                     color=(245, 237, 219, 140), bold=False)
            checks_row(lz, 10, cy - 22, ("vacio", "vacio", "vacio"), lado=14, gap=5)
        y -= h + 6
    return lz.img


# ----------------------------------------------------------------------
# 4. Bestiario (juey liberado) y victoria (boss 1)
# ----------------------------------------------------------------------
def bestiario():
    pw, ph = 390, 844
    lz = Lienzo(pw, ph, "fondo-menu-noche")
    panel_grande(lz, pw, ph)
    titulo_pantalla(lz, "BESTIARIO", TOP - 52)
    lz.texto("1 / 5", 0, TOP - 92, 14, color=(245, 237, 219, 204), bold=False)
    lz.paste(asset("bestiario-juey"), -82, TOP - 190, 150, 150)
    lz.paste(asset("juey-sano"), 82, TOP - 190, 150, 150)
    lz.texto("Juey Enredado", 0, TOP - 292, 20, color=ORO)
    lz.texto("Fragmento 1 de 5", 0, TOP - 322, 14, color=ORO, bold=False)
    lz.texto("Cangrejo de tierra que vive en cuevas que excava en la costa y sale de noche a comer.",
             0, TOP - 358, 14, bold=False, ancho=320)
    lz.texto("Tira rocas.", 0, TOP - 396, 14,
             color=(245, 237, 219, 204), bold=False)
    lz.texto("Algo se enreda entre las raíces, esperando.", 0, TOP - 430, 13,
             color=CRISTAL, bold=False)
    lz.paste(asset("gema-sol-grande"), -150, TOP - 480, 44, 44)
    lz.texto("El sol viejo de la isla limpia la oscuridad.", 10, TOP - 480,
             13, color=ORO, bold=False, ancho=280)
    fragmentos(lz, 0, TOP - 540, 1)
    lz.texto("Fragmentos  1 de 5", 0, TOP - 578, 14,
             color=(245, 237, 219, 204), bold=False)
    boton2(lz, -110, TOP - 640, "‹", w=64, h=44, pt=20)
    boton2(lz, 0, TOP - 640, "‹ Menú", w=150, h=44, pt=17)
    boton2(lz, 110, TOP - 640, "›", w=64, h=44, pt=20)
    return lz.img


def victoria():
    pw, ph = 390, 844
    lz = Lienzo(pw, ph, "fondo-menu-noche")
    panel_grande(lz, pw, ph)
    titulo_pantalla(lz, "¡Completado!", TOP - 52)
    check(lz, 0, TOP - 128, "dorado", lado=90)
    lz.paste(asset("liberacion"), -78, TOP - 232, 96, 120)
    lz.paste(asset("heart"), 78, TOP - 232, 82, 82)
    lz.texto("El juey se sacude el cristal y se va de lado, libre.", 0,
             TOP - 308, 16, bold=False, ancho=292)
    lz.texto("Fragmento 1 de 5", 0, TOP - 344, 16, color=ORO, bold=False)
    lz.texto("En la oscuridad, El Quebrantador ríe. Esto no ha terminado.",
             0, TOP - 380, 13, color=CRISTAL, bold=False, ancho=292)
    boton2(lz, 0, -40, "Ver en el Bestiario ›", w=260, h=52, pt=19)
    boton2(lz, -95, -110, "Mapa", w=170, h=44, pt=15)
    boton2(lz, 95, -110, "Rejugar el nodo", w=170, h=44, pt=15)
    return lz.img


def derrota():
    pw, ph = 390, 844
    lz = Lienzo(pw, ph, "fondo-menu-noche")
    panel_grande(lz, pw, ph)
    titulo_pantalla(lz, "LA SOMBRA AGUANTÓ", TOP - 52, pt=26)
    lz.paste(asset("sombra-spawn"), 0, TOP - 150, 92, 92)
    lz.texto("La sombra sigue en el nodo 8. Respira, acomoda las gemas y vira con intención.",
             0, TOP - 240, 16, bold=False, ancho=292)
    boton2(lz, 0, TOP - 320, "OTRA VEZ, YA", w=260, h=52, pt=20)
    boton2(lz, 0, TOP - 380, "Mapa", w=180, h=44, pt=17)
    lz.paste(asset("kuku"), -pw / 2 + 60, -BOT + 80, 64, 64 * 805 / 969)
    lz.texto("Caona no se rinde.", 0, -BOT + 80, 15,
             color=(245, 237, 219, 217), bold=False)
    return lz.img


# ----------------------------------------------------------------------
# 5. Selector de dificultad (nodo 8: Normal hecho, Hard abierto, Caos 🔒)
# ----------------------------------------------------------------------
def dificultad():
    pw, ph = 390, 844
    lz = Lienzo(pw, ph, "fondo-menu-noche")
    panel_grande(lz, pw, ph)
    lz.texto("Sombras del Quebrantador", 0, TOP - 52, 24, color=ORO)
    lz.texto("Nodo 8 · Tramo 1", 0, TOP - 88, 15,
             color=(245, 237, 219, 217), bold=False)
    checks_row(lz, 0, TOP - 122, ("dorado", "vacio", "vacio"), lado=20, gap=8)
    boton2(lz, 0, TOP - 190, "NORMAL", w=300, h=56, pt=19)
    check(lz, 118, TOP - 190 + 22, "dorado", lado=26)
    boton2(lz, 0, TOP - 254, "HARD", w=300, h=56, pt=19)
    boton2(lz, 0, TOP - 318, "CAOS", w=300, h=56, pt=19,
           color=CRISTAL, outline=CRISTAL)
    # La fuente del preview no tiene el emoji 🔒 (en iOS sí se ve): se
    # dibuja el candado a mano para que la maqueta no enseñe un □.
    candado(lz, 52, TOP - 318)
    lz.texto("Caos se desbloquea al completar este nodo en Hard.", 0,
             TOP - 370, 14, color=(245, 237, 219, 204), bold=False, ancho=310)
    boton2(lz, 0, -BOT + 52, "‹ Mapa", w=180, h=44, pt=17)
    return lz.img


# ----------------------------------------------------------------------
# 6b. Intro de nivel (nodo 1, Normal, con tutorial del sol)
# ----------------------------------------------------------------------
def intro():
    pw, ph = 390, 844
    lz = Lienzo(pw, ph, "fondo-menu-noche")
    panel_grande(lz, pw, ph)
    lz.texto("La Vereda Mojada", 0, TOP - 64, 15,
             color=(245, 237, 219, 204), bold=False)
    lz.texto("Sombras del Quebrantador", 0, TOP - 96, 23, color=ORO, ancho=330)
    lz.paste(asset("sombra-spawn"), 0, TOP - 192, 128, 128)
    lz.texto("Las sombras se mueven entre las piedras.", 0, TOP - 308, 19,
             bold=False, ancho=292)
    lz.paste(asset("gema-sol"), -120, TOP - 360, 40, 40)
    lz.texto("El sol viejo de la isla limpia la oscuridad.", 20, TOP - 360,
             13, color=ORO, bold=False, ancho=240)
    lz.texto("Sombras ×3 · HP 120 · ataca cada 4 s · línea cada 3,0 s", 0,
             TOP - 404, 13, color=(245, 237, 219, 191), bold=False, ancho=292)
    lz.paste(asset("caona-retrato"), -pw / 2 + 50, -BOT + 60, 44, 44)
    boton2(lz, 0, -BOT + 140, "A LIBERARLO", w=260, h=54, pt=21)
    boton2(lz, 0, -BOT + 82, "Mapa", w=150, h=44, pt=16)
    return lz.img


# ----------------------------------------------------------------------
# 6. Pausa y Ajustes
# ----------------------------------------------------------------------
def pausa():
    pw, ph = 390, 844
    lz = Lienzo(pw, ph, "fondo-menu-noche")
    panel_grande(lz, pw, ph)
    titulo_pantalla(lz, "PAUSA", TOP - 52)
    for i, txt in enumerate(("Seguir jugando", "Reiniciar el nivel", "Salir al mapa")):
        boton2(lz, 0, TOP - 130 - i * 60, txt, w=260, h=52, pt=18)
    for i, txt in enumerate(("Giro: Normal", "Sonido: Sí", "Vibración: Sí", "Sensor centrado")):
        col, row = i % 2, i // 2
        boton2(lz, -85 if col == 0 else 85, TOP - 340 - row * 52, txt,
               w=160, h=44, pt=14)
    fragmentos(lz, 0, -BOT + 120, 1)
    lz.texto("Fragmentos  1 de 5", 0, -BOT + 82, 14,
             color=(245, 237, 219, 204), bold=False)
    return lz.img


def ajustes():
    pw, ph = 390, 844
    lz = Lienzo(pw, ph, "fondo-menu-noche")
    panel_grande(lz, pw, ph)
    titulo_pantalla(lz, "AJUSTES", TOP - 52)
    for i, txt in enumerate(("Sonido: Sí", "Vibración: Sí",
                             "Sensibilidad del giro: Normal",
                             "Borrar progreso", "Desarrollador", "‹ Menú")):
        boton2(lz, 0, TOP - 116 - i * 48, txt, w=276, h=44, pt=16)
    # Candado a mano (la fuente del preview no tiene el emoji 🔒).
    candado(lz, 108, TOP - 116 - 4 * 48)
    lz.texto("Borrar quita liberados, Hard, Caos, diario, nodos y sombras. El récord de la Mina se queda.",
             0, -BOT + 56, 13, color=(245, 237, 219, 191), bold=False, ancho=300)
    return lz.img


# ----------------------------------------------------------------------
# 7. Pelea en Caos y gema del sol (reutilizan pelea/tablero de la 0.6.0)
# ----------------------------------------------------------------------
def caos():
    img = pelea("enemy3", "El Culebrón", "2000 / 2000", 1.0,
                "Viraje cada 12 s · trucos cada 10 s", 0.4, "2,0 s",
                "bg_n3", [6, 5, 7, 5, 6, 4], vida=6, escudo=2)
    # Tinte violeta sobre el tablero + marca del remolino en el retrato.
    lz = Lienzo.__new__(Lienzo)
    lz.img = img.convert("RGBA")
    lz.pw, lz.ph = 390, 844
    lz.d = Pincel(lz)
    tinte = asset("tinte-caos").resize((390 * S, 844 * S), Image.LANCZOS)
    lz.img.alpha_composite(tinte)
    lz.d = Pincel(lz)
    L = layout(390, 844, 59, 34, "down")
    _, cy, cw, ch = L["enemy"]
    retrato = min(ch - 20, 92.0)
    r = retrato / 2 + 4
    px = -cw / 2 + 12 + r
    lz.paste(asset("caos-marca"), px + r / 2, cy + r / 2, 46, 46)
    lz.texto("CAOS", px, cy - r - 14, 16, color=CRISTAL)
    return lz.img


def sol():
    L = layout(390, 844, 59, 34, "down")
    pw, ph = L["player"]
    lz = Lienzo(pw, ph, "bg_n2")
    tablero_060(lz, L, [6, 5, 7, 5, 6, 4], cemi=set(), lodo={(1, 1)},
                raices={(1, 2)})
    # El sol en la celda (2,3): encima de la gema que había ahí.
    c = L["cell"]
    cx = (2 - 2.5) * c
    cy = (3 - 3.5) * c
    lz.d.rounded_rectangle(lz.rect(cx, cy, c * 3 + 8, c + 8), radius=10 * S,
                           outline=DORADO, width=int(3 * S))
    lz.paste(asset("gema-sol"), cx, cy, c * 0.96)
    lz.texto("¡LUZ DEL SOL! 25 perforante", 0, 300, 22, color=DORADO)
    lz.texto("El sol viejo de la isla limpia la oscuridad.", 0, 268, 13,
             color=(245, 237, 219, 217), bold=False)
    lz.paste(asset("gema-sol-grande"), 0, -330, 90)
    lz.texto("gema-sol-grande · 512 px", 0, -388, 12,
             color=(245, 237, 219, 184), bold=False)
    return lz.img


def con_isla(img):
    """Copia con la isla y el indicador de inicio (gravedad down)."""
    img = img.copy()
    lz = Lienzo.__new__(Lienzo)
    lz.img, lz.pw, lz.ph = img, 390, 844
    lz.d = Pincel(lz)
    isla(lz, 844)
    return img


if __name__ == "__main__":
    trabajos = (("preview-070-titulo.png", titulo),
                ("preview-070-menu.png", menu),
                ("preview-070-mapa.png", mapa),
                ("preview-070-dificultad.png", dificultad),
                ("preview-070-intro.png", intro),
                ("preview-070-bestiario.png", bestiario),
                ("preview-070-victoria.png", victoria),
                ("preview-070-derrota.png", derrota),
                ("preview-070-pausa.png", pausa),
                ("preview-070-ajustes.png", ajustes),
                ("preview-070-caos.png", caos),
                ("preview-070-sol.png", sol))
    bases = {}
    for nombre, hacer in trabajos:
        img = hacer()
        bases[nombre] = img
        con_isla(img).convert("RGB").save(OUT / nombre)
        print(f"{nombre}: {img.width}x{img.height} px")
    # El mismo layout, girado: así se ve de lado (la isla no gira).
    for base in ("preview-070-menu.png", "preview-070-mapa.png"):
        giro = isla_lado(girar(bases[base]))
        nombre = base.replace(".png", "-giro.png")
        giro.convert("RGB").save(OUT / nombre)
        print(f"{nombre}: {giro.width}x{giro.height} px")
