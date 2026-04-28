from __future__ import annotations
import pygame
import settings
from scenes.base_scene import BaseScene
from components.button import Button
from components.text_display import TextDisplay
from components.text_input import TextInput
from components.wpm_meter import WPMMeter
from components.timer_bar import TimerBar
from components.virtual_keyboard import VirtualKeyboard
from engine.typing_engine import TypingEngine
from engine.wpm_calculator import WPMCalculator
from engine.challenge_loader import challenge_loader, DIFFICULTY_PROFILES
from rewards.sound_manager import sound_manager
from components.balloon_effect import BalloonEffect

# Layout constants
_PANEL_RECT = pygame.Rect(28,  78, settings.SCREEN_W - 196, 190)
_TIMER_RECT = pygame.Rect(30, 278, settings.SCREEN_W - 230,  24)
_INPUT_RECT = pygame.Rect(30, 312, settings.SCREEN_W - 200,  44)
_HINT_Y     = 362
_VKB_Y      = 380
_BTN_Y      = 612


class TimedScene(BaseScene):
    def __init__(self, app, language: str, difficulty: str):
        super().__init__(app)
        self.language   = language
        self.difficulty = difficulty
        self._prof    = DIFFICULTY_PROFILES[settings.DIFFICULTY_CHILDREN]
        duration      = self._prof.time_limit_sec

        self._engine  = TypingEngine()
        self._calc    = WPMCalculator()
        self._target  = ""
        self._state   = None
        self._correct_chars = 0
        self._started  = False
        self._finished = False
        self._prev_len = 0

        nepali = (language == settings.LANG_NEPALI)
        self._display = TextDisplay(
            pygame.Rect(30, 80, settings.SCREEN_W - 200, 188),
            font_size=self._prof.font_size_target, nepali=nepali)
        self._input = TextInput(nepali=nepali)
        self._input.on_change = self._on_typed
        self._meter = WPMMeter(pygame.Rect(settings.SCREEN_W - 155, 80, 140, 100))
        self._timer = TimerBar(_TIMER_RECT, duration)
        self._vkb   = VirtualKeyboard(y=_VKB_Y)

        self._btn_back  = Button(pygame.Rect(10, 10, 90, 34), "< Back",
                                 settings.BG_PANEL, font_size=15)
        self._btn_retry = Button(pygame.Rect(settings.SCREEN_W // 2 - 65, _BTN_Y, 130, 40),
                                 "Try Again", settings.YELLOW, font_size=18)
        self._font_info = settings.get_font(18, bold=True)
        self._font_hint = settings.get_font(16)
        self._balloons  = BalloonEffect()

    # ── lifecycle ─────────────────────────────────────────────────────────────

    def on_enter(self) -> None:
        self._load()
        self._input.activate()

    def on_exit(self) -> None:
        self._input.deactivate()

    def on_resume(self) -> None:
        self._load()
        self._input.activate()

    # ── internal ──────────────────────────────────────────────────────────────

    def _load(self) -> None:
        self._target = challenge_loader.get(
            self.language, settings.MODE_WORDS, self.difficulty)
        self._state  = self._engine.process_input("", self._target)
        self._input.reset()
        self._calc.reset()
        self._timer.reset()
        self._correct_chars = 0
        self._started  = False
        self._finished = False
        self._prev_len = 0

    def _on_typed(self, buf: str) -> None:
        if self._finished:
            return
        if not self._started:
            self._started = True
            self._calc.start()
        self._state = self._engine.process_input(buf, self._target)
        new_len = len(buf)
        if new_len > self._prev_len:
            correct = (self._state.char_states[new_len - 1].name == "CORRECT"
                       if new_len - 1 < len(self._state.char_states) else False)
            self._calc.record_keypress(correct)
            sound_manager.play("correct" if correct else "wrong")
            self._vkb.press(buf[new_len - 1])
            if correct:
                progress = (new_len - 1) / max(1, len(self._target))
                bx = _INPUT_RECT.x + int(progress * _INPUT_RECT.width)
                self._balloons.spawn(bx, _INPUT_RECT.y, buf[new_len - 1])
        self._prev_len = new_len

        if self._state.is_complete:
            self._correct_chars += sum(
                1 for s in self._state.char_states if s.name == "CORRECT")
            self._target = challenge_loader.get(
                self.language, settings.MODE_WORDS, self.difficulty)
            self._state = self._engine.process_input("", self._target)
            self._input.reset()
            self._prev_len = 0

    def _finish(self) -> None:
        self._finished = True
        self._input.deactivate()
        elapsed  = self._timer.duration
        wpm      = (self._correct_chars / 5) / (elapsed / 60.0)
        accuracy = self._calc.get_accuracy()
        sound_manager.play("complete")
        from rewards.badge_manager import SessionResult, badge_manager
        profile_name = (self.app.current_profile or {}).get("name", "Guest")
        result = SessionResult(
            wpm=wpm, accuracy=accuracy,
            language=self.language, mode=settings.MODE_TIMED,
            difficulty=self.difficulty, profile_name=profile_name,
            duration_sec=float(elapsed),
        )
        badges = badge_manager.check_and_award(result)
        from scenes.results_scene import ResultsScene
        self.app.scene_manager.push(
            ResultsScene(self.app, result, badges, self))

    # ── events / update / draw ────────────────────────────────────────────────

    def handle_event(self, event: pygame.event.Event) -> None:
        if self._btn_back.handle_event(event):
            self.app.scene_manager.pop()
            return
        if self._finished:
            if self._btn_retry.handle_event(event):
                self._load()
                self._input.activate()
            return
        self._input.handle_event(event)

    def update(self, dt: float) -> None:
        if self._started and not self._finished:
            self._timer.update(dt)
            if self._timer.expired:
                self._finish()
            self._meter.update(self._calc.get_wpm(), self._calc.get_accuracy())
        self._vkb.update(dt)
        self._balloons.update(dt)
        self._btn_back.update()
        self._btn_retry.update()

    def draw(self, surface: pygame.Surface) -> None:
        settings.draw_gradient_bg(surface)
        self._btn_back.draw(surface)

        lbl = self._font_info.render(
            f"Timed  •  {self.language.capitalize()}",
            True, settings.WHITE)
        surface.blit(lbl, lbl.get_rect(centerx=settings.SCREEN_W // 2, top=14))

        pygame.draw.rect(surface, settings.BG_PANEL, _PANEL_RECT, border_radius=12)
        if self._state:
            self._display.draw(surface, self._state)

        self._meter.draw(surface)
        self._timer.draw(surface)

        if not self._finished:
            pygame.draw.rect(surface, settings.BG_INPUT, _INPUT_RECT, border_radius=8)
            pygame.draw.rect(surface, settings.ACCENT,   _INPUT_RECT, width=2, border_radius=8)
            typed  = self._input.buffer
            cursor = "|" if pygame.time.get_ticks() % 700 < 350 else ""
            font   = settings.get_font(self._prof.font_size_input)
            surface.blit(font.render(typed + cursor, True, settings.BLACK),
                         (_INPUT_RECT.x + 8, _INPUT_RECT.y + 6))
            if not self._started:
                hint = self._font_hint.render("Start typing to start the clock!", True, settings.YELLOW)
                surface.blit(hint, hint.get_rect(centerx=settings.SCREEN_W // 2, top=_HINT_Y))
        else:
            done = self._font_info.render("Time's up! Great effort!", True, settings.ORANGE)
            surface.blit(done, done.get_rect(centerx=settings.SCREEN_W // 2, top=_HINT_Y))
            self._btn_retry.draw(surface)

        # balloon pop effect
        self._balloons.draw(surface)

        # virtual keyboard
        self._vkb.draw(surface)
