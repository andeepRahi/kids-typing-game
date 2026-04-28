from __future__ import annotations
import pygame
import settings


class BadgeCard:
    def __init__(self, rect: pygame.Rect, badge_def, earned: bool = True):
        self.rect = rect
        self.badge_def = badge_def
        self.earned = earned
        self._font_lbl  = settings.get_font(14, bold=True)
        self._font_desc = settings.get_font(11)

    def draw(self, surface: pygame.Surface) -> None:
        alpha = 255 if self.earned else 80
        bg = (*settings.BG_PANEL, alpha)
        s = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        pygame.draw.rect(s, bg, s.get_rect(), border_radius=10)
        color = self.badge_def.icon_color if self.earned else settings.PENDING
        # Draw icon circle
        center = (self.rect.width // 2, 28)
        pygame.draw.circle(s, color, center, 22)
        pygame.draw.circle(s, settings.WHITE, center, 22, width=2)
        # Icon letter
        icon_font = settings.get_font(20, bold=True)
        icon = icon_font.render(self.badge_def.label[0], True, settings.WHITE)
        s.blit(icon, icon.get_rect(center=center))
        # Label
        lbl = self._font_lbl.render(self.badge_def.label, True, settings.WHITE)
        s.blit(lbl, lbl.get_rect(centerx=self.rect.width // 2, top=56))
        surface.blit(s, self.rect.topleft)
