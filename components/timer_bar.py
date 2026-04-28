from __future__ import annotations
import pygame
import settings


class TimerBar:
    def __init__(self, rect: pygame.Rect, duration: int):
        self.rect = rect
        self.duration = duration
        self._elapsed = 0.0
        self._font = settings.get_font(20, bold=True)
        self.expired = False

    def update(self, dt: float) -> None:
        if not self.expired:
            self._elapsed += dt
            if self._elapsed >= self.duration:
                self._elapsed = self.duration
                self.expired = True

    def draw(self, surface: pygame.Surface) -> None:
        remaining = max(0, self.duration - self._elapsed)
        ratio = remaining / self.duration
        bar_w = int(self.rect.width * ratio)
        color = settings.SUCCESS if ratio > 0.5 else settings.YELLOW if ratio > 0.25 else settings.ERROR

        pygame.draw.rect(surface, settings.BG_INPUT, self.rect, border_radius=6)
        if bar_w > 0:
            pygame.draw.rect(surface, color,
                             pygame.Rect(self.rect.x, self.rect.y, bar_w, self.rect.height),
                             border_radius=6)
        label = self._font.render(f"{int(remaining)}s", True, settings.WHITE)
        surface.blit(label, label.get_rect(center=self.rect.center))

    def reset(self) -> None:
        self._elapsed = 0.0
        self.expired = False
