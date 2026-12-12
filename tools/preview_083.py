#!/usr/bin/env python3
"""Borikén 0.8.3 (build 15) — maquetas (NO capturas) del feedback.

    python3 tools/preview_083.py

Genera preview-083-{mapa,mapa-es,mapa-boss,menu,ajustes,splash,
combate}.png + lámina de
4 gravedades de cada una. Son MAQUETAS dibujadas con PIL que
espejan las coordenadas del Swift (MapLayout083 / contrato
tools/INTEGRACION-083.md), no capturas del juego: la fuente
monumental se aproxima con DejaVu Serif Bold (en el iPhone es
Georgia-Bold) y el pulso de la tableta disponible se sugiere con
un filo más encendido.

Mapa Adventure en English como la foto de William (0/50, tramo
Juey expandido) y el mismo en español: título centrado DENTRO del
marco (y=208), UN solo contador amarillo X/50 (y=178, sin
contadores blancos por animal), tabletas de piedra 46x40 en vez
de circulitos negros (número/candado en y=8, checks de 13 pt en
y=-11), bosses bloqueados con el candado sobre el medallón (sin
badge de check sobre el marco), nombres cerrados alineados a la
izquierda desde x=-74 sin tocar los checks de x=94, Sapo Concho
dentro del recuadro y Back/Atrás 160x40 abajo (y=-208). La
lámina mapa-boss enseña el tramo a 10/10 con el boss despierto:
resplandor violeta tras el medallón, tabletas liberadas con filo
verde y botón RETAR AL JEFE centrado. Menú principal con los 5
iconitos de piedra (brújula, pico, huella, sol, engranaje en
x=-88, etiqueta en x=+14). Ajustes en English con Back como
último botón. Splash del sol con el
brillo SOLO sobre el disco (a mitad de pasada); el nombre
VANKONIG STUDIOS queda quieto, sin banda encima. Combate (§6):
medallones de piedra ↺/❚❚/↻ (GameButtonStyle083) y Caona con su
tableta arqueada (CaonaFrame083) en la tarjeta del jugador,
vertical y lateral con las coordenadas reales de
placeCombatVertical/Lateral en 390x844 (celda 59).
"""
import math
import pathlib
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from preview_080 import (Lienzo, asset, checks3, font, isla,
                         lamina_gravedades, marco, panel, PW, PH, S,
                         CRISTAL, ORO, ORO_LUZ, TINTA, ROOT)
from preview_082 import boton, candado, lamina_panel, LOSA

VERDE = (56, 199, 97, 255)
ORO_TENUE = (115, 92, 41, 255)      # filo de la tableta bloqueada
LOSA_TENUE = (40, 35, 29, 255)      # losa bloqueada a alfa 0,75


def texto_izquierda(lz, texto, x, y, pt, ancho_max=137):
    """Nombre cerrado: alineado a la izquierda desde x, encogiendo
    solo si se pasa del ancho máximo (como el xScale del Swift)."""
    f = font(pt)
    ancho = lz.d.textlength(texto, font=f) / S
    if ancho > ancho_max:
        pt = pt * ancho_max / ancho
        f = font(pt)
    cx, cy = lz.xy(x, y)
    lz.d.text((cx + S, cy + S), texto, font=f, anchor="lm",
              fill=(0, 0, 0, 170))
    lz.d.text((cx, cy), texto, font=f, anchor="lm", fill=ORO)


def tableta(lz, x, y, numero=None, disponible=False,
            liberada=False):
    """Tableta de piedra 46x40 (mapShadowNode 0.8.3): sombra, losa
    marrón, filo interior de oro y filo exterior oro si abierta /
    oro tenue y alfa menor si bloqueada. Número 13 pt o candado
    15 en y=8; checks de 13 pt, hueco 1, en y=-11."""
    abierta = numero is not None
    x0, y0 = lz.xy(x - 23, y + 20)
    x1, y1 = lz.xy(x + 23, y - 20)
    lz.d.rounded_rectangle([x0, y0 + 3 * S, x1, y1 + 3 * S],
                           radius=12 * S, fill=(0, 0, 0, 140))
    if disponible:
        # Pulso sugerido: halo de oro alrededor de la disponible.
        lz.d.rounded_rectangle([x0 - 2 * S, y0 - 2 * S,
                                x1 + 2 * S, y1 + 2 * S],
                               radius=13 * S, outline=ORO_LUZ,
                               width=int(2.5 * S))
    filo = VERDE if liberada else (ORO if abierta else ORO_TENUE)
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
    if abierta:
        lz.texto(str(numero), x, y + 8, 13, color=TINTA,
                 serif=False, bold=False)
    else:
        candado(lz, x, y + 8, 15)
    checks3(lz, ["verde", "vacio", "vacio"] if liberada
            else ["vacio"] * 3, x, y - 11, lado=13, gap=1)


