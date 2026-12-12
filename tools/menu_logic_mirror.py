"""Espejo en Python de ``MenuLogic.swift`` (Borikén 0.8.2, build 14).

Geometría táctil de botones (rectángulo completo), tamaños mínimos
de texto de menú, menú principal limpio, pausa legible, flechas del
Bestiario y hundimiento al tocar. Mismos números que el Swift; si
cambia un número en un sitio, cambia en el otro y se corre
``python3 tools/test_081.py`` y ``test_082.py``.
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
    TITLE_Y = 192.0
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
    TITLE_Y = 196.0
    TITLE_FONT_SIZE = 25.0
    PORTRAIT_Y = 112.0
    PORTRAIT_D = 84.0
    LINE_Y = 16.0
    RETRY_Y = -56.0
    RETRY_WIDTH = 248.0
    RETRY_HEIGHT = 52.0
    MAP_Y = -120.0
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
