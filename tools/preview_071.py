#!/usr/bin/env python3
"""Borikén 0.7.1 (hotfix) — maquetas de menús CONTENIDOS, 390x844.

    python3 tools/preview_071.py

Espeja el Swift de GameSceneMenus.swift tras el hotfix: el panel
gigante a pantalla completa de la 0.7.0 se encogió a un panel de
piedra centrado de máximo 85% del ancho y 70% del alto del jugador
(MenuStyle.panelWidthFraction / panelHeightFraction), con la escena
visible alrededor por los cuatro lados. La página de inicio/intro no
lleva panel ni fila de fragmentos (William, captura de la 0.7.0).

La verificación numérica de tamaños corre al final: ningún panel pasa
de 85% x 70% en 390x844, y en lateral (el overlay gira con la
gravedad) las fracciones del jugador son las mismas; en píxeles del
aparato el panel ocupa 70% del ancho físico y 85% del alto físico,
con escena visible por los cuatro lados igual.

Maquetas PIL, no capturas reales. Si algo se solapa aquí, se arregla
en el Swift, no en la maqueta. Los PNG salen en la raíz del proyecto
y NO se suben a GitHub. Estados enseñados:

  inicio: arte completo sin panel, sin fragmentos, PRESS START.
  menu:   Caona + 4 botones + tarjeta del Desafío Diario, panel 520.
  mapa:   tramo 1 expandido con el nodo 1 desbloqueado y brillando
          (maqueta visual; el desbloqueo real es de otro frente),
          2-10 con candado, tramos 2-5 cerrados, panel 590.
  pausa / victoria / derrota / dificultad / bestiario / ajustes /
  intro de nivel: panel contenido sobre la escena oscurecida.
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import preview_040
import preview_060
import preview_070
from preview_040 import (Lienzo, Pincel, HONDO, ORO, ORO_LUZ, TINTA,
                         CRISTAL, S)
from preview_060 import candado
from preview_070 import (asset, boton2, check, checks_row, medallon,
                         isla, isla_lado, girar, PIEDRA_PANEL)

ROOT = Path(__file__).parent.parent
OUT = ROOT
PW, PH = 390, 844
TOP, BOT = preview_070.TOP, preview_070.BOT

# Techo contenido (MenuStyle): 85% ancho, 70% alto, ancho topado en 336.
PANEL_W = min(PW * 0.85, 336)
PANEL_MAX_H = PH * 0.70
# Alto pedido por cada pantalla (makeContainedMenu(panelHeight:)).
PANELES = {
    "menu": 520, "mapa": 590, "bestiario": 590, "dificultad": 500,
    "ajustes": 470, "intro-nivel": 560, "pausa": 480, "mina": 340,
    "victoria": 540, "derrota": 470,
}


def panel_contenido(lz, alto, dim=0.0):
    """Panel de piedra centrado y contenido + dim opcional sobre la
    escena (que se sigue viendo alrededor). Devuelve (pw, ph)."""
    pw = PANEL_W
    ph = max(120, min(alto, PANEL_MAX_H))
    if dim > 0:
        velo = Image.new("RGBA", lz.img.size, (0, 0, 0, int(dim * 255)))
        lz.img.alpha_composite(velo)
        lz.d = Pincel(lz)
    lz.d.rounded_rectangle(lz.rect(0, -5, pw, ph), radius=22 * S,
                           fill=(0, 0, 0, 140))
    lz.d.rounded_rectangle(lz.rect(0, 0, pw, ph), radius=22 * S,
                           fill=PIEDRA_PANEL, outline=ORO,
                           width=int(3.5 * S))
    lz.d.rounded_rectangle(lz.rect(0, 0, pw - 10, ph - 10), radius=18 * S,
                           outline=(246, 216, 154, 26), width=S)
    return pw, ph


def fragmentos071(lz, cx, cy, n, size=24):
    """Fila de 5 fragmentos como en el Swift: paso size+10."""
    for i in range(5):
        im = asset("fragmento-corazon").copy()
        if i >= n:
            im.putalpha(im.getchannel("A").point(lambda a: int(a * 0.22)))
        lz.paste(im, cx + (i - 2) * (size + 10), cy, size, size * 247 / 221)


def sombra_nodo071(lz, cx, cy, n, abierto, disponible=False):
    """Nodo sombra r=18 (0.7.1) + número/candado + 3 checks."""
    r = 18
    lz.d.ellipse(lz.rect(cx, cy, r * 2, r * 2),
                 fill=(18, 15, 36, 230),
                 outline=TINTA if abierto else (120, 110, 100, 255),
                 width=int(2.5 * S if abierto else 1.5 * S))
    if abierto:
        lz.texto(str(n), cx, cy + 7, 12, color=TINTA, bold=False)
    else:
        candado(lz, cx, cy + 3)
    checks_row(lz, cx, cy - 8, ("vacio",) * 3, lado=11, gap=2)
    if disponible:  # pulso del nodo disponible: anillo de brillo
        lz.d.ellipse(lz.rect(cx, cy, (r + 5) * 2, (r + 5) * 2),
                     outline=(246, 216, 154, 200), width=int(2 * S))


# ----------------------------------------------------------------------
# 1. Página de inicio: SIN panel, SIN fragmentos
# ----------------------------------------------------------------------
def inicio():
    lz = Lienzo(PW, PH, "intro-0.6")
    lz.paste(asset("titulo-boriken"), 0, TOP - 150, 330, 330 * 490 / 1245)
    lz.texto("0.7.1 · 5 niveles · Vankonig Studios", 0,
             TOP - 150 - 65 - 26, 14, color=ORO_LUZ, bold=False)
    boton2(lz, 0, -70, "PRESS START", w=248, h=58, pt=25)
    lz.paste(asset("kuku"), -PW / 2 + 62, -BOT + 92, 66, 66 * 805 / 969)
    lz.paste(asset("quebrantador-sombra"), PW / 2 - 54, -BOT + 92, 52, 77)
    return lz.img


# ----------------------------------------------------------------------
# 2. Menú principal contenido
# ----------------------------------------------------------------------
def menu():
    lz = Lienzo(PW, PH, "fondo-menu-noche")
    panel_contenido(lz, PANELES["menu"], dim=0.0)
    lz.paste(asset("caona-retrato"), -105, 194, 80, 80)
    lz.texto("CAONA", 28, 220, 24, color=ORO)
    lz.texto("La que cose el corazón", 28, 192, 14,
             color=(245, 237, 219, 217), bold=False)
    fragmentos071(lz, 28, 162, 0, size=24)
    for i, txt in enumerate(("AVENTURA", "MODO LIBRE", "BESTIARIO", "AJUSTES")):
        boton2(lz, 0, 100 - i * 56, txt, w=260, h=50, pt=19)
    lz.d.rounded_rectangle(lz.rect(0, -140, 292, 72), radius=16 * S,
                           fill=HONDO, outline=ORO, width=int(2 * S))
    lz.texto("DESAFÍO DIARIO", 0, -140 + 16, 19, color=ORO)
    lz.texto("La sombra ataca más despacio hoy · Nodo 49 · bloqueado", 0,
             -140 - 14, 13, color=(245, 237, 219, 217), bold=False,
             ancho=268)
    lz.texto("Vira el teléfono: la gravedad obedece", 0, -216, 14,
             color=(245, 237, 219, 204), bold=False)
    lz.paste(asset("kuku"), -PW / 2 + 52, -PH / 2 + 76, 56, 56 * 805 / 969)
    return lz.img


# ----------------------------------------------------------------------
# 3. Mapa contenido: nodo 1 desbloqueado y brillando
# ----------------------------------------------------------------------
def mapa():
    lz = Lienzo(PW, PH, "fondo-menu-noche")
    panel_contenido(lz, PANELES["mapa"], dim=0.0)
    boton2(lz, -118, 252, "‹ Título", w=84, h=34, pt=14)
    lz.texto("AVENTURA", 34, 252, 28, color=ORO)
    lz.texto("Sombras liberadas: 0/50", 0, 220, 15, color=ORO)
    fragmentos071(lz, 0, 194, 0, size=20)
    nombres = ["Juey Enredado", "Guabá de las Raíces", "El Culebrón",
               "Múcaro", "Sapo Concho"]
    miras = ["boss-mira-juey", "boss-mira-guaba", "boss-mira-culebron",
             "boss-mira-mucaro", "boss-mira-sapo"]
    y = 172
    for seg in range(5):
        expandido = seg == 0
        h = 230 if expandido else 50
        cy = y - h / 2
        if expandido:
            medallon(lz, -110, cy + 72, miras[0], 34)
            lz.texto(nombres[0], 38, cy + 94, 19, color=ORO)
            lz.texto("Sombras liberadas: 0/10", 38, cy + 66, 13,
                     color=(245, 237, 219, 217), bold=False)
            checks_row(lz, 38, cy + 42, ("vacio",) * 3, lado=15, gap=6)
            for i, n in enumerate(range(1, 11)):
                row, col = divmod(i, 5)
                sombra_nodo071(lz, (col - 2) * 44, cy + 4 - row * 42, n,
                               abierto=(n == 1), disponible=(n == 1))
            lz.texto("El jefe se reta con 10/10 sombras", 0, cy - 84, 13,
                     color=(245, 237, 219, 191), bold=False)
        else:
            medallon(lz, -128, cy, miras[seg], 22,
                     anillo=(120, 110, 100, 255))
            candado(lz, -128, cy)
            lz.texto(nombres[seg], 28, cy + 13, 18, color=ORO)
            lz.texto("Sombras liberadas: 0/10", -8, cy - 14, 12,
                     color=(245, 237, 219, 217), bold=False)
            checks_row(lz, 92, cy - 14, ("vacio",) * 3, lado=13, gap=4)
        y -= h + 4
    return lz.img


# ----------------------------------------------------------------------
# 4. Pausa / victoria / derrota sobre la escena oscurecida
# ----------------------------------------------------------------------
def pausa():
    lz = Lienzo(PW, PH, "bg_n1")
    panel_contenido(lz, PANELES["pausa"], dim=0.45)
    lz.texto("PAUSA", 0, 196, 34, color=ORO)
    for i, txt in enumerate(("Seguir jugando", "Reiniciar el nivel",
                             "Salir al mapa")):
        boton2(lz, 0, 136 - i * 58, txt, w=260, h=52, pt=18)
    for i, txt in enumerate(("Giro: Normal", "Sonido: Sí",
                             "Vibración: Sí", "Sensor centrado")):
        col, row = i % 2, i // 2
        boton2(lz, -80 if col == 0 else 80, -62 - row * 50, txt,
               w=152, h=44, pt=14)
    fragmentos071(lz, 0, -170, 0, size=26)
    lz.texto("Fragmentos  0 de 5", 0, -202, 14,
             color=(245, 237, 219, 204), bold=False)
    return lz.img


def victoria():
    lz = Lienzo(PW, PH, "bg_n1")
    panel_contenido(lz, PANELES["victoria"], dim=0.45)
    lz.texto("¡Completado!", 0, 228, 34, color=ORO)
    check(lz, 0, 160, "dorado", lado=84)
    lz.paste(asset("liberacion"), -74, 64, 92, 92)
    lz.paste(asset("heart"), 74, 64, 78, 78)
    lz.texto("El juey se sacude el cristal y se va de lado, libre.", 0,
             -14, 16, bold=False, ancho=292)
    lz.texto("Fragmento 1 de 5", 0, -50, 16, color=ORO, bold=False)
    lz.texto("En la oscuridad, El Quebrantador ríe. Esto no ha terminado.",
             0, -84, 13, color=CRISTAL, bold=False, ancho=292)
    boton2(lz, 0, -146, "Ver en el Bestiario ›", w=260, h=52, pt=19)
    boton2(lz, -80, -212, "Mapa", w=152, h=44, pt=15)
    boton2(lz, 80, -212, "Rejugar el nodo", w=152, h=44, pt=15)
    return lz.img


def derrota():
    lz = Lienzo(PW, PH, "bg_n1")
    panel_contenido(lz, PANELES["derrota"], dim=0.45)
    lz.texto("LA SOMBRA AGUANTÓ", 0, 196, 26, color=ORO)
    lz.paste(asset("sombra-spawn"), 0, 118, 92, 92)
    lz.texto("La sombra sigue en el nodo 8. Respira, acomoda las gemas "
             "y vira con intención.", 0, 34, 16, bold=False, ancho=292)
    boton2(lz, 0, -46, "OTRA VEZ, YA", w=260, h=52, pt=20)
    boton2(lz, 0, -108, "Mapa", w=180, h=44, pt=17)
    lz.paste(asset("kuku"), -112, -186, 54, 54 * 805 / 969)
    lz.texto("Caona no se rinde.", 24, -186, 15,
             color=(245, 237, 219, 217), bold=False)
    return lz.img


# ----------------------------------------------------------------------
# 5. Dificultad / Bestiario / Ajustes / intro de nivel
# ----------------------------------------------------------------------
def dificultad():
    lz = Lienzo(PW, PH, "fondo-menu-noche")
    panel_contenido(lz, PANELES["dificultad"], dim=0.35)
    lz.texto("Sombras del Quebrantador", 0, 206, 21, color=ORO, ancho=296)
    lz.texto("Nodo 1 · Tramo 1", 0, 172, 15,
             color=(245, 237, 219, 217), bold=False)
    checks_row(lz, 0, 140, ("vacio",) * 3, lado=20, gap=8)
    boton2(lz, 0, 80, "NORMAL", w=292, h=54, pt=19)
    boton2(lz, 0, 18, "HARD", w=292, h=54, pt=19)
    candado(lz, 52, 18)
    boton2(lz, 0, -44, "CAOS", w=292, h=54, pt=19,
           color=CRISTAL, outline=CRISTAL)
    candado(lz, 52, -44)
    lz.texto("Hard se desbloquea al completar este nodo en Normal.", 0,
             -104, 14, color=(245, 237, 219, 204), bold=False, ancho=296)
    boton2(lz, 0, -188, "‹ Mapa", w=180, h=44, pt=17)
    return lz.img


def bestiario():
    lz = Lienzo(PW, PH, "fondo-menu-noche")
    panel_contenido(lz, PANELES["bestiario"], dim=0.35)
    lz.texto("BESTIARIO", 0, 256, 34, color=ORO)
    lz.texto("1 / 5", 0, 222, 14, color=(245, 237, 219, 204), bold=False)
    lz.paste(asset("bestiario-juey"), -70, 142, 128, 128)
    lz.paste(asset("juey-sano"), 70, 142, 128, 128)
    lz.texto("Juey Enredado", 0, 58, 20, color=ORO)
    lz.texto("Fragmento 1 de 5", 0, 32, 14, color=ORO, bold=False)
    lz.texto("Cangrejo de tierra que vive en cuevas que excava en la "
             "costa y sale de noche a comer.", 0, 2, 14, bold=False,
             ancho=296)
    lz.texto("Tira rocas.", 0, -36, 14,
             color=(245, 237, 219, 204), bold=False)
    lz.texto("Algo se enreda entre las raíces, esperando.", 0, -70, 13,
             color=CRISTAL, bold=False, ancho=296)
    lz.paste(asset("gema-sol-grande"), -132, -112, 38, 38)
    lz.texto("El sol viejo de la isla limpia la oscuridad.", 14, -112,
             13, color=ORO, bold=False, ancho=232)
    fragmentos071(lz, 0, -158, 1, size=26)
    lz.texto("Fragmentos  1 de 5", 0, -188, 14,
             color=(245, 237, 219, 204), bold=False)
    boton2(lz, -108, -240, "‹", w=56, h=44, pt=20)
    boton2(lz, 0, -240, "‹ Menú", w=140, h=44, pt=17)
    boton2(lz, 108, -240, "›", w=56, h=44, pt=20)
    return lz.img


def ajustes():
    lz = Lienzo(PW, PH, "fondo-menu-noche")
    panel_contenido(lz, PANELES["ajustes"], dim=0.35)
    lz.texto("AJUSTES", 0, 188, 34, color=ORO)
    for i, txt in enumerate(("Sonido: Sí", "Vibración: Sí",
                             "Sensibilidad del giro: Normal",
                             "Borrar progreso", "Desarrollador", "‹ Menú")):
        boton2(lz, 0, 128 - i * 48, txt, w=276, h=44, pt=16)
    candado(lz, 92, 128 - 4 * 48)
    lz.texto("Borrar quita liberados, Hard, Caos, diario, nodos y "
             "sombras. El récord de la Mina se queda.", 0, -182, 13,
             color=(245, 237, 219, 191), bold=False, ancho=290)
    return lz.img


def intro_nivel():
    lz = Lienzo(PW, PH, "bg_n1")
    panel_contenido(lz, PANELES["intro-nivel"], dim=0.45)
    lz.texto("La Vereda Mojada", 0, 240, 15,
             color=(245, 237, 219, 204), bold=False)
    lz.texto("Sombras del Quebrantador", 0, 210, 21, color=ORO, ancho=296)
    lz.paste(asset("sombra-spawn"), 0, 130, 116, 116)
    lz.texto("Las sombras se mueven entre las piedras.", 0, 20, 19,
             bold=False, ancho=292)
    lz.paste(asset("gema-sol"), -122, -30, 38, 38)
    lz.texto("El sol viejo de la isla limpia la oscuridad.", 18, -30,
             13, color=ORO, bold=False, ancho=228)
    lz.texto("Sombras ×3 · HP 120 · ataca cada 4 s · línea cada 3,0 s", 0,
             -76, 13, color=(245, 237, 219, 191), bold=False, ancho=292)
    boton2(lz, 0, -152, "A LIBERARLO", w=260, h=54, pt=21)
    lz.paste(asset("caona-retrato"), -128, -214, 42, 42)
    boton2(lz, 0, -214, "Mapa", w=150, h=44, pt=16)
    return lz.img


def con_isla(img):
    img = img.copy()
    lz = Lienzo.__new__(Lienzo)
    lz.img, lz.pw, lz.ph = img, PW, PH
    lz.d = Pincel(lz)
    isla(lz, PH)
    return img


def verificacion_numerica():
    """Ningún panel pasa de 85% ancho / 70% alto en 390x844; en
    lateral el panel girado ocupa 70% del ancho físico (844) y 85%
    del alto físico (390), con escena visible por los 4 lados."""
    print("\nVerificación numérica de paneles (390x844):")
    for nombre, alto in PANELES.items():
        pw, ph = PANEL_W, min(alto, PANEL_MAX_H)
        fx, fy = pw / PW * 100, ph / PH * 100
        # Lateral: el panel gira con el overlay; en el aparato mide
        # ph de ancho físico y pw de alto físico.
        lx, ly = ph / PH * 100, pw / PW * 100
        assert fx <= 85.0 + 1e-9 and fy <= 70.0 + 1e-9, nombre
        assert lx <= 70.0 + 1e-9 and ly <= 85.0 + 1e-9, nombre
        print(f"  {nombre:12s} {pw:6.1f} x {ph:5.0f} pt = "
              f"{fx:.1f}% ancho, {fy:.1f}% alto | lateral: "
              f"{lx:.1f}% ancho físico, {ly:.1f}% alto físico | "
              f"escena visible: {(PW-pw)/2:.0f} pt lados, "
              f"{(PH-ph)/2:.0f} pt arriba/abajo")
    print("  inicio       sin panel (0% x 0%), sin fragmentos")
    print("  OK: ningún panel pasa de 85% x 70% (jugador).")


if __name__ == "__main__":
    trabajos = (("preview-071-inicio.png", inicio),
                ("preview-071-menu.png", menu),
                ("preview-071-mapa.png", mapa),
                ("preview-071-pausa.png", pausa),
                ("preview-071-victoria.png", victoria),
                ("preview-071-derrota.png", derrota),
                ("preview-071-dificultad.png", dificultad),
                ("preview-071-bestiario.png", bestiario),
                ("preview-071-ajustes.png", ajustes),
                ("preview-071-intro-nivel.png", intro_nivel))
    bases = {}
    for nombre, hacer in trabajos:
        img = hacer()
        bases[nombre] = img
        con_isla(img).convert("RGB").save(OUT / nombre)
        print(f"{nombre}: {img.width}x{img.height} px")
    for base in ("preview-071-menu.png", "preview-071-mapa.png"):
        giro = isla_lado(girar(bases[base]))
        nombre = base.replace(".png", "-giro.png")
        giro.convert("RGB").save(OUT / nombre)
        print(f"{nombre}: {giro.width}x{giro.height} px")
    verificacion_numerica()