def mapa(idioma="en", boss_despierto=False):
    # MapLayout083: panel 510 (interior ±231), título y=208,
    # contador amarillo y=178, filas desde 164 (expandida 176,
    # cerradas 40, hueco 3, fondo -184), Back 160x40 en y=-208.
    # Progreso de la foto de William: 0/50, Juey expandido, nodo 1
    # disponible y el resto bloqueado. Con boss_despierto: 10/10,
    # tabletas liberadas, resplandor violeta tras el medallón y
    # botón RETAR AL JEFE (bossReady, sin texto nuevo).
    en = idioma == "en"
    lz = Lienzo("fondo-menu-noche")
    panel(lz, 510)
    lz.texto("ADVENTURE" if en else "AVENTURA", 0, 208, 28,
             color=ORO)
    cuenta = "10/50" if boss_despierto else "0/50"
    lz.texto(f"Shadows freed: {cuenta}" if en
             else f"Sombras liberadas: {cuenta}",
             0, 178, 15.5, color=ORO, serif=False)
    # Tramo expandido (centro y=76): medallón D=44 en (-84, +50),
    # nombre centrado en (42, +68), checks del boss 18 pt en
    # (42, +42), tabletas en columnas -98..98 y filas +8/-34,
    # línea del jefe en -72. Sin contador blanco ni badge.
    cy = 164 - 176 / 2
    if boss_despierto:
        # Resplandor violeta suave tras el medallón (círculo r=42,
        # alfa 0,30, blend aditivo en el Swift; aquí alfa normal
        # difuminada sobre el panel).
        from PIL import Image, ImageDraw, ImageFilter
        velo = Image.new("RGBA", lz.img.size, (0, 0, 0, 0))
        gx, gy = lz.xy(-84, cy + 50)
        ImageDraw.Draw(velo).ellipse(
            [gx - 42 * S, gy - 42 * S, gx + 42 * S, gy + 42 * S],
            fill=(168, 92, 255, 77))
        velo = velo.filter(ImageFilter.GaussianBlur(10 * S))
        lz.img.alpha_composite(velo)
        lz.d = ImageDraw.Draw(lz.img)
    marco(lz, "boss-mira-juey", 1, -84, cy + 50, 44)
    lz.texto("Tangled Juey" if en else "Juey Enredado",
             42, cy + 68, 16.5, color=ORO)
    checks3(lz, ["vacio"] * 3, 42, cy + 42, lado=18, gap=6)
    for i in range(10):
        fila, col = divmod(i, 5)
        x = (col - 2) * 49
        y = cy + 8 - fila * 42
        if boss_despierto:
            tableta(lz, x, y, numero=i + 1, liberada=True)
        elif i == 0:
            tableta(lz, x, y, numero=1, disponible=True)
        else:
            tableta(lz, x, y)
    if boss_despierto:
        boton(lz, "", 0, cy - 70, w=228, h=36, pt=16, activo=True)
        lz.texto("CHALLENGE THE BOSS ›" if en else "RETAR AL JEFE ›",
                 0, cy - 70, 16, color=CRISTAL)
    else:
        lz.texto("The boss opens at 10/10 shadows" if en
                 else "El jefe se reta con 10/10 sombras",
                 0, cy - 72, 13.5, color=TINTA, serif=False,
                 bold=False, wrap=248)
    # Tramos cerrados (40 de alto): medallón D=24 en x=-100 con
    # candado de 16 encima (bloqueados, alfa 0,55), nombre a la
    # izquierda desde x=-74 (máx. 137) y checks 16 pt en x=94.
    cerrados = [
        (2, "boss-mira-guaba",
         "Guabá of the Roots" if en else "Guabá de las Raíces"),
        (3, "boss-mira-culebron",
         "The Culebrón" if en else "El Culebrón"),
        (4, "boss-mira-mucaro", "Múcaro"),
        (5, "boss-mira-sapo", "Sapo Concho"),
    ]
    y = 164 - 176 - 3
    for nivel, img, nombre in cerrados:
        cyy = y - 20
        marco(lz, img, nivel, -100, cyy, 24, alpha=0.55)
        candado(lz, -100, cyy, 16)
        texto_izquierda(lz, nombre, -74, cyy, 15.5)
        checks3(lz, ["vacio"] * 3, 94, cyy, lado=16, gap=3)
        y -= 43
    boton(lz, "Back" if en else "Atrás", 0, -208, w=160, h=40, pt=17)
    isla(lz)
    return lz.img


