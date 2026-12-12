#!/usr/bin/env python3
"""Borikén 0.8.0 (build 12) — maquetas (NO capturas) del menú A.

    python3 tools/preview_080.py

Genera preview-080-*.png en la raíz del proyecto:
  menu, ajustes (English, fila de idioma), mapa (checks verdes +
  marcos; progreso ILUSTRATIVO para que se vean los checks),
  combate (Caona celebra en la tarjeta), splash (corazón grande
  abajo) y selector de idioma. Cada una con su lámina de 4
  gravedades (abajo/arriba/izquierda/derecha): el panel/HUD gira
  con el jugador donde el juego lo gira (Ajustes, combate) y va
  derecho del aparato donde el juego lo pone así (menú, mapa,
  selector, splash y paneles en gravedad lateral).

Espeja las coordenadas del Swift (panel contenido 331x590 máx.,
ancho útil 248, 9-slice de panel/botón con esquinas fijas en
puntos como SpriteKit, marco 1,694D x 1,506D sobre retrato D).
La fuente monumental se aproxima con DejaVu Serif Bold (en el
iPhone es Georgia-Bold).
"""
import base64
import pathlib

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
XC = ROOT / "ProyectoGravedad" / "Assets.xcassets"
S = 2                      # escala de render (pt -> px)
PW, PH = 390, 844
ORO = (255, 209, 89, 255)
ORO_LUZ = (255, 224, 140, 255)
TINTA = (245, 237, 219, 255)
CRISTAL = (190, 140, 255, 255)
VERDE = (56, 199, 97, 255)
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def asset(name):
    """Asset real: xcassets si está, si no se decodifica su b64."""
    for ext in ("png", "jpg"):
        p = XC / f"{name}.imageset" / f"{name}.{ext}"
        if p.exists():
            return Image.open(p).convert("RGBA")
        b = ROOT / "AssetsBase64" / f"{name}.{ext}.b64"
        if b.exists():
            _, _, rest = b.read_text().partition("\n")
            import io
            return Image.open(io.BytesIO(
                base64.b64decode("".join(rest.split())))).convert("RGBA")
    raise FileNotFoundError(name)


def font(pt, serif=True, bold=True):
    return ImageFont.truetype(SERIF if serif else (SANS if bold else SANS_R),
                              int(pt * S))


