from __future__ import annotations
import pygame
import settings
from scenes.base_scene import BaseScene
from components.button import Button
from components.scrollable_list import ScrollableList
from rewards.leaderboard_manager import leaderboard_manager


_CATEGORIES = [
    (settings.LANG_ENGLISH,  settings.MODE_WORDS,      "English Words"),
    (settings.LANG_ENGLISH,  settings.MODE_SENTENCES,  "English Sentences"),
    (settings.LANG_ENGLISH,  settings.MODE_PARAGRAPHS, "English Paragraphs"),
    (settings.LANG_ENGLISH,  settings.MODE_TIMED,      "English Timed"),
    (settings.LANG_NEPALI,   settings.MODE_WORDS,      "Nepali Words"),
    (settings.LANG_NEPALI,   settings.MODE_SENTENCES,  "Nepali Sentences"),
    (settings.LANG_NUMSYM,   settings.MODE_WORDS,      "Numbers Words"),
]


class LeaderboardScene(BaseScene):
    def __init__(self, app):
        super().__init__(app)
        self._cat_idx = 0
        self._list    = ScrollableList(pygame.Rect(40, 130, settings.SCREEN_W - 80, 480))
        self._font_title = settings.get_font(30, bold=True)
        self._font_cat   = settings.get_font(16)
        self._btn_back   = Button(pygame.Rect(10, 10, 90, 34), "< Back",
                                  settings.BG_PANEL, font_size=15)
        self._btn_prev   = Button(pygame.Rect(settings.SCREEN_W // 2 - 120, 80, 50, 34),
                                  "<", settings.ACCENT, font_size=18)
        self._btn_next   = Button(pygame.Rect(settings.SCREEN_W // 2 + 70, 80, 50, 34),
                                  ">", settings.ACCENT, font_size=18)

    def on_enter(self) -> None:
        self._load()

    def on_resume(self) -> None:
        self._load()

    def _load(self) -> None:
        lang, mode, _ = _CATEGORIES[self._cat_idx]
        rows = leaderboard_manager.get_board(lang, mode)
        self._list.set_rows(rows)

    def handle_event(self, event: pygame.event.Event) -> None:
        if self._btn_back.handle_event(event):
            self.app.scene_manager.pop()
        if self._btn_prev.handle_event(event):
            self._cat_idx = (self._cat_idx - 1) % len(_CATEGORIES)
            self._load()
        if self._btn_next.handle_event(event):
            self._cat_idx = (self._cat_idx + 1) % len(_CATEGORIES)
            self._load()
        self._list.handle_event(event)

    def update(self, dt: float) -> None:
        self._btn_back.update()
        self._btn_prev.update()
        self._btn_next.update()

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill(settings.BG_DARK)
        self._btn_back.draw(surface)

        title = self._font_title.render("Leaderboard", True, settings.GOLD)
        surface.blit(title, title.get_rect(centerx=settings.SCREEN_W // 2, top=14))

        _, _, label = _CATEGORIES[self._cat_idx]
        cat_surf = self._font_cat.render(label, True, settings.WHITE)
        surface.blit(cat_surf, cat_surf.get_rect(centerx=settings.SCREEN_W // 2, top=88))

        self._btn_prev.draw(surface)
        self._btn_next.draw(surface)
        self._list.draw(surface)
