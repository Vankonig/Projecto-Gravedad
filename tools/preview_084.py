#!/usr/bin/env python3
"""Borikén 0.8.4 — maquetas (NO capturas) del feedback.

    python3 tools/preview_084.py

Genera preview-084-{menu,mapa,mapa-es,mapa-boss,combate}.png +
lámina de 4 gravedades de cada una. Son MAQUETAS dibujadas con
PIL que espejan las coordenadas del Swift (MenuShadow084 /
MainMenuLayout084 / MapLayout084), no capturas del juego: la
fuente monumental se aproxima con DejaVu Serif Bold (en el
iPhone es Georgia-Bold) y el pulso de la tableta disponible se
sugiere con un filo más encendido.

0.8.4: FUERA toda sombra/placa negra detrás del panel y de los
botones — sin rectángulo oscuro tras el panel, sin franjas
negras tras los botones ni tras Back, y en combate sin la
sombra desplazada de tarjetas, medallones de piedra ni marco
de Caona. Menú principal SIN iconitos y SIN candado: 5 botones
de piedra 248x54 con el texto centrado (y=124/62/0/-62/-124),
Desafío Diario bloqueado más oscuro (alfa 0,55) y récord de la
Mina en y=-178 si existe; sin título Borikén. Mapa Adventure
de verdad centrado dentro del recuadro (panel contenido 510,
marco interior ±231 vertical x ±124 horizontal) y SIN textos
de sombras: ni «Shadows freed: 0/50» ni «The boss opens at
10/10 shadows». Título y=210 a 28 pt; filas desde y=184
(expandida 184, cerradas 40, hueco 3, fondo -172); Back/Atrás
160x40 en y=-202. La lámina mapa-boss enseña el tramo a 10/10
con el boss despierto: resplandor violeta tras el medallón,
tabletas liberadas con filo verde y botón RETAR AL JEFE
228x32 centrado en y=-76 relativo al centro de la fila.
"""
import math
import pathlib
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from preview_080 import (Lienzo, asset, checks3, font, isla,
                         lamina_gravedades, marco, nueve, panel,
                         PW, PH, S, CRISTAL, ORO, ORO_LUZ, TINTA,
                         ROOT)
from preview_082 import candado, LOSA
import preview_083 as p083
from preview_083 import (VERDE, ORO_TENUE, LOSA_TENUE,
                         PIEDRA_TARJETA, PIEDRA_HONDO, ORO_HUD,
                         ORO_LUZ_HUD, ORO_SOMBRA, rombo_oro)


def texto_max(lz, texto, x, y, pt, ancho_max, color=ORO):
    """Texto CENTRADO en x, encogiendo solo si se pasa del ancho
    máximo (como el xScale del Swift)."""
    f = font(pt)
    ancho = lz.d.textlength(texto, font=f) / S
    if ancho > ancho_max:
        pt = pt * ancho_max / ancho
    lz.texto(texto, x, y, pt, color=color)


def boton084(lz, texto, x, y, w=248, h=54, pt=21, activo=False,
             alfa=1.0, color=ORO_LUZ):
    """Botón de piedra 0.8.4: SOLO la textura boton-piedra (9-slice)
    y la etiqueta centrada. Sin losa dibujada y sin ninguna
    sombra/franja negra detrás. Con alfa < 1 (Desafío Diario
    bloqueado, 0,55) textura y etiqueta se componen en una capa
    y se oscurecen juntas, como el nodo entero en el Swift."""
    im = asset("boton-piedra-activo" if activo else "boton-piedra")
    im = im.resize((260 * S, 52 * S), Image.LANCZOS)
    im = nueve(im, w, h, 44, 12.5)
    # Auto-ajuste horizontal como makeButton (ancho útil w-70).
    f = font(pt)
    ancho = lz.d.textlength(texto, font=f) / S
    if ancho > w - 70:
        pt = pt * (w - 70) / ancho
        f = font(pt)
    if alfa >= 1.0:
        lz.paste(im, x, y, w, h)
        lz.texto(texto, x, y, pt, color=color)
        return
    capa = Image.new("RGBA", lz.img.size, (0, 0, 0, 0))
    cx, cy = lz.xy(x, y)
    capa.alpha_composite(im, (int(cx - im.width / 2),
                              int(cy - im.height / 2)))
    dc = ImageDraw.Draw(capa)
    dc.text((cx + S, cy + S), texto, font=f, anchor="mm",
            fill=(0, 0, 0, 170))
    dc.text((cx, cy), texto, font=f, anchor="mm", fill=color)
    capa.putalpha(capa.getchannel("A").point(
        lambda a: int(a * alfa)))
    lz.img.alpha_composite(capa)
    lz.d = ImageDraw.Draw(lz.img)