def medallita(lz, kind, x, y):
    """Iconito de piedra del menú (makeMenuMedallion): círculo
    marrón radio 16, filo de oro y glifo dorado dibujado."""
    cx, cy = lz.xy(x, y)
    r = 16 * S
    lz.d.ellipse([cx - r, cy - r + 2 * S, cx + r, cy + r + 2 * S],
                 fill=(0, 0, 0, 140))
    lz.d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=LOSA,
                 outline=ORO, width=2 * S)
    ri = 13 * S
    lz.d.ellipse([cx - ri, cy - ri, cx + ri, cy + ri],
                 outline=(ORO[0], ORO[1], ORO[2], 97), width=S)

    def linea(x0, y0, x1, y1, ancho=2):
        ax, ay = lz.xy(x + x0, y + y0)
        bx, by = lz.xy(x + x1, y + y1)
        lz.d.line([ax, ay, bx, by], fill=ORO, width=int(ancho * S))

    def circulo(dx, dy, radio, lleno=True, ancho=1.8):
        gx, gy = lz.xy(x + dx, y + dy)
        rr = radio * S
        if lleno:
            lz.d.ellipse([gx - rr, gy - rr, gx + rr, gy + rr],
                         fill=ORO)
        else:
            lz.d.ellipse([gx - rr, gy - rr, gx + rr, gy + rr],
                         outline=ORO, width=int(ancho * S))

    if kind == "brujula":
        circulo(0, 0, 9, lleno=False)
        pts = [lz.xy(x, y + 7.5), lz.xy(x + 2.6, y),
               lz.xy(x, y - 7.5), lz.xy(x - 2.6, y)]
        lz.d.polygon(pts, fill=ORO)
        gx, gy = lz.xy(x, y)
        lz.d.ellipse([gx - 1.6 * S, gy - 1.6 * S,
                      gx + 1.6 * S, gy + 1.6 * S], fill=LOSA)
    elif kind == "pico":
        linea(-6, -8.5, 2.5, 2.5, ancho=3)
        # Hoja curva: arco aproximado por segmentos (quad del Swift).
        pts = []
        for i in range(17):
            t = i / 16
            qx = ((1 - t) ** 2 * -9.5 + 2 * (1 - t) * t * -1
                  + t ** 2 * 9.5)
            qy = ((1 - t) ** 2 * -1 + 2 * (1 - t) * t * 12
                  + t ** 2 * 5)
            pts.append(lz.xy(x + qx, y + qy))
        lz.d.line(pts, fill=ORO, width=3 * S, joint="curve")
    elif kind == "sol":
        circulo(0, 0, 4.5)
        for i in range(8):
            a = i * math.pi / 4
            linea(math.cos(a) * 7, math.sin(a) * 7,
                  math.cos(a) * 10.5, math.sin(a) * 10.5)
    elif kind == "huella":
        gx, gy = lz.xy(x, y - 3.5)
        lz.d.ellipse([gx - 5.5 * S, gy - 4.25 * S,
                      gx + 5.5 * S, gy + 4.25 * S], fill=ORO)
        for dx, dy in [(-7, 2.5), (-2.5, 5.5), (2.5, 5.5),
                       (7, 2.5)]:
            circulo(dx, dy, 2.2)
    elif kind == "engranaje":
        pts = []
        for i in range(32):
            a = i * math.pi / 16
            rr = 10 if i % 4 in (1, 2) else 7.6
            pts.append(lz.xy(x + math.cos(a) * rr,
                             y + math.sin(a) * rr))
        lz.d.polygon(pts, fill=ORO)
        gx, gy = lz.xy(x, y)
        lz.d.ellipse([gx - 3 * S, gy - 3 * S,
                      gx + 3 * S, gy + 3 * S], fill=LOSA)


def menu():
    # MainMenuLayout082 (sin título, 5 botones 248x54 en
    # 124/62/0/-62/-124) + iconitos 0.8.3 en x=-88 con la etiqueta
    # en x=+14. Récord ilustrativo en su hueco y=-178; candado del
    # Desafío Diario bloqueado a la derecha, como en la 0.8.2.
    lz = Lienzo("fondo-menu-noche")
    panel(lz, 460)
    items = [("AVENTURA", "brujula", True),
             ("MODO LIBRE", "pico", False),
             ("BESTIARIO", "huella", False),
             ("DESAFÍO DIARIO", "sol", False),
             ("AJUSTES", "engranaje", False)]
    for i, (t, kind, act) in enumerate(items):
        y = 124 - i * 62
        boton(lz, "", 0, y, h=54, pt=21, activo=act)
        medallita(lz, kind, -88, y)
        # Etiqueta en x=+14; la larga se encoge a 152 pt de ancho
        # para no montarse sobre la medallita ni el candado.
        f = font(21)
        ancho = lz.d.textlength(t, font=f) / S
        pt = 21 if ancho <= 152 else 21 * 152 / ancho
        lz.texto(t, 14, y, pt, color=ORO_LUZ)
        if t == "DESAFÍO DIARIO":
            candado(lz, 98, y, 20)
    lz.texto("Récord de la Mina: 12.340 pts", 0, -178, 14.5,
             color=TINTA, serif=False, bold=False, wrap=248)
    isla(lz)
    return lz.img


def ajustes():
    # SettingsLayout082 en English, con Back (0.8.3) como último
    # botón: título dentro y=173, 6 botones 248x48 paso 56.
    lz = Lienzo("fondo-menu-noche", dim=0.35)
    panel(lz, 510)
    lz.texto("SETTINGS", 0, 173, 32, color=ORO)
    items = ["Sound: Yes", "Vibration: Yes", "Sensitivity: Normal",
             "Language: English", "Delete everything", "Back"]
    for i, t in enumerate(items):
        boton(lz, t, 0, 112 - i * 56, h=48, pt=17)
    isla(lz)
    return lz.img


