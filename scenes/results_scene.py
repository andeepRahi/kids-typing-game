from __future__ import annotations
import math
import pygame
import settings
from scenes.base_scene import BaseScene
from components.button import Button
from components.badge_card import BadgeCard
from rewards.confetti import ConfettiSystem
from rewards.sound_manager import sound_manager


class ResultsScene(BaseScene):
    def __init__(self, app, result, badges, prev_scene):
        super().__init__(app)
        self._result     = result
        self._badges     = badges   # list[BadgeDef] newly earned
        self._prev_scene = prev_scene

        self._confetti = ConfettiSystem()
        self._timer    = 0.0
        self._burst_done = False

        self._font_title  = settings.get_font(44, bold=True)
        self._font_big    = settings.get_font(56, bold=True)
        self._font_med    = settings.get_font(24, bold=True)
        self._font_small  = settings.get_font(17)
        self._font_badge  = settings.get_font(15, bold=True)

        self._btn_menu   = Button(pygame.Rect(settings.SCREEN_W // 2 - 170, 606, 155, 52),
                                  "Main Menu",  settings.ACCENT, font_size=20)
        self._btn_retry  = Button(pygame.Rect(settings.SCREEN_W // 2 + 15,  606, 155, 52),
                                  "Play Again!", settings.SUCCESS, font_size=20)

        # badge cards
        self._badge_cards: list[BadgeCard] = []
        for i, b in enumerate(self._badges[:4]):
            cw = 110
            total = min(len(self._badges), 4) * cw + (min(len(self._badges), 4) - 1) * 12
            x = (settings.SCREEN_W - total) // 2 + i * (cw + 12)
            self._badge_cards.append(BadgeCard(pygame.Rect(x, 310, cw, 80), b, earned=True))

    def on_enter(self) -> None:
        if self._badges:
            sound_manager.play("badge")
        else:
            sound_manager.play("complete")

    def handle_event(self, event: pygame.event.Event) -> None:
        if self._btn_menu.handle_event(event):
            from scenes.main_menu_scene import MainMenuScene
            self.app.scene_manager.clear_and_push(MainMenuScene(self.app))
        if self._btn_retry.handle_event(event):
            self.app.scene_manager.pop()   # back to practice/timed

    def update(self, dt: float) -> None:
        self._timer += dt
        if not self._burst_done and self._timer > 0.3:
            self._confetti.shower(settings.SCREEN_W, settings.SCREEN_H, 240)
            self._burst_done = True
        self._confetti.update(dt)
        self._btn_menu.update()
        self._btn_retry.update()

    def _draw_stat_card(self, surface: pygame.Surface, rect: pygame.Rect,
                        value: str, label: str, val_color: tuple, border_color: tuple) -> None:
        """Draw a rounded stat card with a colored border and centered value/label."""
        # card shadow
        shadow = pygame.Rect(rect.x + 4, rect.y + 5, rect.w, rect.h)
        pygame.draw.rect(surface, tuple(max(0, c - 80) for c in border_color), shadow, border_radius=14)
        # card fill
        pygame.draw.rect(surface, settings.BG_PANEL, rect, border_radius=14)
        pygame.draw.rect(surface, border_color, rect, width=3, border_radius=14)
        # value
        val_surf = self._font_big.render(value, True, val_color)
        val_rect = val_surf.get_rect(centerx=rect.centerx, top=rect.top + 10)
        surface.blit(val_surf, val_rect)
        # label
        lbl_surf = self._font_small.render(label, True, settings.PENDING)
        surface.blit(lbl_surf, lbl_surf.get_rect(centerx=rect.centerx, top=val_rect.bottom + 4))

    def draw(self, surface: pygame.Surface) -> None:
        settings.draw_gradient_bg(surface)

        # confetti drawn first
        self._confetti.draw(surface)

        cx = settings.SCREEN_W // 2
        t  = self._timer

        # Title with fade-in
        title_alpha = min(255, int(self._timer * 400))
        title = self._font_title.render("You Did It!", True, settings.YELLOW)
        title.set_alpha(title_alpha)
        surface.blit(title, title.get_rect(centerx=cx, top=26))

        # ── Stat cards row ──
        card_w, card_h = 240, 118
        card_gap = 32
        total_cards_w = 2 * card_w + card_gap
        card_y = 86

        # WPM card
        wpm_card = pygame.Rect((cx - total_cards_w // 2), card_y, card_w, card_h)
        scale = 1.0 + 0.04 * math.sin(t * 2.5)
        wpm_str = f"{self._result.wpm:.1f}"
        self._draw_stat_card(surface, wpm_card, wpm_str, "Words Per Minute",
                             settings.YELLOW, settings.ORANGE)

        # Accuracy card
        acc_color = (settings.SUCCESS if self._result.accuracy >= 90
                     else settings.YELLOW if self._result.accuracy >= 70
                     else settings.ERROR)
        acc_card = pygame.Rect(cx - total_cards_w // 2 + card_w + card_gap, card_y, card_w, card_h)
        self._draw_stat_card(surface, acc_card, f"{self._result.accuracy:.1f}%", "Accuracy",
                             acc_color, acc_color)

        # Duration strip
        dur_surf = self._font_small.render(
            f"Time: {self._result.duration_sec:.1f}s  |  "
            f"{self._result.language.capitalize()}  |  {self._result.mode.capitalize()}",
            True, (200, 220, 255))
        surface.blit(dur_surf, dur_surf.get_rect(centerx=cx, top=card_y + card_h + 14))

        # ── Badges ──
        badge_y = 258
        if self._badges:
            badge_lbl = self._font_med.render(
                f"New Badge{'s' if len(self._badges) > 1 else ''} Earned!", True, settings.GOLD)
            surface.blit(badge_lbl, badge_lbl.get_rect(centerx=cx, top=badge_y))
            # spinning sparkle ring
            for i in range(10):
                angle = t * 2.2 + i * math.tau / 10
                sx = cx + int(110 * math.cos(angle))
                sy = badge_y + 14 + int(14 * math.sin(angle * 2))
                r_idx = (i + int(t * 5)) % 4
                clr = [settings.GOLD, settings.YELLOW, settings.ORANGE, settings.WHITE][r_idx]
                pygame.draw.circle(surface, clr, (sx, sy), 4)
            for card in self._badge_cards:
                card.draw(surface)
        else:
            tip_color = settings.TEAL
            tip = self._font_small.render("Keep practicing to earn badges!", True, tip_color)
            surface.blit(tip, tip.get_rect(centerx=cx, top=badge_y + 20))

        # ── Motivation message ──
        if self._result.wpm >= 80:
            msg, msg_color = "WOW! Super fast! You're a Typing Star!", settings.LIME
        elif self._result.wpm >= 50:
            msg, msg_color = "Amazing! You're typing like a champion!", settings.TEAL
        elif self._result.wpm >= 30:
            msg, msg_color = "Great job! Keep going, you're getting better!", settings.YELLOW
        elif self._result.wpm >= 15:
            msg, msg_color = "Well done! Every day you get stronger!", settings.ORANGE
        else:
            msg, msg_color = "Keep it up! Practice makes perfect!", settings.PINK
        msg_surf = self._font_small.render(msg, True, msg_color)
        surface.blit(msg_surf, msg_surf.get_rect(centerx=cx, top=572))

        self._btn_menu.draw(surface)
        self._btn_retry.draw(surface)
