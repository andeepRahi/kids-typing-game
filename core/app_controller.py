from __future__ import annotations
import pygame
import settings
from core.scene_manager import SceneManager
from core.event_bus import EventBus


class AppController:
    def __init__(self):
        pygame.mixer.pre_init(44100, -16, 1, 512)
        pygame.init()
        pygame.mixer.init()
        pygame.key.start_text_input()

        # SCALED: pygame maps all coordinates to the logical resolution automatically,
        # so mouse hits stay correct at any window size / fullscreen.
        # RESIZABLE: lets the user drag-resize and maximise the window.
        self.screen = pygame.display.set_mode(
            (settings.SCREEN_W, settings.SCREEN_H),
            pygame.SCALED | pygame.RESIZABLE,
        )
        pygame.display.set_caption(settings.TITLE)
        self._fullscreen = False

        self.clock = pygame.time.Clock()
        self.scene_manager = SceneManager(self.screen)
        self.event_bus = EventBus()
        self.current_profile: dict | None = None
        self.running = True

        settings.USERDATA_DIR.mkdir(exist_ok=True)

    def toggle_fullscreen(self) -> None:
        self._fullscreen = not self._fullscreen
        # toggle_fullscreen() works correctly when the window was created with
        # pygame.SCALED — no need to recreate the surface.
        pygame.display.toggle_fullscreen()

    def run(self) -> None:
        from scenes.splash_scene import SplashScene
        self.scene_manager.push(SplashScene(self))

        while self.running:
            dt = min(self.clock.tick(settings.FPS) / 1000.0, 0.05)

            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    self.running = False
                    break
                if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                    self.toggle_fullscreen()
                    continue
                scene = self.scene_manager.current()
                if scene:
                    scene.handle_event(event)

            scene = self.scene_manager.current()
            if scene:
                scene.update(dt)
                settings.draw_gradient_bg(self.screen)
                scene.draw(self.screen)
                pygame.display.flip()

            if self.scene_manager.is_empty():
                self.running = False

        pygame.quit()

    def quit(self) -> None:
        self.running = False