def splash():
    # SplashSol a mitad de pasada (progreso 0,5): UNA banda
    # inclinada -18° recortada al disco del sol (centro
    # 0,503/0,430 desde arriba, radio 0,178 del ancho), alfa pico
    # 0,55. 0.8.3: sin banda sobre el nombre; VANKONIG STUDIOS
    # queda quieto.
    from PIL import Image, ImageDraw, ImageFilter
    lz = Lienzo("splash-sol")
    sol_x = (0.503 - 0.5) * PW
    sol_y = (0.5 - 0.430) * PH
    radio = 0.178 * PW
    ancho_banda = 0.22 * PW
    alto = radio * 2 + 90
    im = Image.new("RGBA", (int(ancho_banda * S), int(alto * S)),
                   (0, 0, 0, 0))
    px = im.load()
    for ix in range(im.width):
        u = ix / max(1, im.width - 1)
        perfil = math.sin(math.pi * u) ** 1.5
        alfa = int(255 * 0.55 * perfil)
        for iy in range(0, im.height, 4):
            for dy in range(4):
                if iy + dy < im.height:
                    px[ix, iy + dy] = (255, 235, 173, alfa)
    im = im.rotate(18, resample=Image.BICUBIC, expand=True)
    luz = Image.new("RGBA", lz.img.size, (0, 0, 0, 0))
    bx, by = lz.xy(0, sol_y)
    luz.alpha_composite(im, (int(bx - im.width / 2),
                             int(by - im.height / 2)))
    mascara = Image.new("L", lz.img.size, 0)
    cx, cy = lz.xy(sol_x, sol_y)
    ImageDraw.Draw(mascara).ellipse(
        [cx - radio * S, cy - radio * S, cx + radio * S,
         cy + radio * S], fill=255)
    mascara = mascara.filter(ImageFilter.GaussianBlur(3 * S))
    luz.putalpha(Image.composite(
        luz.getchannel("A"), Image.new("L", lz.img.size, 0), mascara))
    lz.img.alpha_composite(luz)
    isla(lz)
    return lz.img


# --- §6: combate con medallones de piedra y marco de Caona ---------
# Colores HUDPalette / escena: tarjeta (38,32,28), hondo (20,17,15),
# oro HUD (206,164,92), oro luz (246,216,154), oro sombra (96,72,34);
# la piedra del disco/tableta es LOSA (53,47,38) y el oro de filo y
# glifo, ORO (255,209,89) con la letra en oro luz (titleColor).
PIEDRA_TARJETA = (38, 32, 28, 242)
PIEDRA_HONDO = (20, 17, 15, 247)
ORO_HUD = (206, 164, 92, 255)
ORO_LUZ_HUD = (246, 216, 154, 255)
ORO_SOMBRA = (96, 72, 34, 255)


def tarjeta_piedra(lz, x, y, w, h, radio=18, inset=False):
    """HUDCard: sombra, cuerpo piedra con filo de oro y filo
    interior tenue. inset = chip tallado (hondo, oro callado)."""
    x0, y0 = lz.xy(x - w / 2, y + h / 2)
    x1, y1 = lz.xy(x + w / 2, y - h / 2)
    lz.d.rounded_rectangle([x0, y0 + 3 * S, x1, y1 + 3 * S],
                           radius=radio * S, fill=(0, 0, 0, 107))
    lz.d.rounded_rectangle(
        [x0, y0, x1, y1], radius=radio * S,
        fill=PIEDRA_HONDO if inset else PIEDRA_TARJETA,
        outline=(ORO_HUD[0], ORO_HUD[1], ORO_HUD[2],
                 97 if inset else 217),
        width=int((1.2 if inset else 1.5) * S))
    ix0, iy0 = lz.xy(x - w / 2 + 2.5, y + h / 2 - 2.5)
    ix1, iy1 = lz.xy(x + w / 2 - 2.5, y - h / 2 + 2.5)
    lz.d.rounded_rectangle(
        [ix0, iy0, ix1, iy1], radius=max(4, radio - 3) * S,
        outline=(ORO_LUZ_HUD[0], ORO_LUZ_HUD[1], ORO_LUZ_HUD[2], 51),
        width=S)


