#!/usr/bin/env python3
"""Borikén 0.4.0 — cálculo de layout, espejo de GameScene.updateBoardMetrics
y de placeCombatHUD (GameSceneCombat.swift).

Por qué existe: William dijo que el tablero de la 0.3.0 era muy pequeño y
que las barras se salían de su espacio. Antes de tocar el Swift se fijaron
los números aquí y se comprobaron las 4 gravedades en iPhones chico /
390x844 / grande. `tools/preview_040.py` importa estas mismas funciones,
así la maqueta no puede enseñar un layout distinto del que calcula el
código. Si cambias una constante en el Swift, cámbiala aquí y corre:

    python3 tools/layout_040.py

EL LÍMITE, CON NÚMEROS (390x844). El tablero está fijo al aparato:
6 columnas de ancho de portrait y 8 de alto, panel = tablero + 28 pt
(marco de piedra de 14 pt, el arte nuevo). El ancho manda siempre que el
teléfono no es corto:

    celda 61 -> panel 394 de ancho: NO CABE en 390 (se sale 2 pt por lado)
    celda 60 -> panel 388: 1 pt por lado, el marco pegado al borde físico
    celda 59 -> panel 382: 4 pt por lado  <- esto
    celda 58 -> panel 376: 7 pt por lado y solo 4 pt más de franja HUD

61 pt con el marco de 14 es imposible en 390, no una decisión de gusto:
pediría bajar el marco a 8 pt (panel 382 con celda 61) y redibujar el
panel perdiendo los medallones de esquina y el filete, a cambio de 2 pt
de celda. Se quedan 59.0 con marco entero.

Lo que sobra en el eje largo son las franjas HUD: (844 - 500) / 2 = 172 pt
arriba y abajo en vertical, y 172 a cada lado en lateral. La Dynamic
Island se come 59 de la franja que le toca (y le toca una distinta en
cada gravedad, porque está clavada al aparato), así que la tarjeta
apretada de verdad tiene ~102 pt. Por eso las tarjetas se miden desde el
hueco seguro real de cada gravedad y no desde un tamaño deseado: nada se
mete bajo la isla y nada tapa el tablero, por construcción.

En iPhones cortos (375x667) manda el alto: se reservan 112 pt de franja
por extremo y la celda cede hasta 51.9 (era 45.2). En grandes manda el
ancho hasta el tope de 66 (sprite de gema 63.4 pt = 190 px @3x, bajo el
lienzo de 192 del arte).
"""

FRAME = 28.0          # panel = tablero + 28 (marco de 14 pt, arte 0.4.0)
SIDE_MARGIN = 4.0     # pt libres a cada lado del panel, mínimo
ZONE_RESERVE = 112.0  # franja HUD mínima por extremo en teléfonos cortos
CELL_CAP = 66.0
CELL_FLOOR = 38.0
GAP = 7.0             # entre panel y tarjeta
ENEMY_CARD_CAP = 108.0
PLAYER_CARD_CAP = 104.0
LATERAL_CARD_CAP_H = 340.0

# (nombre, ancho, alto, inset superior del aparato, inset inferior)
# Insets de iOS con la barra de estado oculta: Dynamic Island 59,
# notch 44-50, indicador de inicio 34, sin notch 0.
DEVICES = [
    ("SE 375x667", 375, 667, 0, 0),
    ("mini 360x780", 360, 780, 50, 34),
    ("X 375x812", 375, 812, 44, 34),
    ("390x844", 390, 844, 59, 34),
    ("393x852", 393, 852, 59, 34),
    ("Plus 414x736", 414, 736, 0, 0),
    ("Max 430x932", 430, 932, 59, 34),
    ("Max 440x956", 440, 956, 62, 34),
]

# Celda 0.3.0, para el antes/después: combate y Mina, fórmulas viejas.
def cell_030(w, h, combat=True):
    if combat:
        raw = min((w - 104) / 6, (h - 300) / 8)
        return max(38, min(50, raw))
    raw = min((w - 88) / 6, (h - 240) / 8)
    return max(40, min(58, raw))