class Lienzo:
    """Coordenadas del jugador: origen centro, y hacia arriba."""

    def __init__(self, bg=None, dim=0.0):
        self.img = Image.new("RGBA", (PW * S, PH * S), (10, 8, 20, 255))
        if bg:
            im = asset(bg)
            esc = max(PW * S / im.width, PH * S / im.height)
            im = im.resize((int(im.width * esc), int(im.height * esc)),
                           Image.LANCZOS)
            self.img.paste(im, ((PW * S - im.width) // 2,
                                (PH * S - im.height) // 2))
        if dim:
            self.img.alpha_composite(
                Image.new("RGBA", self.img.size, (0, 0, 0, int(dim * 255))))
        self.d = ImageDraw.Draw(self.img)

    def xy(self, x, y):
        return ((PW / 2 + x) * S, (PH / 2 - y) * S)

    def paste(self, im, x, y, w, h):
        im = im.resize((max(1, int(w * S)), max(1, int(h * S))), Image.LANCZOS)
        cx, cy = self.xy(x, y)
        self.img.alpha_composite(im, (int(cx - im.width / 2),
                                      int(cy - im.height / 2)))
        self.d = ImageDraw.Draw(self.img)

    def texto(self, t, x, y, pt, color=ORO_LUZ, serif=True, bold=True,
              wrap=0):
        f = font(pt, serif, bold)
        lineas = [t]
        if wrap:
            lineas, actual = [], ""
            for palabra in t.split():
                prueba = (actual + " " + palabra).strip()
                if self.d.textlength(prueba, font=f) <= wrap * S or not actual:
                    actual = prueba
                else:
                    lineas.append(actual)
                    actual = palabra
            lineas.append(actual)
        alto = pt * 1.25
        for i, linea in enumerate(lineas):
            cx, cy = self.xy(x, y + (len(lineas) - 1) * alto / 2 - i * alto)
            self.d.text((cx + S, cy + S), linea, font=f, anchor="mm",
                        fill=(0, 0, 0, 170))
            self.d.text((cx, cy), linea, font=f, anchor="mm", fill=color)


def nueve(im, w_pt, h_pt, esquina_x, esquina_y):
    """9-slice como SpriteKit: esquinas fijas en pt, centro estira.
    `im` viene a su tamaño en puntos de textura (panel 331x520,
    botón 260x52); se devuelve a w_pt x h_pt (en px, escala S)."""
    tw, th = im.width // S, im.height // S   # puntos de textura
    cx0, cy0 = int(esquina_x * S), int(esquina_y * S)
    cx1, cy1 = int((tw - esquina_x) * S), int((th - esquina_y) * S)
    W, H = int(w_pt * S), int(h_pt * S)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    xs_src = [0, cx0, cx1, tw * S]
    ys_src = [0, cy0, cy1, th * S]
    xs_dst = [0, cx0, W - cx0, W]
    ys_dst = [0, cy0, H - cy0, H]
    for i in range(3):
        for j in range(3):
            pieza = im.crop((xs_src[i], ys_src[j], xs_src[i + 1], ys_src[j + 1]))
            dw, dh = xs_dst[i + 1] - xs_dst[i], ys_dst[j + 1] - ys_dst[j]
            if dw <= 0 or dh <= 0:
                continue
            out.alpha_composite(pieza.resize((dw, dh), Image.LANCZOS),
                                (xs_dst[i], ys_dst[j]))
    return out


def panel(lz, alto_contenido):
    ph = min(alto_contenido + 80, PH * 0.70)
    pw = min(PW * 0.85, 336)
    im = asset("panel-piedra").resize((331 * S, 520 * S), Image.LANCZOS)
    lz.paste(nueve(im, pw, ph, 40, 36), 0, 0, pw, ph)
    return pw, ph


def boton(lz, texto, x, y, w=248, h=52, pt=19, activo=False, color=ORO_LUZ):
    if w >= 118:
        im = asset("boton-piedra-activo" if activo else "boton-piedra")
        im = im.resize((260 * S, 52 * S), Image.LANCZOS)
        lz.paste(nueve(im, w, h, 44, 12.5), x, y, w, h)
    else:
        x0, y0 = lz.xy(x - w / 2, y + h / 2)
        x1, y1 = lz.xy(x + w / 2, y - h / 2)
        lz.d.rounded_rectangle([x0, y0, x1, y1], radius=12 * S,
                               fill=(26, 23, 41, 245), outline=ORO, width=S)
    # auto-ajuste horizontal como makeButton
    f = font(pt)
    disp = (w - (92 if w >= 118 else 14)) * S
    ancho = lz.d.textlength(texto, font=f)
    if ancho > disp:
        pt = pt * disp / ancho
    lz.texto(texto, x, y, pt, color=color)


def fragmentos(lz, x, y, lado, llenos):
    for i in range(5):
        im = asset("fragmento-corazon").copy()
        if i >= llenos:
            im.putalpha(im.getchannel("A").point(lambda a: int(a * 0.22)))
        lz.paste(im, x + (i - 2) * (lado + 10), y, lado, lado * 247 / 221)


def marco(lz, imagen, nivel, x, y, d, alpha=1.0):
    nombres = ["marco-juey", "marco-guaba", "marco-culebron",
               "marco-mucaro", "marco-sapo"]
    retrato = asset(imagen).resize((int(d * S), int(d * S)), Image.LANCZOS)
    mascara = Image.new("L", retrato.size, 0)
    ImageDraw.Draw(mascara).ellipse([0, 0, retrato.width, retrato.height],
                                    fill=255)
    retrato.putalpha(mascara)
    if alpha < 1:
        retrato.putalpha(retrato.getchannel("A").point(
            lambda a: int(a * alpha)))
    lz.paste(retrato, x, y, d, d)
    m = asset(nombres[nivel - 1])
    if alpha < 1:
        m.putalpha(m.getchannel("A").point(lambda a: int(a * alpha)))
    lz.paste(m, x, y, d * 1.694, d * 1.506)


def check(lz, estado, x, y, lado):
    nombre = {"verde": "check-verde", "caos": "check-caos",
              "vacio": "check-vacio"}[estado]
    lz.paste(asset(nombre), x, y, lado, lado)


def checks3(lz, estados, x, y, lado=15, gap=6):
    total = 3 * lado + 2 * gap
    for i, e in enumerate(estados):
        check(lz, e, x - total / 2 + lado / 2 + i * (lado + gap), y, lado)


def isla(lz):
    x0, y0 = lz.xy(-63, PH / 2 - 11)
    x1, y1 = lz.xy(63, PH / 2 - 48)
    lz.d.rounded_rectangle([x0, y0, x1, y1], radius=18 * S, fill=(0, 0, 0, 255))


# --- Pantallas (coordenadas del Swift) -----------------------------------

def menu():
    lz = Lienzo("fondo-menu-noche")
    panel(lz, 510)
    fragmentos(lz, 0, 208, 26, 1)
    lz.texto("Fragmentos  1 de 5", 0, 178, 13, color=TINTA, serif=False,
             bold=False)
    for i, (t, act) in enumerate([("AVENTURA", True), ("MODO LIBRE", False),
                                  ("BESTIARIO", False), ("AJUSTES", False)]):
        boton(lz, t, 0, 128 - i * 62, h=54, pt=21, activo=act)
    boton(lz, "", 0, -136, h=76)
    lz.texto("DESAFÍO DIARIO", 0, -136 + 16, 18)
    lz.texto("Líneas rapidísimas hoy · Nodo 4", 0, -136 - 18, 12.5,
             color=TINTA, serif=False, bold=False, wrap=152)
    lz.texto("Vira el teléfono: la gravedad obedece", 0, -202, 13.5,
             color=TINTA, serif=False, bold=False, wrap=248)
    isla(lz)
    return lz.img


def ajustes():
    lz = Lienzo("fondo-menu-noche", dim=0.35)
    panel(lz, 510)
    lz.texto("SETTINGS", 0, 216, 32)
    items = ["Sound: Yes", "Vibration: Yes", "Turn sensitivity: Normal",
             "Language: English", "Delete progress", "Developer 🔒", "‹ Menu"]
    for i, t in enumerate(items):
        boton(lz, t, 0, 174 - i * 48, h=44, pt=16)
    lz.texto("Deleting removes freed animals, Hard, Chaos, daily, nodes "
             "and shadows. The Mine record stays.", 0, -182, 12.5,
             color=TINTA, serif=False, bold=False, wrap=248)
    isla(lz)
    return lz.img


def mapa():
    lz = Lienzo("fondo-menu-noche")
    panel(lz, 510)
    boton(lz, "‹ Título", -86, 220, w=80, h=36, pt=13.5)
    lz.texto("AVENTURA", 40, 220, 23)
    lz.texto("Sombras liberadas: 12/50", 0, 194, 14.5, color=ORO, serif=False)
    # Tramo expandido (guabá) con progreso ilustrativo.
    cy = 182 - 99
    marco(lz, "boss-mira-guaba", 2, -82, cy + 56, 52)
    lz.texto("Guabá de las Raíces", 44, cy + 80, 15.5)
    lz.texto("Sombras liberadas: 7/10", 44, cy + 54, 12, color=TINTA,
             serif=False, bold=False)
    checks3(lz, ["verde", "vacio", "vacio"], 44, cy + 30)
    estados = [("verde", "verde", "caos"), ("verde", "verde", "vacio"),
               ("verde", "vacio", "vacio"), ("verde", "vacio", "vacio"),
               ("vacio", "vacio", "vacio"), ("vacio", "vacio", "vacio"),
               ("vacio", "vacio", "vacio"), ("vacio", "vacio", "vacio"),
               ("vacio", "vacio", "vacio"), ("vacio", "vacio", "vacio")]
    for i, est in enumerate(estados):
        fila, col = divmod(i, 5)
        x, y = (col - 2) * 44, cy - 6 - fila * 42
        x0, y0 = lz.xy(x - 18, y + 18)
        x1, y1 = lz.xy(x + 18, y - 18)
        borde = VERDE if est[0] == "verde" else TINTA
        if i == 4:
            # nodo disponible: brilla y pulsa (anillo ancho)
            lz.d.ellipse([x0 - 3 * S, y0 - 3 * S, x1 + 3 * S, y1 + 3 * S],
                         outline=ORO_LUZ, width=3 * S)
        lz.d.ellipse([x0, y0, x1, y1], fill=(18, 15, 36, 235),
                     outline=borde, width=2 * S)
        lz.texto(str(12 + i), x, y + 7, 12, color=TINTA, serif=False,
                 bold=False)
        checks3(lz, list(est), x, y - 8, lado=10, gap=1)
    lz.texto("El jefe se reta con 10/10 sombras", 0, cy - 82, 12.5,
             color=TINTA, serif=False, bold=False, wrap=248)
    y = 182 - 201
    cerrados = [(1, "juey-sano", "Juey Enredado", "10/10",
                 ["verde", "verde", "caos"], True),
                (3, "boss-mira-culebron", "El Culebrón", "0/10",
                 ["vacio"] * 3, False),
                (4, "boss-mira-mucaro", "Múcaro", "0/10",
                 ["vacio"] * 3, False),
                (5, "boss-mira-sapo", "Sapo Concho", "0/10",
                 ["vacio"] * 3, False)]
    # orden real: tramo 0 cerrado arriba no; la expandida es la 2ª,
    # así que se dibujan 1,3,4,5 debajo a modo ilustrativo compacto.
    for nivel, img, nombre, cuenta, est, done in cerrados:
        cyy = y - 24
        marco(lz, img, nivel, -96, cyy, 30)
        if done:
            check(lz, "verde", -74, cyy + 16, 20)
        lz.texto(nombre, 0, cyy + 12, 16)
        lz.texto(f"Sombras liberadas: {cuenta}", 14, cyy - 14, 11.5,
                 color=TINTA, serif=False, bold=False)
        checks3(lz, est, 102, cyy + 12, lado=13, gap=4)
        y -= 51
    isla(lz)
    return lz.img


def combate():
    lz = Lienzo("bg_n2")
    # Tablero simple 6x8 con gemas reales.
    cell = 59
    for fila in range(8):
        for col in range(6):
            x = (col - 2.5) * cell
            y = (3.5 - fila) * cell
            tipo = (col * 3 + fila * 7) % 5
            lz.paste(asset(f"gem{tipo}"), x, y, cell * 0.96, cell * 0.96)
    # Tarjeta enemiga (vertical): marco guabá + nombre + barra cuartos.
    def tarjeta(cx, cy, w, h):
        x0, y0 = lz.xy(cx - w / 2, cy + h / 2)
        x1, y1 = lz.xy(cx + w / 2, cy - h / 2)
        lz.d.rounded_rectangle([x0, y0, x1, y1], radius=16 * S,
                               fill=(20, 17, 36, 242), outline=ORO, width=S)
    # Tarjetas en su sitio real (inset seguro): enemiga cy=308,
    # jugador cy=-321 en 390x844.
    tarjeta(0, 308, 374, 103)
    marco(lz, "enemy2", 2, -130, 308, 60)
    # Anillo de ataque alrededor del marco (radio 45,5).
    x0, y0 = lz.xy(-130 - 45.5, 308 + 45.5)
    x1, y1 = lz.xy(-130 + 45.5, 308 - 45.5)
    lz.d.arc([x0, y0, x1, y1], start=-90, end=120, fill=(255, 158, 51, 255),
             width=3 * S)
    lz.texto("Guabá de las Raíces", 52, 308 + 36, 18)
    bx, by, bw, bh = 52, 308 + 10, 247, 24
    x0, y0 = lz.xy(bx - bw / 2, by + bh / 2)
    x1, y1 = lz.xy(bx + bw / 2, by - bh / 2)
    lz.d.rounded_rectangle([x0, y0, x1, y1], radius=12 * S,
                           fill=(40, 20, 24, 255), outline=ORO, width=S)
    lz.d.rounded_rectangle([x0, y0, x0 + (x1 - x0) * 0.45, y1],
                           radius=12 * S, fill=(217, 56, 51, 255))
    for q in (0.25, 0.5, 0.75):
        mx = x0 + (x1 - x0) * q
        lz.d.line([mx, y0 + 2 * S, mx, y1 - 2 * S], fill=(255, 255, 255, 220),
                  width=2 * S)
    lz.texto("450 / 1000", bx, by, 13, color=TINTA, serif=False)
    lz.texto("Ataca en 4 s · raíces", 52, 308 - 14, 13, color=TINTA,
             serif=False, bold=False)
    lz.texto("LÍNEA", -52, 308 - 38, 10.5, color=TINTA, serif=False)
    x0, y0 = lz.xy(-20, 308 - 32)
    x1, y1 = lz.xy(160, 308 - 44)
    lz.d.rounded_rectangle([x0, y0, x1, y1], radius=6 * S,
                           fill=(60, 48, 20, 255), outline=ORO, width=S)
    lz.d.rounded_rectangle([x0, y0, x0 + (x1 - x0) * 0.6, y1],
                           radius=6 * S, fill=(255, 199, 64, 255))
    tarjeta(0, -321, 374, 104)
    lz.paste(asset("caona-celebra"), -153, -321 + 28, 44, 44)
    for i in range(10):
        nombre = "corazon-rojo" if i < 8 else "corazon-rojo-vacio"
        lz.paste(asset(nombre), -117 + i * 16.4, -321 + 28, 16, 16)
    # Escudo y chips son píldoras HUD, no losas de menú.
    for cx, cy, w, h, t in [(86, -293, 78, 24, "🛡 2/5"),
                            (-66, -348, 118, 44, "♥ 4/6"),
                            (66, -348, 118, 44, "×1.5")]:
        x0, y0 = lz.xy(cx - w / 2, cy + h / 2)
        x1, y1 = lz.xy(cx + w / 2, cy - h / 2)
        lz.d.rounded_rectangle([x0, y0, x1, y1], radius=12 * S,
                               fill=(24, 34, 58, 255), outline=ORO, width=S)
        lz.texto(t, cx, cy, 13, color=TINTA, serif=False)
    boton(lz, "❚❚", 154, -293, w=42, h=42, pt=15)
    boton(lz, "↺", -154, -348, w=42, h=42, pt=18)
    boton(lz, "↻", 154, -348, w=42, h=42, pt=18)
    lz.texto("¡CADENA x3!", 0, 120, 32, color=CRISTAL, serif=False)
    isla(lz)
    return lz.img


def splash():
    lz = Lienzo("splash-vankonig", dim=0.12)
    lz.texto("VANKONIG", 0, 30, 36, color=ORO)
    lz.texto("S T U D I O S", 0, -8, 17, color=TINTA, serif=False)
    # SplashHeart: corazón 0,24*390=93,6 pt, aterriza a -0,30*844.
    lay_y = -0.30 * PH
    lz.paste(asset("fragmento-corazon"), 0, lay_y, 93.6, 93.6 * 247 / 221)
    # Al aterrizar se parte en dos esquirlas (shard1/shard2, ±52 pt);
    # la maqueta enseña el corazón grande ya abajo.
    isla(lz)
    return lz.img


def idioma():
    lz = Lienzo("fondo-menu-noche")
    panel(lz, 340)
    lz.texto("Elige tu idioma", 0, 128, 22)
    lz.texto("Choose your language", 0, 92, 22)
    boton(lz, "Español", 0, 18, h=58, pt=23, activo=True)
    boton(lz, "English", 0, -56, h=58, pt=23)
    fragmentos(lz, 0, -128, 24, 0)
    isla(lz)
    return lz.img


def combate_lateral(espejo=False):
    """Combate de lado en coordenadas del jugador (844x390): tarjeta
    enemiga a un lado, la del jugador al otro con Caona reubicada
    (56 pt) entre escudo y chips, tablero en el centro sin tapar."""
    W, H = 844, 390
    img = Image.new("RGBA", (W * S, H * S), (12, 20, 16, 255))
    bg = asset("bg_n2")
    esc = max(W * S / bg.width, H * S / bg.height)
    bg = bg.resize((int(bg.width * esc), int(bg.height * esc)), Image.LANCZOS)
    img.paste(bg, ((W * S - bg.width) // 2, (H * S - bg.height) // 2))
    d = ImageDraw.Draw(img)

    def xy(x, y):
        return ((W / 2 + x) * S, (H / 2 - y) * S)

    def paste(im, x, y, w, h):
        im = im.resize((max(1, int(w * S)), max(1, int(h * S))), Image.LANCZOS)
        cx, cy = xy(x, y)
        img.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

    def texto(t, x, y, pt, color=TINTA, serif=False):
        f = font(pt, serif, True)
        cx, cy = xy(x, y)
        d.text((cx + S, cy + S), t, font=f, anchor="mm", fill=(0, 0, 0, 170))
        d.text((cx, cy), t, font=f, anchor="mm", fill=color)

    def tarjeta(cx, w):
        x0, y0 = xy(cx - w / 2, 170)
        x1, y1 = xy(cx + w / 2, -170)
        d.rounded_rectangle([x0, y0, x1, y1], radius=16 * S,
                            fill=(20, 17, 36, 242), outline=ORO, width=S)

    # Tablero 8x6 en el centro (panel lateral 500x382).
    for fila in range(6):
        for col in range(8):
            paste(asset(f"gem{(col * 3 + fila * 7) % 5}"),
                  (col - 3.5) * 59, (2.5 - fila) * 59, 56, 56)
    signo = -1 if espejo else 1
    ex, px = -signo * 340, signo * 340   # enemigo / jugador
    tarjeta(ex, 103)
    tarjeta(px, 128)
    # Enemigo: marco guabá, nombre en dos líneas, HP, estado, línea.
    retrato = asset("enemy2").resize((57 * S, 57 * S), Image.LANCZOS)
    mascara = Image.new("L", retrato.size, 0)
    ImageDraw.Draw(mascara).ellipse([0, 0, retrato.width, retrato.height], fill=255)
    retrato.putalpha(mascara)
    paste(retrato, ex, 110, 57, 57)
    paste(asset("marco-guaba"), ex, 110, 97, 86)
    texto("Guabá de", ex, 42, 15, color=ORO_LUZ, serif=True)
    texto("las Raíces", ex, 22, 15, color=ORO_LUZ, serif=True)
    x0, y0 = xy(ex - 42, 2)
    x1, y1 = xy(ex + 42, -22)
    d.rounded_rectangle([x0, y0, x1, y1], radius=12 * S,
                        fill=(40, 20, 24, 255), outline=ORO, width=S)
    d.rounded_rectangle([x0, y0, x0 + (x1 - x0) * 0.45, y1],
                        radius=12 * S, fill=(217, 56, 51, 255))
    texto("450/1000", ex, -10, 11)
    texto("PARTIDO", ex, -36, 11, color=CRISTAL)
    texto("Ataca en 4 s", ex, -62, 11.5)
    texto("LÍNEA", ex, -118, 10.5)
    x0, y0 = xy(ex - 42, -134)
    x1, y1 = xy(ex + 42, -146)
    d.rounded_rectangle([x0, y0, x1, y1], radius=6 * S,
                        fill=(255, 199, 64, 255), outline=ORO, width=S)
    # Jugador: pausa, corazones 2x5, escudo, Caona, chips, giros.
    texto("❚❚", px, 138, 15, color=ORO_LUZ)
    for i in range(10):
        fila, col = divmod(i, 5)
        paste(asset("corazon-rojo" if i < 8 else "corazon-rojo-vacio"),
              px + (col - 2) * 18, 94 - fila * 19, 17, 17)
    texto("🛡 2/5", px, 44, 12.5)
    paste(asset("caona-celebra"), px, 0, 56, 56)
    texto("♥ 4/6", px, -56, 13)
    texto("×1.5", px, -108, 13)
    texto("↺    ↻", px, -148, 17, color=ORO_LUZ)
    return img



def lamina_gravedades(img, gira):
    """4 gravedades: abajo/arriba/izquierda/derecha. Si la pantalla
    gira con el jugador, la capa entera rota; si va derecha del
    aparato, se repite igual (así se ve en el juego)."""
    mini = img.resize((PW, PH), Image.LANCZOS)
    angulos = [0, 180, 90, -90] if gira else [0, 0, 0, 0]
    etiquetas = ["abajo", "arriba", "izquierda", "derecha"]
    hoja = Image.new("RGBA", (PW * 4 + 30, PH + 40), (16, 14, 26, 255))
    d = ImageDraw.Draw(hoja)
    f = ImageFont.truetype(SANS, 22)
    for i, (ang, et) in enumerate(zip(angulos, etiquetas)):
        pieza = mini.rotate(ang, resample=Image.BICUBIC, expand=False,
                            fillcolor=(10, 8, 20, 255)) if ang else mini
        x = 6 + i * (PW + 6)
        hoja.alpha_composite(pieza.convert("RGBA"), (x, 34))
        d.text((x + PW / 2, 16), f"gravedad {et}", font=f, anchor="mm",
               fill=TINTA)
    return hoja


if __name__ == "__main__":
    pantallas = [("menu", menu(), False), ("ajustes", ajustes(), False),
                 ("mapa", mapa(), False), ("combate", combate(), True),
                 ("splash", splash(), False), ("idioma", idioma(), False)]
    for nombre, img, gira in pantallas:
        img.convert("RGB").save(ROOT / f"preview-080-{nombre}.png")
        if nombre == "combate":
            # Abajo/arriba: HUD gira con el jugador. Izquierda/derecha:
            # layout lateral de verdad (tarjetas a los lados), en
            # coordenadas del jugador giradas para la lámina.
            mini = img.resize((PW, PH), Image.LANCZOS)
            piezas = [mini, mini.rotate(180, resample=Image.BICUBIC),
                      combate_lateral(False).resize((844, 390), Image.LANCZOS)
                      .rotate(90, expand=True, resample=Image.BICUBIC)
                      .resize((PW, PH), Image.LANCZOS),
                      combate_lateral(True).resize((844, 390), Image.LANCZOS)
                      .rotate(-90, expand=True, resample=Image.BICUBIC)
                      .resize((PW, PH), Image.LANCZOS)]
            hoja = Image.new("RGBA", (PW * 4 + 30, PH + 40), (16, 14, 26, 255))
            dd = ImageDraw.Draw(hoja)
            ff = ImageFont.truetype(SANS, 22)
            for i, (pieza, et) in enumerate(zip(
                    piezas, ["abajo", "arriba", "izquierda", "derecha"])):
                x = 6 + i * (PW + 6)
                hoja.alpha_composite(pieza.convert("RGBA"), (x, 34))
                dd.text((x + PW / 2, 16), f"gravedad {et}", font=ff,
                        anchor="mm", fill=TINTA)
            hoja.convert("RGB").save(ROOT / "preview-080-combate-gravedades.png")
        else:
            lamina_gravedades(img, gira).convert("RGB").save(
                ROOT / f"preview-080-{nombre}-gravedades.png")
        print(f"preview-080-{nombre}.png + lámina de 4 gravedades")