def pildora(lz, x, y, w, h, frac, color, texto=None, pt=13,
            cuartos=False):
    """HUDPill simplificada: hueco hondo, relleno recortado a la
    fracción, filo de oro y texto centrado."""
    x0, y0 = lz.xy(x - w / 2, y + h / 2)
    x1, y1 = lz.xy(x + w / 2, y - h / 2)
    lz.d.rounded_rectangle([x0, y0, x1, y1], radius=h / 2 * S,
                           fill=(16, 13, 11, 255))
    if frac > 0:
        capa = Image.new("RGBA", lz.img.size, (0, 0, 0, 0))
        dc = ImageDraw.Draw(capa)
        dc.rounded_rectangle([x0, y0, x0 + (x1 - x0) * frac, y1],
                             radius=h / 2 * S, fill=color)
        mascara = Image.new("L", lz.img.size, 0)
        ImageDraw.Draw(mascara).rounded_rectangle(
            [x0, y0, x1, y1], radius=h / 2 * S, fill=255)
        capa.putalpha(Image.composite(
            capa.getchannel("A"),
            Image.new("L", lz.img.size, 0), mascara))
        lz.img.alpha_composite(capa)
        lz.d = ImageDraw.Draw(lz.img)
    lz.d.rounded_rectangle([x0, y0, x1, y1], radius=h / 2 * S,
                           outline=(ORO_HUD[0], ORO_HUD[1],
                                    ORO_HUD[2], 200), width=S)
    if cuartos:
        for q in (0.25, 0.5, 0.75):
            mx = x0 + (x1 - x0) * q
            lz.d.line([mx, y0 + 2 * S, mx, y1 - 2 * S],
                      fill=(255, 255, 255, 220), width=2 * S)
    if texto:
        lz.texto(texto, x, y, pt, color=TINTA, serif=False)


def rombo_oro(lz, x, y, diagonal):
    """Rombito de oro remachado: cuadrado girado, filo sombreado."""
    r = diagonal / 2
    pts = [lz.xy(x, y + r), lz.xy(x + r, y), lz.xy(x, y - r),
           lz.xy(x - r, y)]
    lz.d.polygon(pts, fill=ORO, outline=ORO_SOMBRA)


def medallon_piedra(lz, glifo, x, y):
    """makeCircleButton 0.8.3 (GameButtonStyle083): sombra, disco
    de piedra r=21 con filo de oro grueso (3), hueco hundido y
    anillo tallado r=17,5, rombitos de oro arriba/abajo (lado 6 a
    ±18,5) y glifo dorado de 21 pt."""
    cx, cy = lz.xy(x, y)
    r = 21 * S
    lz.d.ellipse([cx - r, cy - r + 3 * S, cx + r, cy + r + 3 * S],
                 fill=(0, 0, 0, 140))
    lz.d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=LOSA,
                 outline=ORO, width=3 * S)
    ri = 17.5 * S
    capa = Image.new("RGBA", lz.img.size, (0, 0, 0, 0))
    ImageDraw.Draw(capa).ellipse(
        [cx - ri, cy - ri, cx + ri, cy + ri],
        fill=(20, 17, 15, 140))
    lz.img.alpha_composite(capa)
    lz.d = ImageDraw.Draw(lz.img)
    lz.d.ellipse([cx - ri, cy - ri, cx + ri, cy + ri],
                 outline=(ORO[0], ORO[1], ORO[2], 115),
                 width=int(1.2 * S))
    for signo in (-1, 1):
        rombo_oro(lz, x, y + signo * 18.5, 6 * math.sqrt(2))
    lz.texto(glifo, x, y, 21, color=ORO_LUZ_HUD, serif=False)


def marco_caona(lz, x, y, lado, imagen="caona-normal"):
    """setCaonaPortraitSize 0.8.3 (CaonaFrame083): tableta arqueada
    de piedra (1,22x1,24 del portrait) DETRÁS del arte, que se
    pega encima sin tocar: sombra, arco con filo de oro, hueco y
    anillo tallados (0,54x), plinto abajo (0,92x0,12x en -0,56x),
    disco dorado en lo alto (0,06x en 0,55x) y rombitos laterales
    (diagonal 0,11x en ±0,55x)."""
    hw, hh = lado * 0.61, lado * 0.62
    arranque = hh - hw

    def arco(dy=0):
        pts = [lz.xy(x - hw, y - hh + dy),
               lz.xy(x - hw, y + arranque + dy)]
        for i in range(25):
            a = math.pi - i * math.pi / 24
            pts.append(lz.xy(x + hw * math.cos(a),
                             y + arranque + dy + hw * math.sin(a)))
        pts.append(lz.xy(x + hw, y - hh + dy))
        return pts

    lz.d.polygon(arco(dy=-2.5), fill=(0, 0, 0, 140))
    lz.d.polygon(arco(), fill=LOSA)
    lz.d.line(arco() + [arco()[0]], fill=ORO,
              width=max(2, int(0.045 * lado * S)), joint="curve")
    cx, cy = lz.xy(x, y)
    ri = 0.54 * lado * S
    capa = Image.new("RGBA", lz.img.size, (0, 0, 0, 0))
    ImageDraw.Draw(capa).ellipse(
        [cx - ri, cy - ri, cx + ri, cy + ri],
        fill=(20, 17, 15, 140))
    lz.img.alpha_composite(capa)
    lz.d = ImageDraw.Draw(lz.img)
    lz.d.ellipse([cx - ri, cy - ri, cx + ri, cy + ri],
                 outline=(ORO[0], ORO[1], ORO[2], 115),
                 width=max(2, int(0.025 * lado * S)))
    # Plinto tras el anillo: el anillo se mete detrás, no lo cruza.
    pw, ph = 0.92 * lado, 0.12 * lado
    px0, py0 = lz.xy(x - pw / 2, y - 0.56 * lado + ph / 2)
    px1, py1 = lz.xy(x + pw / 2, y - 0.56 * lado - ph / 2)
    lz.d.rounded_rectangle(
        [px0, py0, px1, py1], radius=ph * 0.35 * S,
        fill=(38, 32, 28, 255),
        outline=(ORO[0], ORO[1], ORO[2], 230),
        width=max(2, int(0.03 * lado * S)))
    # Disco dorado en lo alto del arco, borde sombreado, sin cara.
    dx, dy = lz.xy(x, y + 0.55 * lado)
    rd = 0.06 * lado * S
    lz.d.ellipse([dx - rd, dy - rd, dx + rd, dy + rd], fill=ORO,
                 outline=ORO_SOMBRA, width=max(2, int(0.018 * lado * S)))
    for signo in (-1, 1):
        rombo_oro(lz, x + signo * 0.55 * lado, y, 0.11 * lado)
    # El arte de Caona, encima y sin tocar (alfa en las esquinas).
    lz.paste(asset(imagen), x, y, lado, lado)


