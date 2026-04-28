from __future__ import annotations
import pygame
import random
import math
from dataclasses import dataclass

COLORS = [
    (255, 89,  94),
    (255, 202, 58),
    (138, 201, 38),
    (25,  130, 196),
    (255, 129, 74),
    (162, 86,  175),
    (255, 255, 255),
    (255, 20,  147),
    (0,   255, 200),
]

GRAVITY = 420.0
DRAG    = 0.985


@dataclass
class _Particle:
    x: float
    y: float
    vx: float
    vy: float
    color: tuple
    w: int
    h: int
    rotation: float
    rot_speed: float
    lifetime: float
    max_lifetime: float


class ConfettiSystem:
    def __init__(self):
        self.particles: list[_Particle] = []

    def burst(self, x: int, y: int, count: int = 80) -> None:
        for _ in range(count):
            angle = random.uniform(-math.pi, math.pi)
            speed = random.uniform(160, 520)
            lt = random.uniform(1.8, 3.6)
            self.particles.append(_Particle(
                x=x + random.randint(-60, 60),
                y=y,
                vx=math.cos(angle) * speed,
                vy=random.uniform(-620, -180),
                color=random.choice(COLORS),
                w=random.randint(6, 14),
                h=random.randint(3, 7),
                rotation=random.uniform(0, 360),
                rot_speed=random.uniform(-280, 280),
                lifetime=lt,
                max_lifetime=lt,
            ))

    def shower(self, screen_w: int, screen_h: int, count: int = 200) -> None:
        origins = [
            (screen_w // 2, -10),
            (screen_w // 4, -10),
            (3 * screen_w // 4, -10),
        ]
        per = count // len(origins)
        for ox, oy in origins:
            self.burst(ox, oy, per)

    def update(self, dt: float) -> None:
        alive = []
        for p in self.particles:
            p.lifetime -= dt
            if p.lifetime <= 0:
                continue
            p.vy  += GRAVITY * dt
            p.vx  *= DRAG
            p.x   += p.vx * dt
            p.y   += p.vy * dt
            p.rotation += p.rot_speed * dt
            alive.append(p)
        self.particles = alive

    def draw(self, surface: pygame.Surface) -> None:
        for p in self.particles:
            alpha = int(255 * max(0, p.lifetime / p.max_lifetime))
            pw, ph = max(2, p.w), max(2, p.h)
            ps = pygame.Surface((pw, ph), pygame.SRCALPHA)
            ps.fill((*p.color, alpha))
            rotated = pygame.transform.rotate(ps, p.rotation)
            rect = rotated.get_rect(center=(int(p.x), int(p.y)))
            surface.blit(rotated, rect)

    def is_alive(self) -> bool:
        return len(self.particles) > 0

    def clear(self) -> None:
        self.particles.clear()
