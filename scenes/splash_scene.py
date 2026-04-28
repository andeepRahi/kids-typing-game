from __future__ import annotations
import math
import random
import pygame
import settings
from scenes.base_scene import BaseScene

_RAINBOW = [
    settings.YELLOW, settings.ORANGE, settings.PINK, settings.PURPLE,
    settings.ACCENT, settings.TEAL, settings.LIME, settings.SUCCESS,
]

_STAR_COLORS = [
    (255, 255, 180), (255, 200, 100), (200, 180, 255),
    (150, 255, 220), (255, 150, 200), (180, 220, 255),
]


class SplashScene(BaseScene):
    def __init__(self, app):
        super().__init__(app)
        self._timer = 0.0
        self._alpha = 0
        self._font_title  = settings.get_font(84, bold=True)
        self._font_sub    = settings.get_font(30, bold=True)
        self._font_prompt = settings.get_font(20)
        self._stars = [
            (int(i * 137.5 % settings.SCREEN_W),
             int(i * 97.3  % settings.SCREEN_H),
             (i % 5) + 1,
             _STAR_COLORS[i % len(_STAR_COLORS)])
            for i in range(120)
        ]

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
            self._go_next()

    def update(self, dt: float) -> None:
        self._timer += dt
        self._alpha = min(255, int(self._timer * 255 / 1.2))
        if self._timer > 3.5:
            self._go_next()

    def _go_next(self) -> None:
        from scenes.profile_scene import ProfileScene
        self.app.scene_manager.replace(ProfileScene(self.app))

    def _draw_rainbow_text(self, surface: pygame.Surface, font: pygame.font.Font,
                           text: str, cx: int, cy: int, alpha: int, t: float) -> None:
        """Render each character of text in a cycling rainbow color, centered at cx, cy."""
        char_surfs = []
        total_w = 0
        for ch in text:
            s = font.render(ch, True, settings.WHITE)
            char_surfs.append(s)
            total_w += s.get_width()

        x = cx - total_w // 2
        for i, (ch, surf) in enumerate(zip(text, char_surfs)):
            color_idx = (i + int(t * 3)) % len(_RAINBOW)
            colored = font.render(ch, True, _RAINBOW[color_idx])
            colored.set_alpha(alpha)
            surface.blit(colored, (x, cy - surf.get_height() // 2))
            x += surf.get_width()

    def draw(self, surface: pygame.Surface) -> None:
        settings.draw_gradient_bg(surface)

        t = self._timer
        # colorful animated sparkle dots
        for sx, sy, sr, sc in self._stars:
            brightness = int(128 + 127 * math.sin(t * 1.5 + sx * 0.05))
            r = min(255, sc[0] * brightness // 255)
            g = min(255, sc[1] * brightness // 255)
            b = min(255, sc[2] * brightness // 255)
            pygame.draw.circle(surface, (r, g, b), (sx, sy), sr)

        cx, cy = settings.SCREEN_W // 2, settings.SCREEN_H // 2

        # rainbow bouncing title
        scale = 1.0 + 0.04 * math.sin(t * 2.0)
        self._draw_rainbow_text(surface, self._font_title,
                                "Typeshala", cx, int(cy - 60), self._alpha, t)

        # golden tagline
        sub = self._font_sub.render("Type, Learn & Grow!", True, settings.YELLOW)
        sub.set_alpha(self._alpha)
        surface.blit(sub, sub.get_rect(center=(cx, cy + 42)))

        # colorful blinking prompt
        if self._timer > 0.8:
            color_idx = int(t * 2) % len(_RAINBOW)
            blink_alpha = int(180 + 75 * math.sin(t * 3))
            prompt = self._font_prompt.render("Tap anywhere to begin!", True, _RAINBOW[color_idx])
            prompt.set_alpha(blink_alpha)
            surface.blit(prompt, prompt.get_rect(center=(cx, cy + 115)))