def chip_corazon(lz, x, y, w, h, stacked=False, carga=4, coste=6):
    """HeartChip: hueco tallado, corazón y cuentas de carga.
    Automático, no es botón (sin cambio en 0.8.3)."""
    tarjeta_piedra(lz, x, y, w, h, radio=13, inset=True)
    if stacked:
        lz.paste(asset("heart"), x, y + h / 2 - 19, 30, 30)
        paso, cy = 12.5, y - h / 2 + 13
        xs = [x - paso * (coste - 1) / 2 + paso * i
              for i in range(coste)]
    else:
        lado = min(32, h - 10)
        ix = x - w / 2 + 10 + lado / 2
        lz.paste(asset("heart"), ix, y, lado, lado)
        x0 = ix + lado / 2 + 8
        hueco = x + w / 2 - 8 - x0
        paso = min(12.5, hueco / (coste - 1))
        xs = [x0 + (hueco - paso * (coste - 1)) / 2 + paso * i
              for i in range(coste)]
        cy = y
    for i, cx_ in enumerate(xs):
        gx, gy = lz.xy(cx_, cy)
        r = 4.6 * S
        llena = i < carga
        lz.d.ellipse([gx - r, gy - r, gx + r, gy + r],
                     fill=(255, 199, 64, 255) if llena
                     else (0, 0, 0, 166),
                     outline=ORO_LUZ_HUD if llena else
                     (ORO_HUD[0], ORO_HUD[1], ORO_HUD[2], 115),
                     width=int(1.2 * S))


def chip_gravedad(lz, x, y, w, h, stacked=False, carga=6,
                  texto="×1.5"):
    """GravityChip: amatista, multiplicador y píldora de 3 tramos.
    Automático, no es botón (sin cambio en 0.8.3)."""
    tarjeta_piedra(lz, x, y, w, h, radio=13, inset=True)
    if stacked:
        lz.paste(asset("gem4"), x - 24, y + h / 2 - 18, 26, 26)
        lz.texto(texto, x + 14, y + h / 2 - 18, 19,
                 color=CRISTAL, serif=False)
        barra_x, barra_y, barra_w = x, y - h / 2 + 14, w - 18
    else:
        lado = min(30, h - 10)
        ix = x - w / 2 + 8 + lado / 2
        lz.paste(asset("gem4"), ix, y, lado, lado)
        x0, x1 = ix + lado / 2 + 7, x + w / 2 - 9
        lz.texto(texto, (x0 + x1) / 2, y + 10, 17,
                 color=CRISTAL, serif=False)
        barra_x, barra_y, barra_w = (x0 + x1) / 2, y - 11, x1 - x0
    pildora(lz, barra_x, barra_y, barra_w, 12, carga / 9,
            (168, 107, 242, 255))
    for i in (1, 2):
        mx = barra_x - (barra_w - 4) / 2 + (barra_w - 4) * i / 3
        ax, ay = lz.xy(mx, barra_y + 6)
        bx, by = lz.xy(mx, barra_y - 6)
        lz.d.line([ax, ay, bx, by],
                  fill=(ORO_LUZ_HUD[0], ORO_LUZ_HUD[1],
                        ORO_LUZ_HUD[2], 191), width=int(1.6 * S))


def tablero(lz, cols, filas, cell=59):
    """Panel del tablero (cols/filas x celda + 28) con gemas
    reales; el marco de piedra del arte se sugiere con el filo."""
    pw, ph = cols * cell + 28, filas * cell + 28
    x0, y0 = lz.xy(-pw / 2, ph / 2)
    x1, y1 = lz.xy(pw / 2, -ph / 2)
    lz.d.rounded_rectangle([x0, y0, x1, y1], radius=18 * S,
                           fill=(20, 17, 15, 190),
                           outline=(ORO_HUD[0], ORO_HUD[1],
                                    ORO_HUD[2], 160), width=2 * S)
    for fila in range(filas):
        for col in range(cols):
            gx = (col - (cols - 1) / 2) * cell
            gy = ((filas - 1) / 2 - fila) * cell
            tipo = (col * 3 + fila * 7) % 5
            lz.paste(asset(f"gem{tipo}"), gx, gy,
                     cell * 0.96, cell * 0.96)


