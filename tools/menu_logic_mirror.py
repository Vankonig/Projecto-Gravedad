"""Espejo en Python de ``MenuLogic.swift`` (Borikén 0.8.4, build 16).

Geometría táctil de botones (rectángulo completo), tamaños mínimos
de texto de menú, menú principal limpio, pausa legible, flechas del
Bestiario, hundimiento al tocar, mapa Adventure 083 (un solo
contador amarillo, Back abajo, tabletas de piedra), §6 083
(botones del juego en piedra y marco del portrait de Caona) y
084 (sin placa/sombra negra, menú principal sin iconos ni candado
con Daily oscurecido, mapa centrado sin textos de sombras).
``MainMenuIcon083`` se queda como histórico para ``test_083.py``;
en 084 ya no existe en el Swift. Mismos números
que el Swift; si cambia un número en un sitio, cambia en el otro y
se corre ``python3 tools/test_081.py``, ``test_082.py``,
``test_083.py`` y ``test_084.py``.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MenuHitRect:
    center_x: float
    center_y: float
    width: float
    height: float

    @property
    def min_x(self):
        return self.center_x - self.width / 2

    @property
    def max_x(self):
        return self.center_x + self.width / 2

    @property
    def min_y(self):
        return self.center_y - self.height / 2

    @property
    def max_y(self):
        return self.center_y + self.height / 2

    def contains(self, x, y):
        return self.min_x <= x <= self.max_x and self.min_y <= y <= self.max_y

    def rotated(self, quarter_turns):
        cx, cy = MenuHitGeometry.rotated_point(
            self.center_x, self.center_y, quarter_turns)
        impar = quarter_turns % 2 == 1
        return MenuHitRect(cx, cy,
                           self.height if impar else self.width,
                           self.width if impar else self.height)


class MenuHitGeometry:
    MIN_TOUCH_HEIGHT = 44.0
    MIN_TOUCH_WIDTH = 44.0

    @staticmethod
    def hit_rect(center_x, center_y, width, height):
        return MenuHitRect(center_x, center_y,
                           max(width, MenuHitGeometry.MIN_TOUCH_WIDTH),
                           max(height, MenuHitGeometry.MIN_TOUCH_HEIGHT))

    @staticmethod
    def rotated_point(x, y, quarter_turns):
        q = quarter_turns % 4
        if q == 1:
            return (-y, x)
        if q == 2:
            return (-x, -y)
        if q == 3:
            return (y, -x)
        return (x, y)

    @staticmethod
    def first_hit(x, y, buttons):
        mejor = None
        for name, rect in buttons:
            if rect.contains(x, y):
                area = rect.width * rect.height
                if mejor is None or area <= mejor[1]:
                    mejor = (name, area)
        return mejor[0] if mejor else None


class MenuTextMinimum:
    TITLE_SIZE = 25.0
    DISPLAY_TITLE_SIZE = 32.0
    BUTTON_SIZE = 16.0
    PAUSE_SECONDARY_SIZE = 17.0
    PAUSE_PRIMARY_SIZE = 19.0
    ARROW_GLYPH_SIZE = 36.0
    BODY_SIZE = 14.5
    NOTE_SIZE = 13.5
    MIN_EFFECTIVE_SIZE = 15.0
    MIN_HORIZONTAL_SCALE = 0.80

    @staticmethod
    def horizontal_scale(text_width, button_width, textured, font_size):
        disponible = max(30.0, button_width - (70.0 if textured else 30.0))
        if text_width <= disponible:
            return 1.0
        escala = disponible / text_width
        if escala < MenuTextMinimum.MIN_HORIZONTAL_SCALE:
            return None
        if font_size * escala < MenuTextMinimum.MIN_EFFECTIVE_SIZE:
            return None
        return escala


class MainMenuLayout081:
    BUTTON_NAMES = ["btnPlay", "btnFree", "btnBestiary",
                    "btnDaily", "btnSettings"]
    BUTTON_WIDTH = 248.0
    BUTTON_HEIGHT = 54.0
    BUTTON_STEP = 62.0
    BUTTON_FONT_SIZE = 21.0
    FIRST_BUTTON_Y = 132.0
    PANEL_CONTENT_HEIGHT = 460.0

    @staticmethod
    def button_y(index):
        return (MainMenuLayout081.FIRST_BUTTON_Y
                - index * MainMenuLayout081.BUTTON_STEP)

    @staticmethod
    def hit_rects():
        return [(name, MenuHitGeometry.hit_rect(
                    0, MainMenuLayout081.button_y(i),
                    MainMenuLayout081.BUTTON_WIDTH,
                    MainMenuLayout081.BUTTON_HEIGHT))
                for i, name in enumerate(MainMenuLayout081.BUTTON_NAMES)]


class PauseLayout081:
    PANEL_CONTENT_HEIGHT = 480.0
    TITLE_Y = 222.0
    PRIMARY_NAMES = ["btnResume", "btnRestart", "btnExit"]
    PRIMARY_WIDTH = 248.0
    PRIMARY_HEIGHT = 52.0
    PRIMARY_STEP = 58.0
    PRIMARY_FIRST_Y = 160.0
    SECONDARY_NAMES = ["btnSens", "btnSound", "btnHaptics", "btnCenter"]
    SECONDARY_WIDTH = 248.0
    SECONDARY_HEIGHT = 44.0
    SECONDARY_STEP = 48.0
    SECONDARY_FIRST_Y = -18.0

    @staticmethod
    def primary_y(index):
        return (PauseLayout081.PRIMARY_FIRST_Y
                - index * PauseLayout081.PRIMARY_STEP)

    @staticmethod
    def secondary_y(index):
        return (PauseLayout081.SECONDARY_FIRST_Y
                - index * PauseLayout081.SECONDARY_STEP)

    @staticmethod
    def hit_rects():
        primarios = [(name, MenuHitGeometry.hit_rect(
                        0, PauseLayout081.primary_y(i),
                        PauseLayout081.PRIMARY_WIDTH,
                        PauseLayout081.PRIMARY_HEIGHT))
                     for i, name in enumerate(PauseLayout081.PRIMARY_NAMES)]
        secundarios = [(name, MenuHitGeometry.hit_rect(
                          0, PauseLayout081.secondary_y(i),
                          PauseLayout081.SECONDARY_WIDTH,
                          PauseLayout081.SECONDARY_HEIGHT))
                       for i, name in enumerate(PauseLayout081.SECONDARY_NAMES)]
        return primarios + secundarios


class BestiaryArrowStyle:
    ARROW_DRAWN_SIZE = 56.0
    ARROW_HIT_WIDTH = 64.0
    ARROW_HIT_HEIGHT = 64.0
    ARROW_CENTER_X = 94.0
    BACK_WIDTH = 128.0
    BACK_HEIGHT = 50.0
    BACK_FONT_SIZE = 17.0
    GLYPH_SIZE = 36.0
    GOLD_BORDER_WIDTH = 2.4


class MenuPressFeedback:
    SINK_Y = -2.0
    PRESSED_SCALE = 0.94
    DOWN_SECONDS = 0.05
    UP_SECONDS = 0.14
    ACTION_DELAY_SECONDS = 0.05
    SOUND_RESOURCE = "button-stone"
    SOUND_VOLUME = 0.55


# --- 0.8.2: menús centralizados, título dentro del marco -------------------
@dataclass(frozen=True)
class MenuInnerFrame082:
    top: float
    bottom: float
    left: float
    right: float

    def contains(self, center_x, center_y, width, height):
        return (center_x - width / 2 >= self.left
                and center_x + width / 2 <= self.right
                and center_y - height / 2 >= self.bottom
                and center_y + height / 2 <= self.top)


class MenuPanel082:
    REFERENCE_PLAYER_WIDTH = 390.0
    REFERENCE_PLAYER_HEIGHT = 844.0
    VISUAL_WIDTH_MAX = 331.5
    VISUAL_HEIGHT_MAX = 590.8
    FRAME_SIDE_INSET = 41.75
    CONTENT_HALF_WIDTH = 124.0
    CONTENT_WIDTH = 248.0
    FRAME_VERTICAL_INSET = 64.0
    VISUAL_GROWTH_OVER_CONTENT = 80.0

    @staticmethod
    def visual_height(content_height):
        return min(content_height + MenuPanel082.VISUAL_GROWTH_OVER_CONTENT,
                   MenuPanel082.VISUAL_HEIGHT_MAX)

    @staticmethod
    def inner_frame(content_height):
        half = (MenuPanel082.visual_height(content_height) / 2
                - MenuPanel082.FRAME_VERTICAL_INSET)
        return MenuInnerFrame082(half, -half,
                                 -MenuPanel082.CONTENT_HALF_WIDTH,
                                 MenuPanel082.CONTENT_HALF_WIDTH)


class MenuCentering082:
    CENTER_X = 0.0
    BLOCK_CENTER_Y = 0.0

    @staticmethod
    def row_centers(count, step):
        return [((count - 1) / 2 - i) * step for i in range(count)]

    @staticmethod
    def block_is_centered(top, bottom, content_height):
        frame = MenuPanel082.inner_frame(content_height)
        return (abs(top + bottom) <= 4 and top <= frame.top
                and bottom >= frame.bottom)


class MenuTextWidth082:
    TEXTURED_BUTTON_USABLE_WIDTH = 178.0

    @staticmethod
    def estimated_georgia_bold_width(text, font_size):
        em = 0.0
        for ch in text:
            if ch == " ":
                em += 0.25
            elif ch in ":.":
                em += 0.28
            elif ch in "?!":
                em += 0.50
            elif ch in "¿¡":
                em += 0.40
            elif ch in "-()":
                em += 0.36
            elif ch in "iljtfI":
                em += 0.32
            elif ch == "r":
                em += 0.38
            elif ch in "mw":
                em += 0.85
            else:
                em += 0.72 if ch.isupper() else 0.53
        return em * font_size

    @staticmethod
    def fits_in_248_button(text, font_size):
        return (MenuTextWidth082.estimated_georgia_bold_width(text, font_size)
                <= MenuTextWidth082.TEXTURED_BUTTON_USABLE_WIDTH)


class MainMenuLayout082:
    HAS_TITLE = False
    BUTTON_NAMES = MainMenuLayout081.BUTTON_NAMES
    BUTTON_WIDTH = 248.0
    BUTTON_HEIGHT = 54.0
    BUTTON_STEP = 62.0
    BUTTON_FONT_SIZE = 21.0
    PANEL_CONTENT_HEIGHT = 460.0
    RECORD_Y = -178.0
    RECORD_FONT_SIZE = 14.5

    @staticmethod
    def button_y(index):
        return MenuCentering082.row_centers(5, MainMenuLayout082.BUTTON_STEP)[index]

    @staticmethod
    def hit_rects():
        return [(name, MenuHitGeometry.hit_rect(
                    0, MainMenuLayout082.button_y(i),
                    MainMenuLayout082.BUTTON_WIDTH,
                    MainMenuLayout082.BUTTON_HEIGHT))
                for i, name in enumerate(MainMenuLayout082.BUTTON_NAMES)]


class SettingsLayout082:
    PANEL_CONTENT_HEIGHT = 510.0
    TITLE_Y = 173.0
    TITLE_FONT_SIZE = 32.0
    BUTTON_SLOTS = ["btnSound", "btnHaptics", "btnSens",
                    "btnLanguage", "btnDeveloper", "btnMenu"]
    BUTTON_WIDTH = 248.0
    BUTTON_HEIGHT = 48.0
    BUTTON_STEP = 56.0
    BUTTON_FONT_SIZE = 17.0
    WIPE_CONFIRM_FONT_SIZE = 16.0
    FIRST_BUTTON_Y = 112.0
    HAS_BOTTOM_NOTE = False
    DELETE_BUTTON_COUNT = 1

    @staticmethod
    def button_y(index):
        return (SettingsLayout082.FIRST_BUTTON_Y
                - index * SettingsLayout082.BUTTON_STEP)

    @staticmethod
    def hit_rects():
        return [(name, MenuHitGeometry.hit_rect(
                    0, SettingsLayout082.button_y(i),
                    SettingsLayout082.BUTTON_WIDTH,
                    SettingsLayout082.BUTTON_HEIGHT))
                for i, name in enumerate(SettingsLayout082.BUTTON_SLOTS)]


class BestiaryLayout082:
    PANEL_CONTENT_HEIGHT = 510.0
    TITLE_Y = 192.0
    TITLE_FONT_SIZE = 30.0
    PAGE_Y = 164.0
    PORTRAIT_Y = 104.0
    PORTRAIT_D = 72.0
    PORTRAIT_CENTER_X = 62.0
    NAME_Y = 28.0
    FRAGMENT_Y = 4.0
    INFO_Y = -30.0
    TRICK_Y = -66.0
    HINT_Y = -94.0
    SUN_ROW_Y = -124.0
    FRAGMENTS_Y = -154.0
    NAV_ROW_Y = -190.0
    ARROW_DRAWN_SIZE = 56.0
    ARROW_HIT_WIDTH = 64.0
    ARROW_HIT_HEIGHT = 64.0
    ARROW_CENTER_X = 94.0
    MENU_WIDTH = 128.0
    MENU_HEIGHT = 50.0
    MENU_FONT_SIZE = 17.0


class PauseLayout082:
    PANEL_CONTENT_HEIGHT = 510.0
    TITLE_Y = 186.0
    TITLE_FONT_SIZE = 34.0
    PRIMARY_NAMES = PauseLayout081.PRIMARY_NAMES
    PRIMARY_WIDTH = 248.0
    PRIMARY_HEIGHT = 52.0
    PRIMARY_STEP = 58.0
    PRIMARY_FIRST_Y = 128.0
    SECONDARY_NAMES = PauseLayout081.SECONDARY_NAMES
    SECONDARY_WIDTH = 248.0
    SECONDARY_HEIGHT = 44.0
    SECONDARY_STEP = 48.0
    SECONDARY_FIRST_Y = -46.0

    @staticmethod
    def primary_y(index):
        return (PauseLayout082.PRIMARY_FIRST_Y
                - index * PauseLayout082.PRIMARY_STEP)

    @staticmethod
    def secondary_y(index):
        return (PauseLayout082.SECONDARY_FIRST_Y
                - index * PauseLayout082.SECONDARY_STEP)

    @staticmethod
    def hit_rects():
        primarios = [(name, MenuHitGeometry.hit_rect(
                        0, PauseLayout082.primary_y(i),
                        PauseLayout082.PRIMARY_WIDTH,
                        PauseLayout082.PRIMARY_HEIGHT))
                     for i, name in enumerate(PauseLayout082.PRIMARY_NAMES)]
        secundarios = [(name, MenuHitGeometry.hit_rect(
                          0, PauseLayout082.secondary_y(i),
                          PauseLayout082.SECONDARY_WIDTH,
                          PauseLayout082.SECONDARY_HEIGHT))
                       for i, name in enumerate(PauseLayout082.SECONDARY_NAMES)]
        return primarios + secundarios


class LanguageLayout082:
    PANEL_CONTENT_HEIGHT = 340.0
    TITLE_ES_Y = 91.0
    TITLE_EN_Y = 55.0
    TITLE_FONT_SIZE = 24.0
    BUTTON_WIDTH = 248.0
    BUTTON_HEIGHT = 58.0
    BUTTON_STEP = 74.0
    BUTTON_FONT_SIZE = 24.0
    FIRST_BUTTON_Y = -3.0

    @staticmethod
    def button_y(index):
        return (LanguageLayout082.FIRST_BUTTON_Y
                - index * LanguageLayout082.BUTTON_STEP)


class DifficultyLayout082:
    PANEL_CONTENT_HEIGHT = 500.0
    PORTRAIT_Y = 176.0
    PORTRAIT_D = 58.0
    TITLE_Y = 116.0
    SUBTITLE_Y = 90.0
    CHECKS_Y = 64.0
    BUTTON_WIDTH = 248.0
    BUTTON_HEIGHT = 52.0
    BUTTON_STEP = 60.0
    BUTTON_FONT_SIZE = 20.0
    FIRST_BUTTON_Y = 18.0
    NOTE_Y = -148.0
    BACK_WIDTH = 160.0
    BACK_HEIGHT = 48.0
    BACK_FONT_SIZE = 17.0
    BACK_Y = -198.0

    @staticmethod
    def button_y(index):
        return (DifficultyLayout082.FIRST_BUTTON_Y
                - index * DifficultyLayout082.BUTTON_STEP)


class MapLayout082:
    PANEL_CONTENT_HEIGHT = 510.0
    HEADER_Y = 204.0
    BACK_WIDTH = 104.0
    BACK_HEIGHT = 44.0
    BACK_FONT_SIZE = 16.0
    BACK_CENTER_X = -72.0
    TITLE_CENTER_X = 58.0
    TITLE_FONT_SIZE = 24.0
    SHADOWS_Y = 174.0
    ROWS_TOP_Y = 160.0
    EXPANDED_ROW_HEIGHT = 186.0
    CLOSED_ROW_HEIGHT = 48.0
    ROW_GAP = 3.0
    ROW_WIDTH = 248.0


class VictoryLayout082:
    PANEL_CONTENT_HEIGHT = 510.0
    TITLE_Y = 196.0
    TITLE_FONT_SIZE = 34.0
    CHECK_Y = 140.0
    CHECK_SIZE = 80.0
    PORTRAIT_Y = 48.0
    PORTRAIT_D = 84.0
    FREED_Y = -28.0
    FRAGMENT_Y = -60.0
    THREAT_Y = -90.0
    PRIMARY_Y = -140.0
    PRIMARY_WIDTH = 248.0
    PRIMARY_HEIGHT = 52.0
    PAIR_Y = -194.0
    PAIR_WIDTH = 120.0
    PAIR_HEIGHT = 48.0
    PAIR_CENTER_X = 64.0
    PAIR_FONT_SIZE = 16.0


class DefeatLayout082:
    PANEL_CONTENT_HEIGHT = 510.0
    TITLE_Y = 162.0
    TITLE_FONT_SIZE = 25.0
    PORTRAIT_Y = 68.0
    PORTRAIT_D = 84.0
    NAME_Y = -16.0
    NAME_FONT_SIZE = 19.0
    RETRY_Y = -80.0
    RETRY_WIDTH = 248.0
    RETRY_HEIGHT = 52.0
    MAP_Y = -144.0
    MAP_WIDTH = 160.0
    MAP_HEIGHT = 48.0
    ENCOURAGEMENT_Y = -176.0


class LevelIntroLayout082:
    PANEL_CONTENT_HEIGHT = 510.0
    PLACE_Y = 206.0
    NAME_Y = 180.0
    PORTRAIT_Y = 102.0
    PORTRAIT_D = 92.0
    SEAL_Y = 18.0
    MYSTERY_Y = -14.0
    SUN_ROW_Y = -52.0
    NUMBERS_Y_FIRST_NODE = -86.0
    NUMBERS_Y = -52.0
    START_Y = -134.0
    START_WIDTH = 248.0
    START_HEIGHT = 54.0
    MAP_Y = -190.0
    MAP_WIDTH = 150.0
    MAP_HEIGHT = 48.0


class GameOverLayout082:
    PANEL_CONTENT_HEIGHT = 340.0
    TITLE_Y = 119.0
    TITLE_FONT_SIZE = 26.0
    POINTS_Y = 71.0
    CHAIN_Y = 31.0
    RECORD_Y = 3.0
    AGAIN_Y = -53.0
    AGAIN_WIDTH = 248.0
    AGAIN_HEIGHT = 52.0
    HOME_Y = -109.0
    HOME_WIDTH = 248.0
    HOME_HEIGHT = 48.0


# --- 0.8.3: mapa Adventure sin contadores por animal ----------------------
class MapLayout083:
    PANEL_CONTENT_HEIGHT = 510.0
    TITLE_CENTER_X = 0.0
    TITLE_Y = 208.0
    TITLE_FONT_SIZE = 28.0
    SHADOWS_CENTER_X = 0.0
    SHADOWS_Y = 178.0
    SHADOWS_FONT_SIZE = 15.5
    HAS_SEGMENT_COUNTERS = False
    ROWS_TOP_Y = 164.0
    EXPANDED_ROW_HEIGHT = 176.0
    CLOSED_ROW_HEIGHT = 40.0
    ROW_GAP = 3.0
    ROW_WIDTH = 248.0
    ROWS_TOTAL_HEIGHT = 348.0
    ROWS_BOTTOM_Y = -184.0
    BACK_WIDTH = 160.0
    BACK_HEIGHT = 40.0
    BACK_FONT_SIZE = 17.0
    BACK_CENTER_X = 0.0
    BACK_Y = -208.0
    BACK_TEXTURE = "boton-piedra"
    BLOCK_TOP_Y = 222.0
    BLOCK_BOTTOM_Y = -228.0
    # Tramo expandido (relativo al centro de la fila, ±88)
    EXPANDED_MEDALLION_D = 44.0
    EXPANDED_FRAME_WIDTH = 75.0
    EXPANDED_FRAME_HEIGHT = 66.0
    EXPANDED_MEDALLION_X = -84.0
    EXPANDED_MEDALLION_Y = 50.0
    EXPANDED_LOCKED_ALPHA = 0.55
    EXPANDED_LOCK_SIZE = 16.0
    HAS_CHECK_BADGE_ON_FRAME = False
    EXPANDED_NAME_CENTER_X = 42.0
    EXPANDED_NAME_Y = 68.0
    EXPANDED_NAME_FONT_SIZE = 16.5
    EXPANDED_BOSS_CHECKS_CENTER_X = 42.0
    EXPANDED_BOSS_CHECKS_Y = 42.0
    EXPANDED_BOSS_CHECK_SIZE = 18.0
    EXPANDED_BOSS_CHECK_GAP = 6.0
    TABLET_WIDTH = 46.0
    TABLET_HEIGHT = 40.0
    TABLET_COLUMN_XS = [-98.0, -49.0, 0.0, 49.0, 98.0]
    TABLET_ROW_YS = [8.0, -34.0]
    TABLET_NUMBER_FONT_SIZE = 13.0
    TABLET_NUMBER_Y = 8.0
    TABLET_LOCK_SIZE = 15.0
    TABLET_CHECKS_Y = -11.0
    TABLET_CHECK_SIZE = 13.0
    TABLET_CHECK_GAP = 1.0
    TABLET_HIT_WIDTH = 46.0
    TABLET_HIT_HEIGHT = 44.0
    EXPANDED_BOTTOM_Y = -72.0
    BOSS_NEEDS_FONT_SIZE = 13.5
    CHALLENGE_WIDTH = 228.0
    CHALLENGE_HEIGHT = 36.0
    CHALLENGE_FONT_SIZE = 16.0
    CHALLENGE_Y = -70.0
    # Tramo cerrado (alto 40, relativo al centro)
    CLOSED_MEDALLION_D = 24.0
    CLOSED_FRAME_WIDTH = 41.0
    CLOSED_FRAME_HEIGHT = 36.0
    CLOSED_MEDALLION_X = -100.0
    CLOSED_MEDALLION_Y = 0.0
    CLOSED_LOCK_SIZE = 16.0
    CLOSED_NAME_LEFT_X = -74.0
    CLOSED_NAME_Y = 0.0
    CLOSED_NAME_FONT_SIZE = 15.5
    CLOSED_NAME_MAX_WIDTH = 137.0
    CLOSED_BOSS_CHECKS_CENTER_X = 94.0
    CLOSED_BOSS_CHECKS_Y = 0.0
    CLOSED_BOSS_CHECK_SIZE = 16.0
    CLOSED_BOSS_CHECK_GAP = 3.0



class MainMenuIcon083:
    # Pares botón -> icono en orden de menú: brújula/pico/huella/
    # sol/engranaje. Icono dentro del botón de 248 y de su hit box.
    ICON_BY_BUTTON = [("btnPlay", "compass"), ("btnFree", "pick"),
                      ("btnBestiary", "paw"), ("btnDaily", "sun"),
                      ("btnSettings", "gear")]
    ICON_CENTER_X = -88.0
    ICON_RADIUS = 16.0
    LABEL_SHIFT_X = 14.0


# --- 0.8.3 §6: botones del juego en piedra + marco de Caona --------------
class GameButtonStyle083:
    # Medallón de piedra tallada para btnCCW/btnCW/btnPause: mismo
    # radio dibujado e hit 48x48 de siempre, filo de oro grueso
    # (3 > 2.2 del circulito plano viejo), anillo interior,
    # rombitos arriba/abajo y glifo dorado grande en btnInner.
    # btnLine (+LÍNEA, solo Mina) sigue losa de piedra 92x44.
    BUTTON_NAMES = ["btnCCW", "btnCW", "btnPause"]
    DRAWN_RADIUS = 21.0
    HIT_WIDTH = 48.0
    HIT_HEIGHT = 48.0
    GOLD_BORDER_WIDTH = 3.0
    INNER_RING_RADIUS = 17.5
    INNER_RING_WIDTH = 1.2
    GLYPH_SIZE = 21.0
    DIAMOND_SIZE = 6.0
    DIAMOND_OFFSET_Y = 18.5
    SHADOW_OFFSET_Y = -3.0
    LINE_BUTTON_WIDTH = 92.0
    LINE_BUTTON_HEIGHT = 44.0
    LINE_BUTTON_FONT_SIZE = 16.0

    @staticmethod
    def hit_rect(center_x, center_y):
        return MenuHitGeometry.hit_rect(
            center_x, center_y,
            GameButtonStyle083.HIT_WIDTH, GameButtonStyle083.HIT_HEIGHT)


class CaonaFrame083:
    # Tableta arqueada de piedra detrás del portrait de Caona
    # (arte y 3 reacciones intactos, marco en caonaWrap detrás de
    # caonaReactNode): proporciones respecto al portrait, escala
    # vía setCaonaPortraitSize en los 4 sitios (44 combate
    # vertical, 56 lateral, 52/56 Mina) creciendo ~5-6pt por
    # lado y nunca más de 7.
    PORTRAIT_SIZES = [44.0, 56.0, 52.0, 56.0]
    FRAME_WIDTH_RATIO = 1.22
    FRAME_HEIGHT_RATIO = 1.24
    MAX_GROWTH_PER_SIDE = 7.0
    GOLD_BORDER_RATIO = 0.045
    INNER_RING_RADIUS_RATIO = 0.54
    INNER_RING_WIDTH_RATIO = 0.025
    DISC_RADIUS_RATIO = 0.06
    DISC_CENTER_Y_RATIO = 0.55
    DIAMOND_DIAGONAL_RATIO = 0.11
    DIAMOND_CENTER_X_RATIO = 0.55
    PLINTH_WIDTH_RATIO = 0.92
    PLINTH_HEIGHT_RATIO = 0.12
    PLINTH_CENTER_Y_RATIO = -0.56

    @staticmethod
    def frame_size(portrait_size):
        return (portrait_size * CaonaFrame083.FRAME_WIDTH_RATIO,
                portrait_size * CaonaFrame083.FRAME_HEIGHT_RATIO)

    @staticmethod
    def growth_per_side(portrait_size):
        ancho, alto = CaonaFrame083.frame_size(portrait_size)
        return ((ancho - portrait_size) / 2,
                (alto - portrait_size) / 2)


# --- 0.8.4: sin sombra negra, menú sin iconos, mapa centrado -------------
class MenuShadow084:
    # Sin placa/sombra negra detrás de panel, botones, flechas,
    # medallones del juego ni marco de Caona: no queda ningún
    # nodo `piedraSombra` en GameScene.swift ni en
    # GameSceneMenus.swift.
    HAS_BLACK_BACKING = False


class MainMenuLayout084:
    # Menú principal sin iconitos y sin candado: etiqueta centrada
    # (desplazamiento 0). Daily bloqueado se ve más oscuro (alfa
    # 0.55) y al tocarlo suena locked-stone sin entrar.
    HAS_ICONS = False
    HAS_DAILY_LOCK = False
    DAILY_LOCKED_ALPHA = 0.55
    LABEL_SHIFT_X = 0.0


class MapLayout084:
    PANEL_CONTENT_HEIGHT = 510.0
    TITLE_CENTER_X = 0.0
    TITLE_Y = 210.0
    TITLE_FONT_SIZE = 28.0
    HAS_SHADOWS_COUNTER = False
    HAS_BOSS_NEEDS_TEXT = False
    ROWS_TOP_Y = 184.0
    EXPANDED_ROW_HEIGHT = 184.0
    CLOSED_ROW_HEIGHT = 40.0
    ROW_GAP = 3.0
    ROW_WIDTH = 248.0
    ROWS_TOTAL_HEIGHT = 356.0
    ROWS_BOTTOM_Y = -172.0
    BACK_WIDTH = 160.0
    BACK_HEIGHT = 40.0
    BACK_FONT_SIZE = 17.0
    BACK_CENTER_X = 0.0
    BACK_Y = -202.0
    BLOCK_TOP_Y = 224.0
    BLOCK_BOTTOM_Y = -222.0
    # Tramo expandido (relativo al centro de la fila, ±92)
    EXPANDED_MEDALLION_D = 36.0
    EXPANDED_FRAME_WIDTH = 61.0
    EXPANDED_FRAME_HEIGHT = 54.0
    EXPANDED_MEDALLION_X = -81.0
    EXPANDED_MEDALLION_Y = 62.0
    EXPANDED_LOCKED_ALPHA = 0.55
    EXPANDED_LOCK_SIZE = 16.0
    EXPANDED_NAME_CENTER_X = 36.5
    EXPANDED_NAME_Y = 74.0
    EXPANDED_NAME_FONT_SIZE = 16.5
    EXPANDED_NAME_MAX_WIDTH = 150.0
    EXPANDED_BOSS_CHECKS_CENTER_X = 36.5
    EXPANDED_BOSS_CHECKS_Y = 48.0
    EXPANDED_BOSS_CHECK_SIZE = 18.0
    EXPANDED_BOSS_CHECK_GAP = 6.0
    HEADER_GROUP_LEFT_X = -111.5
    HEADER_GROUP_RIGHT_X = 111.5
    TABLET_WIDTH = 46.0
    TABLET_HEIGHT = 40.0
    TABLET_COLUMN_XS = [-98.0, -49.0, 0.0, 49.0, 98.0]
    TABLET_ROW_YS = [6.0, -38.0]
    TABLET_NUMBER_FONT_SIZE = 13.0
    TABLET_NUMBER_Y = 8.0
    TABLET_LOCK_SIZE = 15.0
    TABLET_CHECKS_Y = -11.0
    TABLET_CHECK_SIZE = 13.0
    TABLET_CHECK_GAP = 1.0
    TABLET_HIT_WIDTH = 46.0
    TABLET_HIT_HEIGHT = 44.0
    EXPANDED_BOTTOM_Y = -76.0
    CHALLENGE_WIDTH = 228.0
    CHALLENGE_HEIGHT = 32.0
    CHALLENGE_FONT_SIZE = 16.0
    CHALLENGE_Y = -76.0
    # Tramo cerrado (alto 40, relativo al centro)
    CLOSED_MEDALLION_D = 24.0
    CLOSED_FRAME_WIDTH = 41.0
    CLOSED_FRAME_HEIGHT = 36.0
    CLOSED_MEDALLION_X = -101.0
    CLOSED_MEDALLION_Y = 0.0
    CLOSED_LOCK_SIZE = 16.0
    CLOSED_NAME_CENTER_X = -5.5
    CLOSED_NAME_Y = 0.0
    CLOSED_NAME_FONT_SIZE = 15.5
    CLOSED_NAME_MAX_WIDTH = 130.0
    CLOSED_BOSS_CHECKS_CENTER_X = 94.5
    CLOSED_BOSS_CHECKS_Y = 0.0
    CLOSED_BOSS_CHECK_SIZE = 16.0
    CLOSED_BOSS_CHECK_GAP = 3.0
    CLOSED_GROUP_LEFT_X = -121.5
    CLOSED_GROUP_RIGHT_X = 121.5


class MapLayout085:
    # 0.8.5: título 26 pt en y=192 (techo ~210, aire hasta el
    # filo 231), filas desde 168 (expandida 180, cerradas 38,
    # hueco 2, fondo -172), Back y=-202. Sin bolitas en el mapa
    # (checks solo en dificultad); número/candado centrado y=0.
    PANEL_CONTENT_HEIGHT = 510.0
    INNER_TOP_Y = 231.0
    INNER_HALF_WIDTH = 124.0
    TITLE_CENTER_X = 0.0
    TITLE_Y = 186.0
    TITLE_FONT_SIZE = 26.0
    TITLE_TOP_Y = 204.0
    TITLE_BOTTOM_Y = 168.0
    HAS_SHADOWS_COUNTER = False
    HAS_BOSS_NEEDS_TEXT = False
    HAS_CHECKS_ON_MAP = False
    HAS_TABLET_CHECKS = False
    HAS_BOSS_CHECKS_ON_MAP = False
    CHECKS_ONLY_IN_DIFFICULTY = True
    ROWS_TOP_Y = 162.0
    EXPANDED_ROW_HEIGHT = 180.0
    CLOSED_ROW_HEIGHT = 38.0
    ROW_GAP = 2.0
    ROW_WIDTH = 248.0
    ROWS_TOTAL_HEIGHT = 340.0
    ROWS_BOTTOM_Y = -178.0
    BACK_WIDTH = 160.0
    BACK_HEIGHT = 40.0
    BACK_FONT_SIZE = 17.0
    BACK_CENTER_X = 0.0
    BACK_Y = -202.0
    BLOCK_TOP_Y = 210.0
    BLOCK_BOTTOM_Y = -222.0
    EXPANDED_MEDALLION_D = 36.0
    EXPANDED_FRAME_WIDTH = 61.0
    EXPANDED_FRAME_HEIGHT = 54.0
    EXPANDED_MEDALLION_X = -81.0
    EXPANDED_MEDALLION_Y = 58.0
    EXPANDED_LOCKED_ALPHA = 0.55
    EXPANDED_LOCK_SIZE = 16.0
    EXPANDED_NAME_CENTER_X = 36.5
    EXPANDED_NAME_Y = 58.0
    EXPANDED_NAME_FONT_SIZE = 16.5
    EXPANDED_NAME_MAX_WIDTH = 150.0
    HEADER_GROUP_LEFT_X = -111.5
    HEADER_GROUP_RIGHT_X = 111.5
    TABLET_WIDTH = 46.0
    TABLET_HEIGHT = 40.0
    TABLET_COLUMN_XS = [-98.0, -49.0, 0.0, 49.0, 98.0]
    TABLET_ROW_YS = [6.0, -36.0]
    TABLET_NUMBER_FONT_SIZE = 15.0
    TABLET_NUMBER_X = 0.0
    TABLET_NUMBER_Y = 0.0
    TABLET_LOCK_SIZE = 17.0
    TABLET_HIT_WIDTH = 46.0
    TABLET_HIT_HEIGHT = 42.0
    EXPANDED_BOTTOM_Y = -74.0
    CHALLENGE_WIDTH = 228.0
    CHALLENGE_HEIGHT = 28.0
    CHALLENGE_FONT_SIZE = 16.0
    CHALLENGE_Y = -74.0
    CLOSED_MEDALLION_D = 24.0
    CLOSED_FRAME_WIDTH = 41.0
    CLOSED_FRAME_HEIGHT = 36.0
    CLOSED_MEDALLION_X = -91.0
    CLOSED_MEDALLION_Y = 0.0
    CLOSED_LOCK_SIZE = 16.0
    CLOSED_NAME_CENTER_X = 26.5
    CLOSED_NAME_Y = 0.0
    CLOSED_NAME_FONT_SIZE = 15.5
    CLOSED_NAME_MAX_WIDTH = 170.0
    CLOSED_GROUP_LEFT_X = -111.5
    CLOSED_GROUP_RIGHT_X = 111.5


class PauseStone085:
    BUTTON_NAMES = ["btnPause"]
    HAS_TURN_BUTTONS = False
    GRAVITY_FROM_SENSOR_ONLY = True
    DRAWN_RADIUS = 23.0
    HIT_WIDTH = 52.0
    HIT_HEIGHT = 52.0
    GOLD_BORDER_WIDTH = 3.5
    INNER_RING_RADIUS = 19.0
    INNER_RING_WIDTH = 1.4
    GLYPH_SIZE = 22.0
    DIAMOND_SIZE = 6.5
    DIAMOND_OFFSET_Y = 20.0


class CaonaFrame085:
    GOLD_BORDER_RATIO = 0.06
    INNER_RING_WIDTH_RATIO = 0.035
    DISC_RADIUS_RATIO = 0.07


class MapBorder085:
    NORMAL_BORDER = "verde"
    HARD_BORDER = "rojo"
    CHAOS_BORDER = "dorado"
    CHAOS_INNER_VIOLET = True
    CHAOS_SOFT_GLOW = True

    @staticmethod
    def best_difficulty(normal_done, hard_done, chaos_done):
        if chaos_done:
            return "chaos"
        if hard_done:
            return "hard"
        if normal_done:
            return "normal"
        return None


class DifficultyLayout086:
    """0.8.6: título «Sombras»/«Shadows» centrado dentro del
    recuadro; opciones no disponibles sin candado, alfa 0,55."""
    TITLE_CENTER_X = 0.0
    TITLE_FONT_SIZE = 23.0
    TITLE_LONG_FONT_SIZE = 19.0
    TITLE_LONG_THRESHOLD = 16
    TITLE_MAX_WIDTH = 248.0
    HAS_LOCK_ON_LOCKED_OPTION = False
    LOCKED_OPTION_ALPHA = 0.55
    UNLOCKED_OPTION_ALPHA = 1.0


class PauseTablet086:
    """0.8.6: pausa tableta rectangular de piedra, sin círculo."""
    HAS_CIRCLE = False
    HAS_RING = False
    WIDTH = 52.0
    HEIGHT = 44.0
    CORNER_RADIUS = 8.0
    GOLD_BORDER_WIDTH = 2.6
    INNER_INSET = 4.0
    INNER_CORNER_RADIUS = 5.0
    GLYPH_SIZE = 20.0


class DifficultyBorder086:
    NORMAL_BORDER = "verde"
    HARD_BORDER = "rojo"
    CHAOS_BORDER = "dorado"
    CHAOS_INNER_VIOLET = True
    INNER_INSET = 4.0
    INNER_CORNER_RADIUS = 9.0
    INNER_LINE_WIDTH = 1.8


class VictoryLayout087:
    """0.8.7: victoria limpia, solo lo esencial centrado dentro
    del marco (±231 x ±124); Map/Replay en textura monumental."""
    PANEL_CONTENT_HEIGHT = 510.0
    INNER_HALF_HEIGHT = 231.0
    INNER_HALF_WIDTH = 124.0
    TITLE_Y = 186.0
    TITLE_FONT_SIZE = 32.0
    CHECK_Y = 122.0
    CHECK_SIZE = 80.0
    PORTRAIT_Y = 12.0
    PORTRAIT_D = 84.0
    PORTRAIT_FRAME_WIDTH = 142.296
    PORTRAIT_FRAME_HEIGHT = 126.504
    PORTRAIT_CENTER_X = -45.0
    HEART_CENTER_X = 80.0
    HEART_SIZE = 72.0
    NAME_Y = -68.0
    NAME_FONT_SIZE = 19.0
    FRAGMENT_Y = -96.0
    FRAGMENT_FONT_SIZE = 16.0
    HAS_FREED_LINE = False
    HAS_NODE_COUNTER_LINE = False
    HAS_THREAT_LINE = False
    PRIMARY_Y = -134.0
    PRIMARY_WIDTH = 248.0
    PRIMARY_HEIGHT = 52.0
    PRIMARY_FONT_SIZE = 18.0
    PAIR_Y = -196.0
    PAIR_WIDTH = 120.0
    PAIR_HEIGHT = 52.0
    PAIR_CENTER_X = 64.0
    PAIR_FONT_SIZE = 17.0
    PAIR_USES_STONE_TEXTURE = True
    PAIR_HAS_DRAWN_DIAMONDS = False
    PAIR_TEXT_MAX_WIDTH = 72.0


class PauseTablet087:
    """0.8.7: pausa iluminada y centrada, sin círculo ni anillo;
    piedra clara, filo de oro vivo y barras ❚❚ sólidas."""
    HAS_CIRCLE = False
    HAS_RING = False
    WIDTH = 52.0
    HEIGHT = 44.0
    CORNER_RADIUS = 8.0
    FILL_RED = 96.0
    FILL_GREEN = 80.0
    FILL_BLUE = 58.0
    GOLD_BORDER_WIDTH = 3.2
    GOLD_BORDER_ALPHA = 1.0
    INNER_INSET = 4.0
    INNER_CORNER_RADIUS = 5.0
    INNER_BORDER_ALPHA = 0.75
    INNER_BORDER_WIDTH = 1.4
    BAR_WIDTH = 6.0
    BAR_HEIGHT = 20.0
    BAR_GAP = 6.0
    BAR_CENTER_X = 6.0
    BAR_CORNER_RADIUS = 2.0
    GLYPH_RED = 255.0
    GLYPH_GREEN = 214.0
    GLYPH_BLUE = 92.0
    ALPHA = 1.0
    Z_POSITION = 6.0


class LevelIntroLayout088:
    """0.8.8: previa centrada, sin encabezado de tramo ni info
    de velocidad; nombre+portrait conjunto centrado en x=0."""
    PANEL_CONTENT_HEIGHT = 510.0
    INNER_HALF_HEIGHT = 231.0
    INNER_HALF_WIDTH = 124.0
    NAME_CENTER_X = 0.0
    NAME_Y = 186.0
    NAME_FONT_SIZE = 26.0
    PORTRAIT_CENTER_X = 0.0
    PORTRAIT_Y = 98.0
    PORTRAIT_D = 92.0
    SEAL_Y = 4.0
    MYSTERY_Y = -26.0
    SUN_ROW_Y = -60.0
    START_Y = -128.0
    START_WIDTH = 248.0
    START_HEIGHT = 54.0
    MAP_Y = -190.0
    MAP_WIDTH = 150.0
    MAP_HEIGHT = 48.0
    HAS_PLACE_HEADER = False
    HAS_SPEED_INFO = False


class BestiaryLayout088:
    """0.8.8: Bestiario centrado sin solapes, filas con hueco
    para el alto envuelto de dato (3 líneas) y pista (2)."""
    PANEL_CONTENT_HEIGHT = 510.0
    INNER_HALF_HEIGHT = 231.0
    INNER_HALF_WIDTH = 124.0
    TITLE_Y = 196.0
    TITLE_FONT_SIZE = 30.0
    PAGE_Y = 170.0
    PORTRAIT_Y = 112.0
    PORTRAIT_D = 72.0
    PORTRAIT_CENTER_X = 62.0
    NAME_Y = 36.0
    FRAGMENT_Y = 14.0
    INFO_Y = -22.0
    INFO_MAX_LINES = 3
    TRICK_Y = -66.0
    HINT_Y = -102.0
    HINT_MAX_LINES = 2
    SUN_ROW_Y = -138.0
    FRAGMENTS_Y = -164.0
    NAV_ROW_Y = -198.0
    ARROW_DRAWN_SIZE = 56.0
    ARROW_HIT_WIDTH = 64.0
    ARROW_HIT_HEIGHT = 64.0
    ARROW_CENTER_X = 94.0
    MENU_WIDTH = 128.0
    MENU_HEIGHT = 50.0
    MENU_FONT_SIZE = 17.0


# --- 0.9.0 «Caona despierta» (espejo de MenuLogic.swift) ---
class ChaosGold090:
    NORMAL_BORDER = "verde"
    HARD_BORDER = "rojo"
    CHAOS_BORDER = "dorado"
    CHAOS_INNER_VIOLET = False
    CORNER_CHECKS = False
    CHECKS_ROW_ABOVE = True
    LIBERATED_GREEN_SHADOW = False
    NORMAL_TABLET_GREEN_BORDER = True


class EnemyHPBarGeometry090:
    @staticmethod
    def inner_width(pill_width):
        return max(4.0, pill_width - 4)

    @staticmethod
    def fill_width(pill_width, fraction):
        return EnemyHPBarGeometry090.inner_width(pill_width) * min(1.0, max(0.0, fraction))

    @staticmethod
    def fill_left_x(pill_width):
        return -EnemyHPBarGeometry090.inner_width(pill_width) / 2

    @staticmethod
    def quarter_mark_x(pill_width, quarter):
        iw = EnemyHPBarGeometry090.inner_width(pill_width)
        return -iw / 2 + iw * max(1, min(3, quarter)) / 4

    @staticmethod
    def crystal_lit(quarter, quarters_remaining):
        return quarters_remaining > quarter


class MainMenuLayout090:
    # Parte 3: 6 botones con Diario/Journal, sin iconos.
    BUTTON_NAMES = ("btnPlay", "btnFree", "btnJournal",
                    "btnDaily", "btnSettings")
    BUTTON_WIDTH = 248.0
    BUTTON_HEIGHT = 50.0
    BUTTON_STEP = 58.0
    BUTTON_FONT_SIZE = 20.0
    PANEL_CONTENT_HEIGHT = 510.0
    RECORD_Y = -168.0

    @staticmethod
    def button_y(index):
        n = len(MainMenuLayout090.BUTTON_NAMES)
        return ((n - 1) / 2 - index) * MainMenuLayout090.BUTTON_STEP


class JournalLayout090:
    PANEL_CONTENT_HEIGHT = 510.0
    TITLE_Y = 186.0
    TAB_Y = 146.0
    TAB_WIDTH = 58.0
    TAB_HEIGHT = 38.0
    TAB_GAP = 4.0
    PORTRAIT_Y = 78.0
    PORTRAIT_D = 64.0
    ANIMAL_PORTRAIT_D = 58.0
    ANIMAL_PORTRAIT_CENTER_X = 60.0
    GEM_ART_SIZE = 88.0
    NAME_Y = 14.0
    FRAGMENT_Y = -8.0
    INFO_Y = -52.0
    EXTRA_Y = -112.0
    FRAGMENTS_Y = -152.0
    NAV_ROW_Y = -198.0
    ARROW_CENTER_X = 94.0
    MENU_WIDTH = 128.0
    MENU_HEIGHT = 50.0

    @staticmethod
    def tab_x(index):
        return (index - 1.5) * (JournalLayout090.TAB_WIDTH
                                + JournalLayout090.TAB_GAP)


class ShadowPortrait096:
    # 0.9.6: un solo portrait circular por dificultad, sin
    # círculos solapados ni bordes/halos violetas añadidos.
    IMAGE_BY_DIFFICULTY = {
        "normal": "sombra-negra",
        "hard": "sombra-duo-hard",
        "chaos": "sombra-fusion-caos",
    }
    PREVIEW_SIDE = 140.0
    DIFFICULTY_SIDE = 84.0
    VICTORY_SIDE = 110.0
    DEFEAT_SIDE = 128.0
    JOURNAL_SIDE = 68.0
    JOURNAL_Y = 84.0
    JOURNAL_LABEL_Y = 38.0

    @staticmethod
    def image_name(difficulty):
        return ShadowPortrait096.IMAGE_BY_DIFFICULTY[difficulty]

    @staticmethod
    def journal_center_x(index):
        return (index - 1) * 80.0

    @staticmethod
    def journal_group_half_width():
        return 80.0 + ShadowPortrait096.JOURNAL_SIDE / 2


class CeibaFrame096:
    INNER_RATIO = 0.61
    JOURNAL_PORTRAIT_SIDE = 52.0

    @staticmethod
    def frame_side(portrait_side):
        return portrait_side / CeibaFrame096.INNER_RATIO

    @staticmethod
    def ring_radius(portrait_side):
        return CeibaFrame096.frame_side(portrait_side) / 2 + 2


class FloatingTextLayout097:
    MARGIN = 10.0

    @staticmethod
    def clamped(x, y, label_width, label_height,
                scene_width, scene_height, lateral):
        w = (label_height if lateral else label_width) * 1.22 + 10
        h = (label_width if lateral else label_height) * 1.25 + 6
        max_x = max(0, scene_width / 2 - w / 2
                    - FloatingTextLayout097.MARGIN)
        max_y = max(0, scene_height / 2 - h / 2
                    - FloatingTextLayout097.MARGIN)
        return (min(max_x, max(-max_x, x)),
                min(max_y, max(-max_y, y)))


FloatingTextLayout096 = FloatingTextLayout097


class AnimalPowerFrame096:
    FRAME_BY_LEVEL = ["marco-juey", "marco-guaba",
                      "marco-culebron", "marco-mucaro",
                      "marco-sapo"]
    BADGE_BY_LEVEL = ["rock", "roots", "shard1",
                      "", "rock"]  # mucaro: luna dibujada
    BADGE_SIDE_RATIO = 0.30
    BADGE_CENTER_Y_RATIO = 0.58

    @staticmethod
    def frame_image(level):
        return AnimalPowerFrame096.FRAME_BY_LEVEL[
            max(0, min(4, level - 1))]

    @staticmethod
    def badge_image(level):
        return AnimalPowerFrame096.BADGE_BY_LEVEL[
            max(0, min(4, level - 1))]


class AmuletLayout090:
    # 1.0.0 b30: grid 3+2 centrado de los 5 amuletos.
    TITLE_Y = -44.0
    CHIP_WIDTH = 78.0
    CHIP_HEIGHT = 40.0
    CHIP_GAP = 5.0
    ROW_GAP = 4.0
    FIRST_ROW_Y = -70.0
    COUNT = 5
    FIRST_ROW_COUNT = 3
    UNSELECTED_ALPHA = 0.65
    LOCKED_ALPHA = 0.40
    HAS_LOCK = False

    @staticmethod
    def chip_position(index):
        row = 0 if index < AmuletLayout090.FIRST_ROW_COUNT else 1
        col = index - row * AmuletLayout090.FIRST_ROW_COUNT
        in_row = (AmuletLayout090.FIRST_ROW_COUNT if row == 0
                  else AmuletLayout090.COUNT - AmuletLayout090.FIRST_ROW_COUNT)
        x = (col - (in_row - 1) / 2) * (AmuletLayout090.CHIP_WIDTH + AmuletLayout090.CHIP_GAP)
        y = AmuletLayout090.FIRST_ROW_Y - row * (AmuletLayout090.CHIP_HEIGHT + AmuletLayout090.ROW_GAP)
        return (x, y)

    @staticmethod
    def chip_x(index):
        return AmuletLayout090.chip_position(index)[0]

    @staticmethod
    def chip_y(index):
        return AmuletLayout090.chip_position(index)[1]


class SuperBarLayout090:
    PORTRAIT_HIT_MIN = 64.0
    BAR_HEIGHT = 12.0
    HALF_MARK_FRACTION = 0.5


class SettingsLayout090:
    # Parte 3: 7 botones con Tutorial:repetir, bloque re-centrado.
    PANEL_CONTENT_HEIGHT = 510.0
    TITLE_Y = 186.0
    TITLE_FONT_SIZE = 28.0
    BUTTON_SLOTS = ["btnSound", "btnHaptics", "btnSens",
                    "btnLanguage", "btnDeveloper",
                    "btnTutorialReplay", "btnMenu"]
    BUTTON_WIDTH = 248.0
    BUTTON_HEIGHT = 46.0
    BUTTON_STEP = 52.0
    BUTTON_FONT_SIZE = 17.0
    WIPE_CONFIRM_FONT_SIZE = 16.0
    FIRST_BUTTON_Y = 128.0
    DEV_BUTTON_COUNT = 9  # 0.9.6: entra Barras llenas
    DEV_BUTTON_HEIGHT = 36.0
    DEV_BUTTON_STEP = 42.0
    DEV_FIRST_BUTTON_Y = 140.0

    @staticmethod
    def dev_button_y(index):
        return (SettingsLayout090.DEV_FIRST_BUTTON_Y
                - index * SettingsLayout090.DEV_BUTTON_STEP)

    @staticmethod
    def button_y(index):
        return (SettingsLayout090.FIRST_BUTTON_Y
                - index * SettingsLayout090.BUTTON_STEP)


class HeartsRowLayout096:
    # Corazones centrados, espacio fijo para 6.
    FIXED_SLOTS = 6

    @staticmethod
    def paso(size, ancho, por_fila):
        huecos = max(1, min(por_fila, HeartsRowLayout096.FIXED_SLOTS))
        return min(size + 2, ancho / huecos)

    @staticmethod
    def center_x(index, visibles, por_fila, paso):
        fila = index // max(1, por_fila)
        en_fila = min(por_fila, visibles - fila * por_fila)
        col = index % max(1, por_fila)
        return (col - (en_fila - 1) / 2) * paso


class TutorialLayout090:
    CHIP_WIDTH = 300.0
    CHIP_HEIGHT = 54.0
    FONT_SIZE = 15.0
    AUTO_ADVANCE_SECONDS = 9.0
