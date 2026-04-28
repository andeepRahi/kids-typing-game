from __future__ import annotations
import pygame
import settings


class ScrollableList:
    def __init__(self, rect: pygame.Rect, row_height: int = 40):
        self.rect = rect
        self.row_height = row_height
        self._scroll_y = 0
        self._rows: list[dict] = []
        self._font = settings.get_font(18)
        self._font_bold = settings.get_font(18, bold=True)

    def set_rows(self, rows: list[dict]) -> None:
        self._rows = rows
        self._scroll_y = 0

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.MOUSEWHEEL:
            if self.rect.collidepoint(pygame.mouse.get_pos()):
                self._scroll_y -= event.y * self.row_height
                max_scroll = max(0, len(self._rows) * self.row_height - self.rect.height)
                self._scroll_y = max(0, min(self._scroll_y, max_scroll))

    def draw(self, surface: pygame.Surface) -> None:
        clip = surface.get_clip()
        surface.set_clip(self.rect)
        y = self.rect.top - self._scroll_y
        for i, row in enumerate(self._rows):
            if y + self.row_height < self.rect.top:
                y += self.row_height
                continue
            if y > self.rect.bottom:
                break
            bg = settings.BG_PANEL if i % 2 == 0 else settings.BG_INPUT
            pygame.draw.rect(surface, bg,
                             pygame.Rect(self.rect.x, y, self.rect.width, self.row_height))
            # rank
            rank_surf = self._font_bold.render(f"#{i+1}", True, settings.GOLD)
            surface.blit(rank_surf, (self.rect.x + 8, y + (self.row_height - rank_surf.get_height()) // 2))
            # name
            name_surf = self._font.render(row.get("name", "?"), True, settings.WHITE)
            surface.blit(name_surf, (self.rect.x + 55, y + (self.row_height - name_surf.get_height()) // 2))
            # wpm
            wpm_surf = self._font_bold.render(f"{row.get('wpm', 0):.1f} WPM", True, settings.YELLOW)
            surface.blit(wpm_surf, (self.rect.x + self.rect.width - 140,
                                    y + (self.row_height - wpm_surf.get_height()) // 2))
            # accuracy
            acc_surf = self._font.render(f"{row.get('accuracy', 0):.0f}%", True, settings.SUCCESS)
            surface.blit(acc_surf, (self.rect.x + self.rect.width - 60,
                                    y + (self.row_height - acc_surf.get_height()) // 2))
            y += self.row_height
        surface.set_clip(clip)