def corazones(lz, centro_x, y, ancho, size, por_fila, llenos=8):
    """layoutHeartsRow: paso min(size+1, ancho/porFila)."""
    paso = min(size + 1, ancho / por_fila)
    total = paso * (por_fila - 1)
    for i in range(10):
        fila, col = divmod(i, por_fila)
        lz.paste(asset("corazon-rojo" if i < llenos
                       else "corazon-rojo-vacio"),
                 centro_x - total / 2 + col * paso,
                 y - fila * (size + 2), size, size)


def escudo_texto(lz, x, y, texto="2/5", pt=13):
    """El contador 🛡 n/5 con el escudito dibujado (DejaVu no trae
    el emoji; en el iPhone sí)."""
    ancho = lz.d.textlength(texto, font=font(pt, serif=False)) / S
    ex = x - ancho / 2 - 9
    pts = [lz.xy(ex, y + 7), lz.xy(ex + 6, y + 4.5),
           lz.xy(ex + 6, y - 1), lz.xy(ex, y - 7.5),
           lz.xy(ex - 6, y - 1), lz.xy(ex - 6, y + 4.5)]
    lz.d.polygon(pts, fill=(51, 140, 230, 255), outline=ORO_LUZ_HUD)
    lz.texto(texto, x + 7, y, pt, color=TINTA, serif=False)


def combate():
    """Combate vertical 390x844, coordenadas de
    placeCombatVertical (celda 59, panel 382x500, insets isla
    59/34): tarjeta enemiga cy=308,5 h=103, jugador cy=-321 h=104,
    filas -293/-346. Orden z como el juego: medallones (z0) bajo
    tarjetas/chips (combatNode z1) y Caona con su marco encima
    (caonaWrap z2): el arco asoma 3 pt sobre la tarjeta sin llegar
    al tablero (7 pt de aire)."""
    lz = Lienzo("bg_n2")
    tablero(lz, 6, 8)
    # Enemigo: marco guabá (retrato 83, D=59,8), anillo, columna.
    tarjeta_piedra(lz, 0, 308.5, 374, 103)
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
    # Jugador: tarjeta, medallones, chips, corazones, escudo y
    # Caona con marco (44) encima de todo, como en el juego.
    tarjeta_piedra(lz, 0, -321, 374, 104)
    medallon_piedra(lz, "❚❚", 154, -293)
    medallon_piedra(lz, "↺", -154, -346)
    medallon_piedra(lz, "↻", 154, -346)
    chip_corazon(lz, -65, -346, 124, 44)
    chip_gravedad(lz, 65, -346, 124, 44)
    corazones(lz, -43, -293, 164, 16, 10)
    pildora(lz, 86, -293, 78, 24, 0.4, (51, 140, 230, 255))
    escudo_texto(lz, 86, -293)
    marco_caona(lz, -153, -293, 44)
    isla(lz)
    return lz.img


