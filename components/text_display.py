from __future__ import annotations
import pygame
import settings
from engine.typing_engine import CharState, TypingState

STATE_COLORS = {
    CharState.CORRECT: settings.SUCCESS,
    CharState.WRONG:   settings.ERROR,
    CharState.PENDING: settings.PENDING,
}

CURSOR_COLOR = settings.ACCENT_LIGHT


class TextDisplay:
    def __init__(
        self,
        rect: pygame.Rect,
        font_size: int = 26,
        nepali: bool = False,
        line_height_mul: float = 1.5,
    ):
        self.rect = rect
        self._font = settings.get_font(font_size, nepali=nepali)
        self._lh = int(self._font.get_height() * line_height_mul)
        self._nepali = nepali

    def draw(self, surface: pygame.Surface, state: TypingState) -> None:
        words = self._wrap(state.target, self.rect.width - 20)
        x, y = self.rect.x + 10, self.rect.y + 10
        global_idx = 0
        for line in words:
            cx = x
            for ch in line:
                if global_idx < len(state.char_states):
                    color = STATE_COLORS[state.char_states[global_idx]]
                else:
                    color = settings.PENDING
                glyph = self._font.render(ch, True, color)
                surface.blit(glyph, (cx, y))
                # draw cursor before current char
                if global_idx == state.cursor_pos:
                    pygame.draw.rect(surface, CURSOR_COLOR,
                                     pygame.Rect(cx, y, 2, self._font.get_height()))
                cx += glyph.get_width()
                global_idx += 1
            # cursor at end of line if needed
            if global_idx == state.cursor_pos and global_idx <= len(state.target):
                pygame.draw.rect(surface, CURSOR_COLOR,
                                 pygame.Rect(cx, y, 2, self._font.get_height()))
            y += self._lh
            if y > self.rect.bottom - self._lh:
                break

    def _wrap(self, text: str, max_width: int) -> list[str]:
        lines: list[str] = []
        for paragraph in text.split("\n"):
            words = paragraph.split(" ")
            line = ""
            for word in words:
                test = line + (" " if line else "") + word
                if self._font.size(test)[0] <= max_width:
                    line = test
                else:
                    if line:
                        lines.append(line)
                    # long word: split by character
                    while self._font.size(word)[0] > max_width:
                        cut = len(word) - 1
                        while cut > 0 and self._font.size(word[:cut])[0] > max_width:
                            cut -= 1
                        lines.append(word[:cut])
                        word = word[cut:]
                    line = word
            if line:
                lines.append(line)
        return lines

    def change_font_size(self, size: int) -> None:
        self._font = settings.get_font(size, nepali=self._nepali)
        self._lh = int(self._font.get_height() * 1.5)