def tableta084(lz, x, y, numero=None, disponible=False,
               liberada=False):
    """Tableta de piedra 46x40 SIN la sombra negra desplazada de
    la 0.8.3: losa marrón, filo interior de oro y filo exterior
    oro si abierta / oro tenue si bloqueada / verde si liberada.
    Número 13 pt o candado 15 en y=8; checks de 13 pt, hueco 1,
    en y=-11 (relativo al centro de la tableta)."""
    abierta = numero is not None
    x0, y0 = lz.xy(x - 23, y + 20)
    x1, y1 = lz.xy(x + 23, y - 20)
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
    # MapLayout084: panel contenido 510 (marco interior ±231
    # vertical x ±124 horizontal), título x=0 y=210 a 28 pt, SIN
    # contador de sombras y SIN texto de boss-opens. Filas desde
    # y=184: expandida 184 (centro y=92), 4 cerradas de 40 con
    # hueco 3 (fondo -172), Back/Atrás 160x40 en x=0 y=-202.
    # Progreso de la foto de William: Juey expandido, nodo 1
    # disponible y el resto bloqueado. Con boss_despierto: 10/10,
    # tabletas liberadas, resplandor violeta tras el medallón y
    # botón RETAR AL JEFE 228x32 en y=-76 relativo.
    en = idioma == "en"
    lz = Lienzo("fondo-menu-noche")
    panel(lz, 510)
    lz.texto("ADVENTURE" if en else "AVENTURA", 0, 210, 28,
             color=ORO)
    # Tramo expandido (centro cy=92, relativo ±92): marco 61x54
    # (retrato D=36) en (-81, +62), nombre centrado en (36,5,
    # +74) a 16,5 pt con ancho máx. 150, checks del boss 18 pt
    # hueco 6 en (36,5, +48), tabletas 46x40 en columnas
    # -98/-49/0/49/98 y filas +6/-38. Abajo, solo RETAR si el
    # boss despertó; si no, nada (fuera el texto de espera).
    cy = 184 - 184 / 2
    if boss_despierto:
        # Resplandor violeta suave tras el medallón (círculo r=42,
        # alfa 0,30, blend aditivo en el Swift; aquí alfa normal
        # difuminada sobre el panel).
        from PIL import ImageFilter
        velo = Image.new("RGBA", lz.img.size, (0, 0, 0, 0))
        gx, gy = lz.xy(-81, cy + 62)
        ImageDraw.Draw(velo).ellipse(
            [gx - 42 * S, gy - 42 * S, gx + 42 * S, gy + 42 * S],
            fill=(168, 92, 255, 77))
        velo = velo.filter(ImageFilter.GaussianBlur(10 * S))
        lz.img.alpha_composite(velo)
        lz.d = ImageDraw.Draw(lz.img)
    marco(lz, "boss-mira-juey", 1, -81, cy + 62, 36)
    texto_max(lz, "Tangled Juey" if en else "Juey Enredado",
              36.5, cy + 74, 16.5, 150)
    checks3(lz, ["vacio"] * 3, 36.5, cy + 48, lado=18, gap=6)
    for i in range(10):
        fila, col = divmod(i, 5)
        x = (-98, -49, 0, 49, 98)[col]
        y = cy + (6 if fila == 0 else -38)
        if boss_despierto:
            tableta084(lz, x, y, numero=i + 1, liberada=True)
        elif i == 0:
            tableta084(lz, x, y, numero=1, disponible=True)
        else:
            tableta084(lz, x, y)
    if boss_despierto:
        boton084(lz, "CHALLENGE THE BOSS ›" if en
                 else "RETAR AL JEFE ›",
                 0, cy - 76, w=228, h=32, pt=16, activo=True,
                 color=CRISTAL)
    # Tramos cerrados (40 de alto): marco 41x36 (retrato D=24) en
    # x=-101 con candado de 16 encima (bloqueados, alfa 0,55),
    # nombre CENTRADO en x=-5,5 (máx. 130) a 15,5 pt y checks
    # 16 pt hueco 3 en x=94,5. Grupo -121,5..121,5, centrado.
    cerrados = [
        (2, "boss-mira-guaba",
         "Guabá of the Roots" if en else "Guabá de las Raíces"),
        (3, "boss-mira-culebron",
         "The Culebrón" if en else "El Culebrón"),
        (4, "boss-mira-mucaro", "Múcaro"),
        (5, "boss-mira-sapo", "Sapo Concho"),
    ]
    y = 184 - 184 - 3
    for nivel, img, nombre in cerrados:
        cyy = y - 20
        marco(lz, img, nivel, -101, cyy, 24, alpha=0.55)
        candado(lz, -101, cyy, 16)
        texto_max(lz, nombre, -5.5, cyy, 15.5, 130)
        checks3(lz, ["vacio"] * 3, 94.5, cyy, lado=16, gap=3)
        y -= 43
    boton084(lz, "Back" if en else "Atrás", 0, -202,
             w=160, h=40, pt=17)
    isla(lz)
    return lz.img


