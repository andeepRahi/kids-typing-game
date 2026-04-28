from __future__ import annotations
import pygame
import settings
from engine.nepali_input import NepaliInputHandler, smart_backspace


class TextInput:
    def __init__(self, nepali: bool = False):
        self._nepali = nepali
        self._buffer = ""
        self._handler = NepaliInputHandler() if nepali else None
        self._active = False
        self.on_change = None   # callable(new_buffer)
        self.on_complete = None # callable()

    def activate(self) -> None:
        self._active = True
        pygame.key.start_text_input()

    def deactivate(self) -> None:
        self._active = False
        pygame.key.stop_text_input()

    def reset(self) -> None:
        self._buffer = ""
        if self._handler:
            self._handler.reset()

    @property
    def buffer(self) -> str:
        return self._buffer

    def handle_event(self, event: pygame.event.Event) -> None:
        if not self._active:
            return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_BACKSPACE:
                if self._handler:
                    self._handler.reset()
                self._buffer = smart_backspace(self._buffer)
                self._notify()

            elif event.key == pygame.K_ESCAPE:
                self.reset()
                self._notify()

            elif self._nepali and event.unicode and event.unicode.isprintable():
                ch = self._handler.process_key(event.unicode)  # type: ignore
                if ch:
                    self._buffer += ch
                    self._notify()

        elif event.type == pygame.TEXTINPUT and not self._nepali:
            self._buffer += event.text
            self._notify()

    def _notify(self) -> None:
        if self.on_change:
            self.on_change(self._buffer)