class LienzoAncho:
    """Coordenadas del jugador de lado (844x390), misma interfaz
    que Lienzo para reutilizar las piezas de arriba."""

    def __init__(self, bg):
        self.W, self.H = 844, 390
        self.img = Image.new("RGBA", (self.W * S, self.H * S),
                             (12, 20, 16, 255))
        im = asset(bg)
        esc = max(self.W * S / im.width, self.H * S / im.height)
        im = im.resize((int(im.width * esc), int(im.height * esc)),
                       Image.LANCZOS)
        self.img.paste(im, ((self.W * S - im.width) // 2,
                            (self.H * S - im.height) // 2))
        self.d = ImageDraw.Draw(self.img)

    def xy(self, x, y):
        return ((self.W / 2 + x) * S, (self.H / 2 - y) * S)

    def paste(self, im, x, y, w, h):
        im = im.resize((max(1, int(w * S)), max(1, int(h * S))),
                       Image.LANCZOS)
        cx, cy = self.xy(x, y)
        self.img.alpha_composite(im, (int(cx - im.width / 2),
                                      int(cy - im.height / 2)))
        self.d = ImageDraw.Draw(self.img)

    def texto(self, t, x, y, pt, color=ORO_LUZ, serif=True,
              bold=True, wrap=0):
        f = font(pt, serif, bold)
        cx, cy = self.xy(x, y)
        self.d.text((cx + S, cy + S), t, font=f, anchor="mm",
                    fill=(0, 0, 0, 170))
        self.d.text((cx, cy), t, font=f, anchor="mm", fill=color)


def combate_lateral(espejo=False):
    """Combate de lado, coordenadas de placeCombatLateral (panel
    500, tarjetas h=340: enemiga 103 en x=-308,5, jugador 128 en
    x=321; espejo = la otra gravedad lateral). Caona 56 con marco
    entre escudo y chips; medallones ↺/↻ abajo, su parte alta se
    mete tras el chip de gravedad como en el juego (z0 < z1)."""
    lz = LienzoAncho("bg_n2")
    tablero(lz, 8, 6)
    signo = -1 if espejo else 1
    ex, px = -signo * 308.5, signo * 321
    tarjeta_piedra(lz, ex, 0, 103, 340)
    tarjeta_piedra(lz, px, 0, 128, 340)
    # Medallones primero (z0): pausa arriba, giros abajo.
    medallon_piedra(lz, "❚❚", px, 138)
    medallon_piedra(lz, "↺", px - 25, -136)
    medallon_piedra(lz, "↻", px + 25, -136)
    # Enemigo: marco guabá (retrato 79, D=56,9), nombre, barras.
    marco(lz, "enemy2", 2, ex, 110.5, 79 * 0.72)
    x0, y0 = lz.xy(ex - 43.5, 110.5 + 43.5)
    x1, y1 = lz.xy(ex + 43.5, 110.5 - 43.5)
    lz.d.arc([x0, y0, x1, y1], start=-90, end=120,
             fill=(255, 158, 51, 255), width=3 * S)
    lz.texto("Guabá de", ex, 49, 16)
    lz.texto("las Raíces", ex, 29, 16)
    pildora(lz, ex, 3, 85, 24, 0.45, (217, 56, 51, 255),
            texto="450/1000", pt=11.5, cuartos=True)
    lz.texto("PARTIDO", ex, -23, 11, color=CRISTAL, serif=False)
    lz.texto("Ataca en 4 s", ex, -57, 12.5, color=TINTA,
             serif=False, bold=False)
    lz.texto("LÍNEA", ex, -118, 10.5, color=TINTA, serif=False)
    pildora(lz, ex, -140, 83, 12, 0.6, (255, 199, 64, 255))
    # Jugador: corazones 2x5, escudo, chips apilados y Caona con
    # marco (56) encima (z2), como en el juego.
    corazones(lz, px, 94, 110, 17, 5)
    pildora(lz, px, 44, 110, 22, 0.4, (51, 140, 230, 255))
    escudo_texto(lz, px, 44, pt=12.5)
    chip_corazon(lz, px, -56, 112, 48, stacked=True)
    chip_gravedad(lz, px, -108, 112, 48, stacked=True)
    marco_caona(lz, px, 0, 56)
    return lz.img


def lamina_combate(img):
    """4 gravedades del combate: abajo/arriba giran el HUD entero;
    izquierda/derecha son el layout lateral de verdad, girado para
    la lámina (patrón de preview_080)."""
    mini = img.resize((PW, PH), Image.LANCZOS)
    piezas = [mini, mini.rotate(180, resample=Image.BICUBIC),
              combate_lateral(False).resize((844, 390),
                                            Image.LANCZOS)
              .rotate(90, expand=True, resample=Image.BICUBIC)
              .resize((PW, PH), Image.LANCZOS),
              combate_lateral(True).resize((844, 390),
                                           Image.LANCZOS)
              .rotate(-90, expand=True, resample=Image.BICUBIC)
              .resize((PW, PH), Image.LANCZOS)]
    hoja = Image.new("RGBA", (PW * 4 + 30, PH + 40), (16, 14, 26, 255))
    d = ImageDraw.Draw(hoja)
    f = font(11, serif=False)
    for i, (pieza, et) in enumerate(zip(
            piezas, ["abajo", "arriba", "izquierda", "derecha"])):
        x = 6 + i * (PW + 6)
        hoja.alpha_composite(pieza.convert("RGBA"), (x, 34))
        d.text((x + PW / 2, 16), f"gravedad {et}", font=f,
               anchor="mm", fill=TINTA)
    return hoja


if __name__ == "__main__":
    # Mapa y splash van derechos del aparato siempre (zRotation 0);
    # Ajustes gira con el jugador solo hacia arriba (de lado, el
    # panel va derecho: lámina [0, 180, 0, 0] de preview_082).
    pantallas = [("mapa", mapa("en"), False),
                 ("mapa-es", mapa("es"), False),
                 ("mapa-boss", mapa("es", boss_despierto=True), False),
                 ("menu", menu(), False),
                 ("ajustes", ajustes(), True),
                 ("splash", splash(), False),
                 # Combate (§6): el HUD gira con el jugador y de lado
                 # es otro layout (tarjetas laterales), no un giro.
                 ("combate", combate(), "combate")]
    for nombre, img, gira_panel in pantallas:
        img.convert("RGB").save(ROOT / f"preview-083-{nombre}.png")
        hoja = (lamina_combate(img) if gira_panel == "combate"
                else lamina_panel(img) if gira_panel
                else lamina_gravedades(img, False))
        hoja.convert("RGB").save(
            ROOT / f"preview-083-{nombre}-gravedades.png")
        print(f"preview-083-{nombre}.png + lámina de 4 gravedades "
              f"(maqueta, no captura)")
