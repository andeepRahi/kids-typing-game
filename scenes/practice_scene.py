from __future__ import annotations
import pygame
import settings
from scenes.base_scene import BaseScene
from components.button import Button
from components.text_display import TextDisplay
from components.text_input import TextInput
from components.wpm_meter import WPMMeter
from components.virtual_keyboard import VirtualKeyboard
from engine.typing_engine import TypingEngine
from engine.wpm_calculator import WPMCalculator
from engine.challenge_loader import challenge_loader, DIFFICULTY_PROFILES
from rewards.sound_manager import sound_manager
from components.balloon_effect import BalloonEffect

# Layout constants
_PANEL_RECT   = pygame.Rect(28,  78, settings.SCREEN_W - 196, 230)
_INPUT_RECT   = pygame.Rect(30, 318, settings.SCREEN_W - 200,  44)
_VKB_Y        = 390
_HINT_Y       = 368
_COMPLETE_Y   = 368
_BTN_Y        = 622


class PracticeScene(BaseScene):
    def __init__(self, app, language: str, mode: str, difficulty: str,
                 custom_text: str = ""):
        super().__init__(app)
        self.language    = language
        self.mode        = mode
        self.difficulty  = difficulty
        self.custom_text = custom_text

        self._prof   = DIFFICULTY_PROFILES[settings.DIFFICULTY_CHILDREN]
        self._engine = TypingEngine()
        self._calc   = WPMCalculator()
        self._state  = None
        self._target = ""
        self._prev_typed_len = 0

        nepali = (language == settings.LANG_NEPALI)
        self._display = TextDisplay(
            pygame.Rect(30, 80, settings.SCREEN_W - 200, 228),
            font_size=self._prof.font_size_target,
            nepali=nepali,
        )
        self._input = TextInput(nepali=nepali)
        self._input.on_change = self._on_typed
        self._meter = WPMMeter(pygame.Rect(settings.SCREEN_W - 155, 80, 140, 100))
        self._vkb   = VirtualKeyboard(y=_VKB_Y)

        self._btn_back  = Button(pygame.Rect(10, 10, 90, 34), "< Back",
                                 settings.BG_PANEL, font_size=15)
        self._btn_next  = Button(pygame.Rect(settings.SCREEN_W // 2 - 60, _BTN_Y, 120, 38),
                                 "Next",  settings.ACCENT,  font_size=18)
        self._btn_retry = Button(pygame.Rect(settings.SCREEN_W // 2 - 60, _BTN_Y, 120, 38),
                                 "Retry", settings.YELLOW, font_size=18)

        self._font_hint = settings.get_font(16)
        self._font_info = settings.get_font(18, bold=True)
        self._completed = False
        self._balloons  = BalloonEffect()

    # ── lifecycle ─────────────────────────────────────────────────────────────

    def on_enter(self) -> None:
        self._load_challenge()
        self._input.activate()

    def on_exit(self) -> None:
        self._input.deactivate()

    def on_resume(self) -> None:
        self._load_challenge()
        self._input.activate()

    # ── internal ──────────────────────────────────────────────────────────────

    def _load_challenge(self) -> None:
        self._target = challenge_loader.get(
            self.language, self.mode, self.difficulty, self.custom_text)
        self._state = self._engine.process_input("", self._target)
        self._input.reset()
        self._calc.reset()
        self._calc.start()
        self._prev_typed_len = 0
        self._completed = False

    def _on_typed(self, buf: str) -> None:
        if self._completed:
            return
        self._state = self._engine.process_input(buf, self._target)
        new_len = len(buf)
        if new_len > self._prev_typed_len:
            correct = (self._state.char_states[new_len - 1].name == "CORRECT"
                       if new_len - 1 < len(self._state.char_states) else False)
            self._calc.record_keypress(correct)
            sound_manager.play("correct" if correct else "wrong")
            self._vkb.press(buf[new_len - 1])
            if correct:
                progress = (new_len - 1) / max(1, len(self._target))
                bx = _INPUT_RECT.x + int(progress * _INPUT_RECT.width)
                self._balloons.spawn(bx, _INPUT_RECT.y, buf[new_len - 1])
        self._prev_typed_len = new_len

        if self._state.is_complete:
            self._on_complete()

    def _on_complete(self) -> None:
        self._completed = True
        self._input.deactivate()
        wpm      = self._calc.get_final_wpm()
        accuracy = self._calc.get_accuracy()
        duration = self._calc.get_elapsed()
        sound_manager.play("complete")
        from rewards.badge_manager import SessionResult, badge_manager
        profile_name = (self.app.current_profile or {}).get("name", "Guest")
        result = SessionResult(
            wpm=wpm, accuracy=accuracy,
            language=self.language, mode=self.mode,
            difficulty=self.difficulty, profile_name=profile_name,
            duration_sec=duration,
        )
        badges = badge_manager.check_and_award(result)
        if self.app.current_profile:
            p = self.app.current_profile
            p["total_sessions"]    = p.get("total_sessions", 0) + 1
            p["total_chars_typed"] = p.get("total_chars_typed", 0) + len(self._target)
            from data.storage import storage
            storage.save_profile(p)
        from scenes.results_scene import ResultsScene
        self.app.scene_manager.push(
            ResultsScene(self.app, result, badges, self))

    # ── events / update / draw ────────────────────────────────────────────────

    def handle_event(self, event: pygame.event.Event) -> None:
        if self._btn_back.handle_event(event):
            self.app.scene_manager.pop()
            return
        if self._completed:
            if self._btn_next.handle_event(event):
                self._load_challenge()
                self._input.activate()
            if self._btn_retry.handle_event(event):
                self._load_challenge()
                self._input.activate()
        self._input.handle_event(event)

    def update(self, dt: float) -> None:
        if not self._completed:
            self._meter.update(self._calc.get_wpm(), self._calc.get_accuracy())
        self._vkb.update(dt)
        self._balloons.update(dt)
        self._btn_back.update()
        self._btn_next.update()
        self._btn_retry.update()

    def draw(self, surface: pygame.Surface) -> None:
        settings.draw_gradient_bg(surface)
        self._btn_back.draw(surface)

        # header
        lbl = self._font_info.render(
            f"{self.language.capitalize()}  •  {self.mode.capitalize()}",
            True, settings.WHITE)
        surface.blit(lbl, lbl.get_rect(centerx=settings.SCREEN_W // 2, top=14))

        # target text panel with colored accent border
        pygame.draw.rect(surface, settings.BG_PANEL, _PANEL_RECT, border_radius=12)
        pygame.draw.rect(surface, settings.ACCENT_LIGHT, _PANEL_RECT, width=2, border_radius=12)
        if self._state:
            self._display.draw(surface, self._state)

        # WPM meter
        self._meter.draw(surface)

        # colored progress bar (shows how much of the target text has been typed)
        if self._target:
            progress = len(self._input.buffer) / max(1, len(self._target))
            progress = min(1.0, progress)
            bar_rect = pygame.Rect(_INPUT_RECT.x, _INPUT_RECT.y - 10,
                                   _INPUT_RECT.width, 6)
            pygame.draw.rect(surface, settings.BG_INPUT, bar_rect, border_radius=3)
            fill_w = int(bar_rect.width * progress)
            if fill_w > 0:
                # color transitions: red → yellow → green as progress increases
                if progress < 0.4:
                    bar_color = settings.ERROR
                elif progress < 0.75:
                    bar_color = settings.YELLOW
                else:
                    bar_color = settings.SUCCESS
                pygame.draw.rect(surface, bar_color,
                                 pygame.Rect(bar_rect.x, bar_rect.y, fill_w, bar_rect.h),
                                 border_radius=3)

        # input box
        pygame.draw.rect(surface, settings.BG_INPUT, _INPUT_RECT, border_radius=8)
        border_color = settings.SUCCESS if self._completed else settings.ACCENT
        pygame.draw.rect(surface, border_color, _INPUT_RECT, width=2, border_radius=8)

        typed  = self._input.buffer
        cursor = "|" if not self._completed and pygame.time.get_ticks() % 700 < 350 else ""
        font   = settings.get_font(self._prof.font_size_input)
        surface.blit(font.render(typed + cursor, True, settings.BLACK),
                     (_INPUT_RECT.x + 8, _INPUT_RECT.y + 6))

        if not self._completed:
            hint = self._font_hint.render("Type what you see above!", True, settings.YELLOW)
            surface.blit(hint, (34, _HINT_Y))
        else:
            done = self._font_info.render("Amazing! You finished!", True, settings.SUCCESS)
            surface.blit(done, done.get_rect(centerx=settings.SCREEN_W // 2, top=_COMPLETE_Y))
            self._btn_next.draw(surface)
            self._btn_retry.draw(surface)

        # balloon pop effect (drawn above keyboard)
        self._balloons.draw(surface)

        # virtual keyboard
        self._vkb.draw(surface)
