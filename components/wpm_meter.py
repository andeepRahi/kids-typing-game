from __future__ import annotations
import pygame
import settings


class WPMMeter:
    def __init__(self, rect: pygame.Rect):
        self.rect = rect
        self._font_big   = settings.get_font(28, bold=True)
        self._font_small = settings.get_font(14)
        self._wpm      = 0.0
        self._accuracy = 100.0
        self._display_wpm = 0.0

    def update(self, wpm: float, accuracy: float) -> None:
        self._wpm = wpm
        self._accuracy = accuracy
        # smooth approach
        self._display_wpm += (wpm - self._display_wpm) * 0.15

    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.rect(surface, settings.BG_PANEL, self.rect, border_radius=10)
        pygame.draw.rect(surface, settings.ACCENT, self.rect, width=2, border_radius=10)

        # WPM number
        wpm_text = self._font_big.render(f"{int(self._display_wpm)}", True, settings.YELLOW)
        surface.blit(wpm_text, wpm_text.get_rect(centerx=self.rect.centerx,
                                                   top=self.rect.top + 8))
        lbl = self._font_small.render("WPM", True, settings.PENDING)
        surface.blit(lbl, lbl.get_rect(centerx=self.rect.centerx,
                                        top=self.rect.top + 44))

        # Accuracy bar
        bar_y = self.rect.top + 65
        bar_w = self.rect.width - 20
        bar_h = 8
        bar_x = self.rect.left + 10
        pygame.draw.rect(surface, settings.BG_INPUT,
                         pygame.Rect(bar_x, bar_y, bar_w, bar_h), border_radius=4)
        fill = int(bar_w * self._accuracy / 100)
        color = settings.SUCCESS if self._accuracy >= 90 else settings.YELLOW if self._accuracy >= 70 else settings.ERROR
        if fill > 0:
            pygame.draw.rect(surface, color,
                             pygame.Rect(bar_x, bar_y, fill, bar_h), border_radius=4)

        acc_lbl = self._font_small.render(f"ACC {self._accuracy:.0f}%", True, settings.PENDING)
        surface.blit(acc_lbl, acc_lbl.get_rect(centerx=self.rect.centerx,
                                                 top=bar_y + 12))
