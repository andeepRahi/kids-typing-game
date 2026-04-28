from __future__ import annotations
import pygame
import settings

_ROWS: list[list[str]] = [
    list('1234567890'),
    list('qwertyuiop'),
    list('asdfghjkl'),
    list('zxcvbnm'),
    ['SPACE'],
]

_KEY_W = 72
_KEY_H = 38
_GAP   = 4
_SPACE_W = 380
_HIGHLIGHT_SEC = 0.18


class VirtualKeyboard:
    def __init__(self, y: int):
        self._y = y
        self._pressed: str = ''
        self._timer: float = 0.0
        self._font: pygame.font.Font | None = None

    def press(self, char: str) -> None:
        self._pressed = char.lower()
        self._timer = _HIGHLIGHT_SEC

    def update(self, dt: float) -> None:
        if self._timer > 0:
            self._timer = max(0.0, self._timer - dt)

    def draw(self, surface: pygame.Surface) -> None:
        if self._font is None:
            self._font = settings.get_font(13, bold=True)
        active = self._pressed if self._timer > 0 else ''
        y = self._y

        for row in _ROWS:
            if row == ['SPACE']:
                x = (settings.SCREEN_W - _SPACE_W) // 2
                _draw_key(surface, self._font,
                          pygame.Rect(x, y, _SPACE_W, _KEY_H),
                          'SPACE', active == ' ')
            else:
                total_w = len(row) * _KEY_W + (len(row) - 1) * _GAP
                x = (settings.SCREEN_W - total_w) // 2
                for key in row:
                    _draw_key(surface, self._font,
                              pygame.Rect(x, y, _KEY_W, _KEY_H),
                              key.upper(), active == key)
                    x += _KEY_W + _GAP
            y += _KEY_H + _GAP


def _draw_key(
    surface: pygame.Surface,
    font: pygame.font.Font,
    rect: pygame.Rect,
    label: str,
    highlighted: bool,
) -> None:
    
    bg     = settings.PINK        if highlighted else settings.BG_PANEL
    border = settings.ACCENT_LIGHT   if highlighted else (60, 60, 90)
    pygame.draw.rect(surface, bg,     rect, border_radius=6)
    pygame.draw.rect(surface, border, rect, width=1, border_radius=6)
    lbl = font.render(label, True, settings.PINK)
    surface.blit(lbl, lbl.get_rect(center=rect.center))
