from __future__ import annotations
import math
import pygame
import settings
from scenes.base_scene import BaseScene
from components.button import Button

_LANG_OPTIONS = [
    (settings.LANG_ENGLISH,  "English",  settings.ACCENT),
]

_MODE_OPTIONS = [
    (settings.MODE_WORDS,      "Words",      settings.ACCENT),
    (settings.MODE_SENTENCES,  "Sentences",  settings.SUCCESS),
    (settings.MODE_PARAGRAPHS, "Paragraphs", settings.YELLOW),
    (settings.MODE_TIMED,      "Timed 60s",  settings.PINK),
    (settings.MODE_CUSTOM,     "Custom Text",settings.PURPLE),
]

_TITLE_COLORS = [
    settings.WHITE, settings.YELLOW, settings.TEAL, settings.LIME,
    settings.PINK, settings.ORANGE,
]


class MainMenuScene(BaseScene):
    def __init__(self, app):
        super().__init__(app)
        self._lang  = settings.LANG_ENGLISH
        self._mode  = settings.MODE_WORDS
        self._timer = 0.0
        self._font_title  = settings.get_font(38, bold=True)
        self._font_sec    = settings.get_font(20, bold=True)
        self._font_small  = settings.get_font(16)
        self._btn_start      = Button(pygame.Rect(settings.SCREEN_W // 2 - 125, 574, 250, 62),
                                      "Let's Play!", settings.SUCCESS, font_size=26)
        self._btn_profile    = Button(pygame.Rect(10, 14, 140, 40),
                                      "< Players", settings.BG_PANEL, font_size=16)
        self._btn_fullscreen = Button(pygame.Rect(settings.SCREEN_W - 154, 14, 140, 40),
                                      "Fullscreen", settings.PURPLE, font_size=15)

    def on_enter(self) -> None:
        from rewards.sound_manager import sound_manager
        sound_manager.preload()

    def on_resume(self) -> None:
        pass

    def handle_event(self, event: pygame.event.Event) -> None:
        if self._btn_start.handle_event(event):
            self._launch()
        if self._btn_profile.handle_event(event):
            from scenes.profile_scene import ProfileScene
            self.app.scene_manager.replace(ProfileScene(self.app))
        if self._btn_fullscreen.handle_event(event):
            self.app.toggle_fullscreen()
            self._btn_fullscreen.text = "Windowed" if self.app._fullscreen else "Fullscreen"

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for lang, _, _ in _LANG_OPTIONS:
                if self._lang_rect(lang).collidepoint(event.pos):
                    self._lang = lang
            for mode, _, _ in _MODE_OPTIONS:
                if self._mode_rect(mode).collidepoint(event.pos):
                    self._mode = mode

    def _launch(self) -> None:
        diff = settings.DIFFICULTY_CHILDREN
        if self._mode == settings.MODE_TIMED:
            from scenes.timed_scene import TimedScene
            self.app.scene_manager.push(TimedScene(self.app, self._lang, diff))
        elif self._mode == settings.MODE_CUSTOM:
            from scenes.custom_text_scene import CustomTextScene
            self.app.scene_manager.push(CustomTextScene(self.app))
        else:
            from scenes.practice_scene import PracticeScene
            self.app.scene_manager.push(
                PracticeScene(self.app, self._lang, self._mode, diff))

    def _lang_rect(self, lang: str) -> pygame.Rect:
        idx = [l for l, *_ in _LANG_OPTIONS].index(lang)
        w, h = 200, 62
        gap = 18
        total = len(_LANG_OPTIONS) * w + (len(_LANG_OPTIONS) - 1) * gap
        x = (settings.SCREEN_W - total) // 2 + idx * (w + gap)
        return pygame.Rect(x, 118, w, h)

    def _mode_rect(self, mode: str) -> pygame.Rect:
        idx = [m for m, *_ in _MODE_OPTIONS].index(mode)
        w, h = 168, 56
        gap = 12
        total = len(_MODE_OPTIONS) * w + (len(_MODE_OPTIONS) - 1) * gap
        x = (settings.SCREEN_W - total) // 2 + idx * (w + gap)
        return pygame.Rect(x, 298, w, h)

    def update(self, dt: float) -> None:
        self._timer += dt
        self._btn_start.update()
        self._btn_profile.update()
        self._btn_fullscreen.update()
        # pulse the start button color
        pulse = int(128 + 127 * math.sin(self._timer * 3))
        self._btn_start.color = (0, min(255, 150 + pulse // 4), min(255, 70 + pulse // 4))

    def _draw_section_header(self, surface: pygame.Surface, text: str,
                              cy: int, dot_color: tuple) -> None:
        """Draw a section label flanked by colorful dot decorators."""
        lbl = self._font_sec.render(text, True, settings.WHITE)
        lbl_rect = lbl.get_rect(centerx=settings.SCREEN_W // 2, top=cy)
        surface.blit(lbl, lbl_rect)
        # colored dots on both sides
        dot_y = lbl_rect.centery
        for offset, clr in [(-lbl_rect.width // 2 - 20, dot_color),
                             (-lbl_rect.width // 2 - 36, settings.WHITE),
                             (lbl_rect.width // 2 + 20, dot_color),
                             (lbl_rect.width // 2 + 36, settings.WHITE)]:
            pygame.draw.circle(surface, clr,
                                (settings.SCREEN_W // 2 + offset, dot_y), 4)

    def draw(self, surface: pygame.Surface) -> None:
        settings.draw_gradient_bg(surface)

        t = self._timer
        cx = settings.SCREEN_W // 2

        self._btn_profile.draw(surface)
        self._btn_fullscreen.draw(surface)

        profile_name = self.app.current_profile["name"] if self.app.current_profile else "?"
        pn = self._font_small.render(f"Player: {profile_name}", True, settings.WHITE)
        surface.blit(pn, pn.get_rect(centerx=cx, top=22))

        # animated color-cycling title
        title_color = _TITLE_COLORS[int(t * 1.5) % len(_TITLE_COLORS)]
        title = self._font_title.render("Pick a Challenge!", True, title_color)
        surface.blit(title, title.get_rect(centerx=cx, top=62))

        # ── Language ──
        self._draw_section_header(surface, "Language", 96, settings.TEAL)
        for lang, label, color in _LANG_OPTIONS:
            r = self._lang_rect(lang)
            bg  = color if lang == self._lang else settings.BG_PANEL
            txt = settings.WHITE if lang == self._lang else settings.BLACK
            pygame.draw.rect(surface, bg, r, border_radius=10)
            # glow border for selected
            border_w = 3 if lang == self._lang else 2
            pygame.draw.rect(surface, color, r, width=border_w, border_radius=10)
            lbl = self._font_sec.render(label, True, txt)
            surface.blit(lbl, lbl.get_rect(center=r.center))

        # ── Mode ──
        self._draw_section_header(surface, "Mode", 268, settings.PINK)
        for mode, label, color in _MODE_OPTIONS:
            r = self._mode_rect(mode)
            bg  = color if mode == self._mode else settings.BG_PANEL
            txt = settings.WHITE if mode == self._mode else settings.BLACK
            pygame.draw.rect(surface, bg, r, border_radius=10)
            border_w = 3 if mode == self._mode else 2
            pygame.draw.rect(surface, color, r, width=border_w, border_radius=10)
            lbl = self._font_sec.render(label, True, txt)
            surface.blit(lbl, lbl.get_rect(center=r.center))

        # ── Bottom strip ──
        # rainbow divider line
        strip_y = 476
        n_seg = 12
        seg_w = (settings.SCREEN_W - 120) // n_seg
        strip_colors = [settings.YELLOW, settings.ORANGE, settings.PINK, settings.PURPLE,
                        settings.ACCENT, settings.TEAL, settings.LIME, settings.SUCCESS,
                        settings.YELLOW, settings.ORANGE, settings.PINK, settings.TEAL]
        for i in range(n_seg):
            pygame.draw.rect(surface, strip_colors[(i + int(t * 4)) % len(strip_colors)],
                             pygame.Rect(60 + i * seg_w, strip_y, seg_w - 2, 4),
                             border_radius=2)

        badge_lbl = self._font_small.render("Finish challenges to earn cool badges!", True, settings.YELLOW)
        surface.blit(badge_lbl, badge_lbl.get_rect(centerx=cx, top=490))

        hint = self._font_small.render(
            f"{self._lang.capitalize()}  |  {self._mode.replace('_', ' ').capitalize()}",
            True, (200, 220, 255))
        surface.blit(hint, hint.get_rect(centerx=cx, top=524))

        self._btn_start.draw(surface)
