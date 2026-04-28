from __future__ import annotations
import pygame
import settings


class SceneManager:
    def __init__(self, screen: pygame.Surface):
        self._screen = screen
        self._stack: list = []

    def push(self, scene) -> None:
        self._stack.append(scene)
        scene.on_enter()

    def pop(self) -> None:
        if self._stack:
            self._stack[-1].on_exit()
            self._stack.pop()
        if self._stack:
            self._stack[-1].on_resume()

    def replace(self, scene, fade: bool = True) -> None:
        if fade:
            self._fade_out()
        if self._stack:
            self._stack[-1].on_exit()
            self._stack[-1] = scene
        else:
            self._stack.append(scene)
        scene.on_enter()

    def clear_and_push(self, scene, fade: bool = True) -> None:
        if fade:
            self._fade_out()
        for s in self._stack:
            s.on_exit()
        self._stack.clear()
        self._stack.append(scene)
        scene.on_enter()

    def current(self):
        return self._stack[-1] if self._stack else None

    def is_empty(self) -> bool:
        return len(self._stack) == 0

    def _fade_out(self, duration_ms: int = 180) -> None:
        overlay = pygame.Surface(self._screen.get_size(), pygame.SRCALPHA)
        steps = 15
        for i in range(steps + 1):
            alpha = int(255 * i / steps)
            overlay.fill((0, 0, 0, alpha))
            self._screen.blit(overlay, (0, 0))
            pygame.display.flip()
            pygame.time.delay(duration_ms // steps)