def menu():
    # MainMenuLayout084 sobre el bloque 082: sin título, 5
    # botones de piedra 248x54 a 21 pt en 124/62/0/-62/-124 con
    # el texto CENTRADO, SIN iconitos y SIN candado. Desafío
    # Diario bloqueado más oscuro (alfa 0,55). Récord ilustrativo
    # de la Mina en y=-178 sin mover los botones.
    lz = Lienzo("fondo-menu-noche")
    panel(lz, 460)
    items = [("AVENTURA", True, 1.0),
             ("MODO LIBRE", False, 1.0),
             ("BESTIARIO", False, 1.0),
             ("DESAFÍO DIARIO", False, 0.55),
             ("AJUSTES", False, 1.0)]
    for i, (t, act, alfa) in enumerate(items):
        boton084(lz, t, 0, 124 - i * 62, w=248, h=54, pt=21,
                 activo=act, alfa=alfa)
    lz.texto("Récord de la Mina: 12.340 pts", 0, -178, 14.5,
             color=TINTA, serif=False, bold=False, wrap=248)
    isla(lz)
    return lz.img


# --- Combate: piezas de piedra 0.8.3 SIN su sombra negra -----------
# Se reutiliza el combate entero de preview_083 (tablero, chips,
# corazones, layout lateral y lámina) sustituyendo solo las tres
# piezas que dibujaban la sombra/placa negra desplazada: tarjeta,
# medallón y marco de Caona. Los chips llaman a tarjeta_piedra
# del módulo 083, así que la sustitución también los limpia.

def tarjeta084(lz, x, y, w, h, radio=18, inset=False):
    """HUDCard sin sombra: cuerpo piedra con filo de oro y filo
    interior tenue. inset = chip tallado (hondo, oro callado)."""
    x0, y0 = lz.xy(x - w / 2, y + h / 2)
    x1, y1 = lz.xy(x + w / 2, y - h / 2)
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


def medallon084(lz, glifo, x, y):
    """Medallón de piedra del juego (↺/❚❚/↻) sin sombra: disco
    r=21 con filo de oro grueso (3), hueco hundido y anillo
    tallado r=17,5, rombitos de oro arriba/abajo y glifo dorado
    de 21 pt."""
    cx, cy = lz.xy(x, y)
    r = 21 * S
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


def marco_caona084(lz, x, y, lado, imagen="caona-normal"):
    """Marco de Caona sin sombra: tableta arqueada de piedra
    (1,22x1,24 del portrait) DETRÁS del arte, que se pega encima
    sin tocar: arco con filo de oro, hueco y anillo tallados
    (0,54x), plinto abajo (0,92x0,12x en -0,56x), disco dorado
    en lo alto (0,06x en 0,55x) y rombitos laterales."""
    hw, hh = lado * 0.61, lado * 0.62
    arranque = hh - hw

    def arco():
        pts = [lz.xy(x - hw, y - hh), lz.xy(x - hw, y + arranque)]
        for i in range(25):
            a = math.pi - i * math.pi / 24
            pts.append(lz.xy(x + hw * math.cos(a),
                             y + arranque + hw * math.sin(a)))
        pts.append(lz.xy(x + hw, y - hh))
        return pts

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
                 outline=ORO_SOMBRA,
                 width=max(2, int(0.018 * lado * S)))
    for signo in (-1, 1):
        rombo_oro(lz, x + signo * 0.55 * lado, y, 0.11 * lado)
    # El arte de Caona, encima y sin tocar (alfa en las esquinas).
    lz.paste(asset(imagen), x, y, lado, lado)


p083.tarjeta_piedra = tarjeta084
p083.medallon_piedra = medallon084
p083.marco_caona = marco_caona084


def combate():
    """Combate 0.8.3 (medallones de piedra + marco de Caona) con
    las piezas sin sombra de arriba: botones de juego en piedra
    y ninguna placa negra detrás."""
    return p083.combate()


if __name__ == "__main__":
    # Menú y mapa van derechos del aparato siempre (zRotation 0);
    # el combate gira con el jugador y de lado es otro layout
    # (tarjetas laterales), no un giro (patrón de preview_083).
    pantallas = [("menu", menu(), False),
                 ("mapa", mapa("en"), False),
                 ("mapa-es", mapa("es"), False),
                 ("mapa-boss", mapa("es", boss_despierto=True),
                  False),
                 ("combate", combate(), "combate")]
    for nombre, img, gira_panel in pantallas:
        img.convert("RGB").save(ROOT / f"preview-084-{nombre}.png")
        hoja = (p083.lamina_combate(img) if gira_panel == "combate"
                else lamina_gravedades(img, False))
        hoja.convert("RGB").save(
            ROOT / f"preview-084-{nombre}-gravedades.png")
        print(f"preview-084-{nombre}.png + lámina de 4 gravedades "
              f"(maqueta, no captura)")
