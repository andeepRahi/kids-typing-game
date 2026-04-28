from __future__ import annotations
import pygame
import settings


class Button:
    def __init__(
        self,
        rect: pygame.Rect,
        text: str,
        color=settings.ACCENT,
        text_color=settings.WHITE,
        font_size: int = 22,
        radius: int = 18,
        bold: bool = True,
    ):
        self.rect = rect
        self.text = text
        self.color = color
        self.text_color = text_color
        self.radius = radius
        self._font = settings.get_font(font_size, bold=bold)
        self._hovered = False
        self._clicked = False

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEMOTION:
            self._hovered = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self._clicked = True
                return True
        return False

    def update(self) -> None:
        pos = pygame.mouse.get_pos()
        self._hovered = self.rect.collidepoint(pos)

    def draw(self, surface: pygame.Surface) -> None:
        # Chunkier drop shadow for a playful cartoon look
        shadow_rect = pygame.Rect(self.rect.x + 5, self.rect.y + 7, self.rect.w, self.rect.h)
        shadow_color = tuple(max(0, c - 90) for c in self.color)
        pygame.draw.rect(surface, shadow_color, shadow_rect, border_radius=self.radius)
        # Hover: pop up 3px
        draw_rect = pygame.Rect(
            self.rect.x, self.rect.y - (3 if self._hovered else 0),
            self.rect.w, self.rect.h)
        color = tuple(min(255, c + 45) for c in self.color) if self._hovered else self.color
        pygame.draw.rect(surface, color, draw_rect, border_radius=self.radius)
        pygame.draw.rect(surface, settings.WHITE, draw_rect, width=4, border_radius=self.radius)
        label = self._font.render(self.text, True, self.text_color)
        surface.blit(label, label.get_rect(center=draw_rect.center))

    def reset_click(self) -> None:
        self._clicked = False
