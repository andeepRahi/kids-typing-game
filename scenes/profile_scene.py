from __future__ import annotations
import pygame
import settings
from scenes.base_scene import BaseScene
from components.button import Button
from data.storage import storage
from datetime import datetime

AVATAR_COLORS = [
    (100,  85, 255), (40,  230, 110), (255, 215,  20),
    (255,  50, 160), (255, 130,  20), (0,   220, 200),
]

_DEL_BTN_SIZE = 20   # px for the × hit area on each card


class ProfileScene(BaseScene):
    def __init__(self, app):
        super().__init__(app)
        self._profiles: list[dict] = []
        self._selected: int | None = None
        self._name_buf = ""
        self._typing_name = False
        self._error = ""
        self._confirm_delete: int | None = None  # profile index pending confirm
        self._font_title = settings.get_font(42, bold=True)
        self._font_med   = settings.get_font(24)
        self._font_small = settings.get_font(17)
        self._font_del   = settings.get_font(14, bold=True)
        self._btn_create  = Button(pygame.Rect(settings.SCREEN_W // 2 - 100, 586, 200, 52),
                                   "Add Player", settings.ACCENT, font_size=20)
        self._btn_select  = Button(pygame.Rect(settings.SCREEN_W // 2 - 100, 586, 200, 52),
                                   "Play!", settings.SUCCESS, font_size=22)
        self._btn_del_yes = Button(pygame.Rect(settings.SCREEN_W // 2 - 115, 430, 106, 40),
                                   "Delete", settings.ERROR, font_size=16)
        self._btn_del_no  = Button(pygame.Rect(settings.SCREEN_W // 2 +   9, 430, 106, 40),
                                   "Cancel", settings.BG_PANEL, font_size=16)
        self._color_idx = 0

    def on_enter(self) -> None:
        self._profiles = storage.load_profiles()
        pygame.key.start_text_input()

    def handle_event(self, event: pygame.event.Event) -> None:
        # ── delete confirmation overlay ────────────────────────────────────────
        if self._confirm_delete is not None:
            if self._btn_del_yes.handle_event(event):
                name = self._profiles[self._confirm_delete]["name"]
                storage.delete_profile(name)
                self._profiles = storage.load_profiles()
                self._confirm_delete = None
                self._selected = None
            if self._btn_del_no.handle_event(event):
                self._confirm_delete = None
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self._confirm_delete = None
            return

        # ── name typing mode ───────────────────────────────────────────────────
        if self._typing_name:
            if event.type == pygame.TEXTINPUT:
                if len(self._name_buf) < 16:
                    self._name_buf += event.text
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_BACKSPACE:
                    self._name_buf = self._name_buf[:-1]
                elif event.key == pygame.K_RETURN:
                    self._save_profile()
                elif event.key == pygame.K_ESCAPE:
                    self._typing_name = False
                    self._name_buf = ""
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Check delete × buttons first
            for i in range(len(self._profiles)):
                del_rect = self._delete_rect(i)
                if del_rect.collidepoint(event.pos):
                    self._confirm_delete = i
                    return
            # Check profile cards
            for i in range(len(self._profiles)):
                rect = self._profile_rect(i)
                if rect.collidepoint(event.pos):
                    self._selected = i
                    return
            # New profile slot
            new_rect = self._new_profile_rect()
            if new_rect and new_rect.collidepoint(event.pos):
                self._typing_name = True
                self._name_buf = ""
                self._color_idx = (self._color_idx + 1) % len(AVATAR_COLORS)

        if self._selected is not None:
            if self._btn_select.handle_event(event):
                self._proceed()
        else:
            if self._btn_create.handle_event(event):
                self._typing_name = True
                self._name_buf = ""

    def _profile_rect(self, i: int) -> pygame.Rect:
        cols = 4
        card_w, card_h = 220, 115
        gap = 22
        total_w = cols * card_w + (cols - 1) * gap
        start_x = (settings.SCREEN_W - total_w) // 2
        row, col = divmod(i, cols)
        x = start_x + col * (card_w + gap)
        y = 196 + row * (card_h + gap)
        return pygame.Rect(x, y, card_w, card_h)

    def _delete_rect(self, i: int) -> pygame.Rect:
        card = self._profile_rect(i)
        return pygame.Rect(card.right - _DEL_BTN_SIZE - 4,
                           card.top + 4,
                           _DEL_BTN_SIZE, _DEL_BTN_SIZE)

    def _new_profile_rect(self) -> pygame.Rect | None:
        n = len(self._profiles)
        if n >= 12:
            return None
        return self._profile_rect(n)

    def _save_profile(self) -> None:
        name = self._name_buf.strip()
        if not name:
            self._error = "Name cannot be empty."
            return
        if any(p["name"] == name for p in self._profiles):
            self._error = f"'{name}' already exists."
            return
        profile = {
            "name": name,
            "avatar_color": list(AVATAR_COLORS[self._color_idx]),
            "created_at": datetime.now().isoformat(),
            "last_active": datetime.now().isoformat(),
            "total_sessions": 0,
            "total_chars_typed": 0,
        }
        storage.save_profile(profile)
        self._profiles = storage.load_profiles()
        self._typing_name = False
        self._error = ""
        self._name_buf = ""
        self._selected = len(self._profiles) - 1

    def _proceed(self) -> None:
        if self._selected is None:
            return
        profile = self._profiles[self._selected]
        self.app.current_profile = profile
        from scenes.main_menu_scene import MainMenuScene
        self.app.scene_manager.replace(MainMenuScene(self.app))

    def update(self, dt: float) -> None:
        self._btn_create.update()
        self._btn_select.update()
        if self._confirm_delete is not None:
            self._btn_del_yes.update()
            self._btn_del_no.update()

    def draw(self, surface: pygame.Surface) -> None:
        settings.draw_gradient_bg(surface)
        title = self._font_title.render("Who's Playing Today?", True, settings.YELLOW)
        surface.blit(title, title.get_rect(centerx=settings.SCREEN_W // 2, top=36))

        hint_del = self._font_del.render("Pick your name to start  •  click  x  to remove", True, (220, 230, 255))
        surface.blit(hint_del, hint_del.get_rect(centerx=settings.SCREEN_W // 2, top=158))

        for i, p in enumerate(self._profiles):
            rect = self._profile_rect(i)
            color = tuple(p.get("avatar_color", [100, 85, 255]))
            border = color if i == self._selected else settings.BG_INPUT
            # Card shadow
            shadow = pygame.Rect(rect.x + 4, rect.y + 4, rect.w, rect.h)
            pygame.draw.rect(surface, (0, 0, 0), shadow, border_radius=14)
            # Card body
            pygame.draw.rect(surface, settings.BG_PANEL, rect, border_radius=14)
            pygame.draw.rect(surface, border, rect, width=3, border_radius=14)
            # Avatar circle — bigger for kids
            pygame.draw.circle(surface, color, (rect.centerx, rect.top + 36), 28)
            pygame.draw.circle(surface, settings.WHITE, (rect.centerx, rect.top + 36), 28, 3)
            icon = self._font_med.render(p["name"][0].upper(), True, settings.WHITE)
            surface.blit(icon, icon.get_rect(center=(rect.centerx, rect.top + 36)))
            # Name (dark text on white card)
            name_surf = self._font_small.render(p["name"], True, settings.BLACK)
            surface.blit(name_surf, name_surf.get_rect(centerx=rect.centerx, top=rect.top + 72))
            # Delete × button
            del_rect = self._delete_rect(i)
            mx, my = pygame.mouse.get_pos()
            hov = del_rect.collidepoint(mx, my)
            pygame.draw.rect(surface, settings.ERROR if hov else (120, 40, 60),
                             del_rect, border_radius=5)
            x_surf = self._font_del.render("×", True, settings.WHITE)
            surface.blit(x_surf, x_surf.get_rect(center=del_rect.center))

        # New profile slot
        new_rect = self._new_profile_rect()
        if new_rect:
            pygame.draw.rect(surface, settings.BG_INPUT, new_rect, border_radius=16)
            pygame.draw.rect(surface, settings.ACCENT, new_rect, width=3, border_radius=16)
            plus = self._font_med.render("+ Add Player", True, settings.ACCENT)
            surface.blit(plus, plus.get_rect(center=new_rect.center))

        # Name input box
        if self._typing_name:
            box = pygame.Rect(settings.SCREEN_W // 2 - 160, 490, 320, 44)
            pygame.draw.rect(surface, settings.BG_INPUT, box, border_radius=8)
            pygame.draw.rect(surface, settings.ACCENT, box, width=2, border_radius=8)
            cursor = "|" if pygame.time.get_ticks() % 1000 < 500 else ""
            name_s = self._font_med.render(self._name_buf + cursor, True, settings.BLACK)
            surface.blit(name_s, name_s.get_rect(midleft=(box.left + 10, box.centery)))
            hint = self._font_small.render("Type your name, then press Enter!", True, settings.YELLOW)
            surface.blit(hint, hint.get_rect(centerx=settings.SCREEN_W // 2, top=540))

        # Error
        if self._error:
            err = self._font_small.render(self._error, True, settings.ERROR)
            surface.blit(err, err.get_rect(centerx=settings.SCREEN_W // 2, top=560))

        # Action buttons
        if self._confirm_delete is not None:
            self._draw_confirm_overlay(surface)
        elif self._selected is not None and not self._typing_name:
            self._btn_select.draw(surface)
        elif not self._typing_name and not self._profiles:
            self._btn_create.draw(surface)

    def _draw_confirm_overlay(self, surface: pygame.Surface) -> None:
        overlay = pygame.Surface((settings.SCREEN_W, settings.SCREEN_H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        surface.blit(overlay, (0, 0))

        box = pygame.Rect(settings.SCREEN_W // 2 - 180, 360, 360, 130)
        pygame.draw.rect(surface, settings.BG_PANEL, box, border_radius=16)
        pygame.draw.rect(surface, settings.ERROR, box, width=3, border_radius=16)

        idx = self._confirm_delete
        name = self._profiles[idx]["name"] if idx is not None and idx < len(self._profiles) else "?"
        msg = self._font_small.render(f"Delete profile  \"{name}\"?", True, settings.WHITE)
        surface.blit(msg, msg.get_rect(centerx=settings.SCREEN_W // 2, top=box.top + 18))
        warn = self._font_del.render("This cannot be undone.", True, settings.ERROR)
        surface.blit(warn, warn.get_rect(centerx=settings.SCREEN_W // 2, top=box.top + 44))

        self._btn_del_yes.draw(surface)
        self._btn_del_no.draw(surface)
