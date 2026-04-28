from __future__ import annotations
import pygame
import random
import math
from dataclasses import dataclass, field

_BALLOON_COLORS = [
    (255,  70, 100),  # red
    (255, 190,  20),  # yellow
    (60,  220, 110),  # green
    (60,  160, 255),  # blue
    (190,  60, 255),  # purple
    (255, 120,  50),  # orange
    (255,  50, 180),  # pink
    (0,   220, 200),  # teal
    (140, 255,  50),  # lime
]


@dataclass
class _Petal:
    x: float
    y: float
    vx: float
    vy: float
    color: tuple
    radius: int
    lifetime: float
    max_lifetime: float


@dataclass
class _Balloon:
    x: float
    y: float
    vx: float
    vy: float
    char: str
    color: tuple
    radius: int
    lifetime: float
    max_lifetime: float
    wobble_offset: float
    popping: bool = False
    pop_timer: float = 0.22
    pop_scale: float = 1.0
    petals: list = field(default_factory=list)


class BalloonEffect:
    def __init__(self):
        self._balloons: list[_Balloon] = []
        self._font: pygame.font.Font | None = None

    def spawn(self, x: int, y: int, char: str) -> None:
        color = random.choice(_BALLOON_COLORS)
        radius = random.randint(20, 30)
        lt = random.uniform(0.6, 0.9)
        self._balloons.append(_Balloon(
            x=float(x + random.randint(-50, 50)),
            y=float(y),
            vx=random.uniform(-25, 25),
            vy=random.uniform(-130, -200),
            char=char,
            color=color,
            radius=radius,
            lifetime=lt,
            max_lifetime=lt,
            wobble_offset=random.uniform(0, math.pi * 2),
        ))

    def update(self, dt: float) -> None:
        alive = []
        for b in self._balloons:
            if b.popping:
                b.pop_timer -= dt
                b.pop_scale += dt * 6
                for p in b.petals:
                    p.x += p.vx * dt
                    p.y += p.vy * dt
                    p.vy += 300 * dt
                    p.lifetime -= dt
                b.petals = [p for p in b.petals if p.lifetime > 0]
                if b.pop_timer > 0 or b.petals:
                    alive.append(b)
            else:
                b.lifetime -= dt
                b.x += b.vx * dt
                b.y += b.vy * dt
                t = pygame.time.get_ticks() / 1000.0
                b.x += math.sin(t * 3 + b.wobble_offset) * 18 * dt
                if b.lifetime <= 0:
                    b.popping = True
                    b.pop_timer = 0.22
                    for _ in range(10):
                        angle = random.uniform(0, math.pi * 2)
                        speed = random.uniform(60, 200)
                        lt2 = random.uniform(0.25, 0.5)
                        b.petals.append(_Petal(
                            x=b.x, y=b.y,
                            vx=math.cos(angle) * speed,
                            vy=math.sin(angle) * speed - 40,
                            color=b.color,
                            radius=random.randint(3, 7),
                            lifetime=lt2,
                            max_lifetime=lt2,
                        ))
                alive.append(b)
        self._balloons = alive

    def draw(self, surface: pygame.Surface) -> None:
        if self._font is None:
            import settings
            self._font = settings.get_font(16, bold=True)

        for b in self._balloons:
            if not b.popping:
                r = b.radius
                cx, cy = int(b.x), int(b.y)
                # Shadow
                pygame.draw.circle(surface, (0, 0, 0, 80), (cx + 3, cy + 3), r)
                # Body
                pygame.draw.circle(surface, b.color, (cx, cy), r)
                # Outline
                pygame.draw.circle(surface, (255, 255, 255), (cx, cy), r, 2)
                # Shine highlight
                shine_r = max(3, r // 3)
                shine_x = cx - r // 3
                shine_y = cy - r // 3
                shine_surf = pygame.Surface((shine_r * 2, shine_r * 2), pygame.SRCALPHA)
                pygame.draw.circle(shine_surf, (255, 255, 255, 140), (shine_r, shine_r), shine_r)
                surface.blit(shine_surf, (shine_x - shine_r, shine_y - shine_r))
                # String
                pygame.draw.line(surface, (200, 190, 150), (cx, cy + r), (cx + 4, cy + r + 14), 1)
                # Letter
                if b.char.strip():
                    char_surf = self._font.render(b.char.upper(), True, (255, 255, 255))
                    surface.blit(char_surf, char_surf.get_rect(center=(cx, cy)))
            else:
                # Expanding ring
                if b.pop_timer > 0:
                    sc = int(b.radius * b.pop_scale)
                    alpha = int(255 * max(0, b.pop_timer / 0.22))
                    ring_surf = pygame.Surface((sc * 2 + 4, sc * 2 + 4), pygame.SRCALPHA)
                    pygame.draw.circle(ring_surf, (*b.color, alpha),
                                       (sc + 2, sc + 2), sc, 3)
                    surface.blit(ring_surf, (int(b.x) - sc - 2, int(b.y) - sc - 2))
                # Petals
                for p in b.petals:
                    alpha = int(255 * max(0, p.lifetime / p.max_lifetime))
                    pr = max(1, int(p.radius * (p.lifetime / p.max_lifetime)))
                    psurf = pygame.Surface((pr * 2, pr * 2), pygame.SRCALPHA)
                    pygame.draw.circle(psurf, (*p.color, alpha), (pr, pr), pr)
                    surface.blit(psurf, (int(p.x) - pr, int(p.y) - pr))

    def clear(self) -> None:
        self._balloons.clear()
