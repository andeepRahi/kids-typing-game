from __future__ import annotations
import ctypes
import pygame
import settings
from scenes.base_scene import BaseScene
from components.button import Button


def _get_clipboard() -> str:
    try:
        pygame.scrap.init()
        data = pygame.scrap.get(pygame.SCRAP_TEXT)
        if data:
            return data.decode("utf-8", errors="replace").strip()
    except Exception:
        pass
    try:
        ctypes.windll.user32.OpenClipboard(0)
        handle = ctypes.windll.user32.GetClipboardData(13)
        text = ctypes.wstring_at(handle) if handle else ""
        ctypes.windll.user32.CloseClipboard()
        return text.strip()
    except Exception:
        return ""


class CustomTextScene(BaseScene):
    def __init__(self, app):
        super().__init__(app)
        self.difficulty = settings.DIFFICULTY_CHILDREN
        self._text  = ""
        self._font_title = settings.get_font(26, bold=True)
        self._font_body  = settings.get_font(18)
        self._font_small = settings.get_font(15)
        self._btn_paste = Button(pygame.Rect(settings.SCREEN_W // 2 - 130, 480, 120, 40),
                                 "Paste", settings.ACCENT, font_size=18)
        self._btn_start = Button(pygame.Rect(settings.SCREEN_W // 2 + 10, 480, 120, 40),
                                 "Start!", settings.SUCCESS, font_size=18)
        self._btn_back  = Button(pygame.Rect(10, 10, 90, 34), "< Back",
                                 settings.BG_PANEL, font_size=15)
        self._msg = "Paste your own text and practice typing it!"

    def on_enter(self) -> None:
        pygame.key.start_text_input()

    def handle_event(self, event: pygame.event.Event) -> None:
        if self._btn_back.handle_event(event):
            self.app.scene_manager.pop()
            return
        if self._btn_paste.handle_event(event):
            text = _get_clipboard()
            if text:
                self._text = text[:1000]
                self._msg = f"Got {len(self._text)} characters. Press Start!"
            else:
                self._msg = "Clipboard empty — copy some text first."
        if self._btn_start.handle_event(event):
            if self._text.strip():
                from scenes.practice_scene import PracticeScene
                self.app.scene_manager.replace(
                    PracticeScene(self.app, settings.LANG_ENGLISH,
                                  settings.MODE_CUSTOM, self.difficulty,
                                  custom_text=self._text))
            else:
                self._msg = "Please paste some text first."

        # Also accept Ctrl+V
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_v and (event.mod & pygame.KMOD_CTRL):
                text = _get_clipboard()
                if text:
                    self._text = text[:1000]
                    self._msg = f"Got {len(self._text)} characters. Press Start!"

    def update(self, dt: float) -> None:
        self._btn_paste.update()
        self._btn_start.update()
        self._btn_back.update()

    def draw(self, surface: pygame.Surface) -> None:
        settings.draw_gradient_bg(surface)
        self._btn_back.draw(surface)
        title = self._font_title.render("Custom Text Practice", True, settings.WHITE)  # on gradient
        surface.blit(title, title.get_rect(centerx=settings.SCREEN_W // 2, top=50))

        # preview box
        box = pygame.Rect(40, 110, settings.SCREEN_W - 80, 340)
        pygame.draw.rect(surface, settings.BG_PANEL, box, border_radius=12)
        pygame.draw.rect(surface, settings.ACCENT, box, width=2, border_radius=12)
        if self._text:
            preview = self._text[:400] + ("…" if len(self._text) > 400 else "")
            y = box.top + 12
            for line in self._wrap(preview, box.width - 24):
                ls = self._font_body.render(line, True, settings.BLACK)
                surface.blit(ls, (box.left + 12, y))
                y += 24
                if y > box.bottom - 24:
                    break
        else:
            hint = self._font_body.render("Your pasted text will appear here…", True, settings.PENDING)
            surface.blit(hint, hint.get_rect(center=box.center))

        msg = self._font_small.render(self._msg, True, settings.WHITE)
        surface.blit(msg, msg.get_rect(centerx=settings.SCREEN_W // 2, top=460))

        self._btn_paste.draw(surface)
        self._btn_start.draw(surface)

    def _wrap(self, text: str, max_w: int) -> list[str]:
        font = self._font_body
        lines, line = [], ""
        for word in text.split():
            test = line + (" " if line else "") + word
            if font.size(test)[0] <= max_w:
                line = test
            else:
                if line:
                    lines.append(line)
                line = word
        if line:
            lines.append(line)
        return lines