def cell_size(w, h):
    """Espejo exacto de updateBoardMetrics(): una sola celda para combate
    y Mina (la Mina crece igual; su HUD es más ligero)."""
    by_width = (w - FRAME - 2 * SIDE_MARGIN) / 6
    by_height = (h - FRAME - 2 * ZONE_RESERVE) / 8
    return max(CELL_FLOOR, min(CELL_CAP, by_width, by_height))


def player_insets(gravity, top, bottom, left=0.0, right=0.0):
    """Insets del aparato -> coordenadas del jugador (playerInsets())."""
    if gravity == "down":  return dict(top=top, bottom=bottom, left=left, right=right)
    if gravity == "up":    return dict(top=bottom, bottom=top, left=right, right=left)
    if gravity == "left":  return dict(top=right, bottom=left, left=top, right=bottom)
    return dict(top=left, bottom=right, left=bottom, right=top)  # right


def edge(inset):
    """Margen desde el borde de pantalla: el inset seguro + 3, o 8 si no
    hay inset (SE). Espejo de `margenSeguro` en el Swift."""
    return max(8.0, inset + 3.0)


def layout(w, h, top, bottom, gravity="down"):
    """Rects en coordenadas del jugador con origen en el centro de la
    pantalla y +y hacia arriba del jugador (las de hudNode). Cada rect:
    (cx, cy, ancho, alto)."""
    c = cell_size(w, h)
    vertical = gravity in ("down", "up")
    pw, ph = (w, h) if vertical else (h, w)
    panel_w = (6 if vertical else 8) * c + FRAME
    panel_d = (8 if vertical else 6) * c + FRAME
    ins = player_insets(gravity, top, bottom)
    out = dict(cell=c, player=(pw, ph), panel=(0.0, 0.0, panel_w, panel_d),
               insets=ins, vertical=vertical)

    if vertical:
        card_w = min(pw - 16, panel_w - 8)
        # Hueco seguro real de cada franja: del borde seguro al panel.
        e_top = ph / 2 - edge(ins["top"])
        e_bot = panel_d / 2 + GAP
        eh = min(ENEMY_CARD_CAP, e_top - e_bot)
        p_top = -panel_d / 2 - GAP
        p_bot = -ph / 2 + edge(ins["bottom"])
        phh = min(PLAYER_CARD_CAP, p_top - p_bot)
        out["enemy"] = (0.0, (e_top + e_bot) / 2, card_w, eh)
        out["player_card"] = (0.0, (p_top + p_bot) / 2, card_w, phh)
    else:
        card_h = min(LATERAL_CARD_CAP_H,
                     ph - edge(ins["top"]) - edge(ins["bottom"]))
        l_edge = -pw / 2 + edge(ins["left"])
        l_panel = -panel_w / 2 - GAP
        r_panel = panel_w / 2 + GAP
        r_edge = pw / 2 - edge(ins["right"])
        out["enemy"] = ((l_edge + l_panel) / 2, 0.0, l_panel - l_edge, card_h)
        out["player_card"] = ((r_panel + r_edge) / 2, 0.0, r_edge - r_panel, card_h)
    return out


def enemy_vertical_inside(card_w, card_h):
    """Interior de la tarjeta del animal en vertical, relativo a su
    centro. Espejo de placeCombatVertical."""
    portrait = min(card_h - 20, 92.0)
    ring_r = portrait / 2 + 4
    px = -card_w / 2 + 12 + ring_r
    col_x0 = px + ring_r + 12
    col_w = card_w / 2 - 12 - col_x0
    return dict(portrait=portrait, ring_r=ring_r, portrait_x=px,
                col_x=col_x0 + col_w / 2, col_w=col_w,
                name_y=card_h / 2 - 16, hp_y=card_h / 2 - 42,
                status_y=card_h / 2 - 65, line_y=-card_h / 2 + 14)


def player_vertical_inside(card_w, card_h):
    chip_w = (card_w - 24 - 84 - 18) / 2
    hp_w = card_w - 24 - 78 - 42 - 16
    return dict(chip_w=chip_w, hp_w=hp_w, shield_w=78.0,
                row1_y=card_h / 2 - 24, row2_y=-card_h / 2 + 27)


