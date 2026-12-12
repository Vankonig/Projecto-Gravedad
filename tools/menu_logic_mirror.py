"""Espejo en Python de ``MenuLogic.swift`` (Borikén 0.8.1, build 13).

Geometría táctil de botones (rectángulo completo), tamaños mínimos
de texto de menú, menú principal limpio, pausa legible, flechas del
Bestiario y hundimiento al tocar. Mismos números que el Swift; si
cambia un número en un sitio, cambia en el otro y se corre
``python3 tools/test_081.py``.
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