def check(w, h, top, bottom, gravity):
    """Nada tapa el panel, nada se sale de pantalla, nada bajo un inset,
    y las piezas de dentro caben en su tarjeta."""
    L = layout(w, h, top, bottom, gravity)
    pw, ph = L["player"]
    ins = L["insets"]
    px, py, pwid, pdep = L["panel"]
    errs = []
    if pwid > pw or pdep > ph:
        errs.append("panel fuera de pantalla")
    for name in ("enemy", "player_card"):
        cx, cy, cw, ch = L[name]
        if cw <= 0 or ch <= 0:
            errs.append(f"{name} sin tamaño {cw:.0f}x{ch:.0f}")
            continue
        # Sin solape con el panel (con el hueco de 7 incluido).
        if (abs(cx) < (pwid + cw) / 2 + GAP - 0.01
                and abs(cy) < (pdep + ch) / 2 + GAP - 0.01):
            errs.append(f"{name} toca el panel")
        if cx - cw / 2 < -pw / 2 + ins["left"] - 0.01:
            errs.append(f"{name} bajo el inset izquierdo")
        if cx + cw / 2 > pw / 2 - ins["right"] + 0.01:
            errs.append(f"{name} bajo el inset derecho")
        if cy + ch / 2 > ph / 2 - ins["top"] + 0.01:
            errs.append(f"{name} bajo el inset superior")
        if cy - ch / 2 < -ph / 2 + ins["bottom"] - 0.01:
            errs.append(f"{name} bajo el inset inferior")
    if L["vertical"]:
        _, _, cw, ch = L["enemy"]
        e = enemy_vertical_inside(cw, ch)
        if e["ring_r"] * 2 > ch - 4:
            errs.append("anillo de ataque no cabe en la tarjeta")
        if e["col_w"] < 150:
            errs.append(f"columna de datos estrecha {e['col_w']:.0f}")
        if e["status_y"] - 8 < e["line_y"] + 8:
            errs.append("estado y línea se pisan")
        _, _, cw, ch = L["player_card"]
        p = player_vertical_inside(cw, ch)
        if p["chip_w"] < 92:
            errs.append(f"chip estrecho {p['chip_w']:.0f}")
        if p["hp_w"] < 140:
            errs.append(f"píldora de vida estrecha {p['hp_w']:.0f}")
        if p["row1_y"] - 21 < p["row2_y"] + 22:
            errs.append("filas del jugador se pisan")
    else:
        for name in ("enemy", "player_card"):
            _, _, cw, _ = L[name]
            if cw < 88:
                errs.append(f"{name} lateral estrecha {cw:.0f}")
    return L, errs


if __name__ == "__main__":
    bad = 0
    for name, w, h, top, bottom in DEVICES:
        c = cell_size(w, h)
        print(f"\n{name}: celda {cell_030(w,h):.1f} -> {c:.1f} combate, "
              f"{cell_030(w,h,False):.1f} -> {c:.1f} Mina | "
              f"tablero {6*c:.0f}x{8*c:.0f}, panel {6*c+FRAME:.0f}x{8*c+FRAME:.0f}, "
              f"lado {(w-6*c-FRAME)/2:.1f} pt, franja {(h-8*c-FRAME)/2:.1f} pt")
        for g in ("down", "right", "up", "left"):
            L, errs = check(w, h, top, bottom, g)
            e, p = L["enemy"], L["player_card"]
            print(f"  {g:6} pantalla {L['player'][0]:.0f}x{L['player'][1]:.0f} "
                  f"panel {L['panel'][2]:.0f}x{L['panel'][3]:.0f} "
                  f"animal {e[2]:.0f}x{e[3]:.0f} jugador {p[2]:.0f}x{p[3]:.0f}"
                  + ("  !! " + "; ".join(errs) if errs else "  ok"))
            bad += len(errs)
    print("\n" + ("TODO CABE en las 4 gravedades de todos los tamaños."
                  if bad == 0 else f"{bad} PROBLEMAS"))
    raise SystemExit(1 if bad else 0)
