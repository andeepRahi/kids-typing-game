# kids_typing_tutor_v2.py
# Build V2 Kids Tutor (Pygame)
# Install:
# pip install pygame

import pygame
import random
import string
import math
import sys

# -----------------------
# INIT
# -----------------------
pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 1100, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Kids Tutor V2 - Balloon Pop")

clock = pygame.time.Clock()

# -----------------------
# COLORS
# -----------------------
WHITE = (255, 255, 255)
BLACK = (40, 40, 40)
BLUE = (100, 170, 255)
GREEN = (70, 220, 120)
RED = (255, 100, 100)
YELLOW = (255, 220, 0)
PURPLE = (180, 110, 255)
PINK = (255, 140, 200)
SKY = (210, 240, 255)
ORANGE = (255, 180, 80)

# -----------------------
# FONTS
# -----------------------
title_font = pygame.font.SysFont("arial", 54, bold=True)
big_font = pygame.font.SysFont("arial", 52, bold=True)
mid_font = pygame.font.SysFont("arial", 34, bold=True)
small_font = pygame.font.SysFont("arial", 24)

# -----------------------
# GAME DATA
# -----------------------
score = 0
coins = 0
lives = 5
level = 1
message = "Pop the balloons by typing letters!"
message_timer = 0

letters = list(string.ascii_uppercase)

# -----------------------
# BALLOON CLASS
# -----------------------
class Balloon:
    def __init__(self):
        self.letter = random.choice(letters)
        self.x = random.randint(80, WIDTH - 80)
        self.y = HEIGHT + random.randint(50, 400)
        self.speed = random.uniform(1.0, 2.5)
        self.radius = 45
        self.color = random.choice([RED, BLUE, GREEN, PURPLE, PINK, ORANGE])

    def move(self):
        self.y -= self.speed + (level * 0.15)

    def draw(self):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.line(screen, BLACK, (self.x, self.y + 45), (self.x, self.y + 70), 2)

        txt = big_font.render(self.letter, True, WHITE)
        rect = txt.get_rect(center=(self.x, self.y))
        screen.blit(txt, rect)

# -----------------------
# HELPERS
# -----------------------
balloons = []

def spawn_balloons():
    while len(balloons) < min(3 + level, 8):
        balloons.append(Balloon())

def draw_text(text, font, color, x, y, center=False):
    img = font.render(text, True, color)
    rect = img.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    screen.blit(img, rect)

def panda(x, y):
    pygame.draw.circle(screen, WHITE, (x, y), 45)
    pygame.draw.circle(screen, BLACK, (x - 25, y - 30), 18)
    pygame.draw.circle(screen, BLACK, (x + 25, y - 30), 18)
    pygame.draw.circle(screen, BLACK, (x - 15, y - 5), 6)
    pygame.draw.circle(screen, BLACK, (x + 15, y - 5), 6)
    pygame.draw.circle(screen, BLACK, (x, y + 10), 8)

def star(x, y):
    pygame.draw.circle(screen, YELLOW, (x, y), 10)

def level_up():
    global level
    level = score // 10 + 1

def draw_ui():
    screen.fill(SKY)

    # clouds
    pygame.draw.circle(screen, WHITE, (130, 80), 35)
    pygame.draw.circle(screen, WHITE, (170, 70), 30)
    pygame.draw.circle(screen, WHITE, (210, 80), 35)

    pygame.draw.circle(screen, WHITE, (850, 90), 35)
    pygame.draw.circle(screen, WHITE, (890, 70), 30)
    pygame.draw.circle(screen, WHITE, (930, 90), 35)

    draw_text("🎈 Balloon Pop Typing Game 🎈", title_font, PURPLE, WIDTH//2, 35, True)

    draw_text(f"Score: {score}", small_font, BLACK, 20, 20)
    draw_text(f"Coins: {coins}", small_font, BLACK, 20, 50)
    draw_text(f"Lives: {lives}", small_font, RED, 20, 80)
    draw_text(f"Level: {level}", small_font, BLACK, 20, 110)

    # mascot
    panda(980, 620)
    draw_text("Great Job!", small_font, BLACK, 900, 560)

    # stars
    for i in range(score % 10):
        star(350 + i * 25, 90)

    # ground
    pygame.draw.rect(screen, GREEN, (0, HEIGHT - 60, WIDTH, 60))

    draw_text(message, small_font, BLACK, WIDTH//2, HEIGHT - 30, True)

# -----------------------
# GAME OVER
# -----------------------
def game_over():
    while True:
        screen.fill(WHITE)
        draw_text("GAME OVER", title_font, RED, WIDTH//2, 220, True)
        draw_text(f"Final Score: {score}", mid_font, BLACK, WIDTH//2, 320, True)
        draw_text("Press R to Restart | Q to Quit", small_font, BLUE, WIDTH//2, 430, True)
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    pygame.quit()
                    sys.exit()
                if event.key == pygame.K_r:
                    main()

# -----------------------
# MAIN
# -----------------------
def main():
    global score, coins, lives, level, message

    score = 0
    coins = 0
    lives = 5
    level = 1
    balloons.clear()

    while True:
        clock.tick(60)

        spawn_balloons()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                key = pygame.key.name(event.key).upper()

                popped = False

                for b in balloons[:]:
                    if key == b.letter:
                        balloons.remove(b)
                        score += 1
                        coins += 2
                        message = "⭐ Awesome! Balloon Popped!"
                        popped = True
                        level_up()
                        break

                if not popped and len(key) == 1:
                    message = "😊 Try Again!"

        # move balloons
        for b in balloons[:]:
            b.move()
            if b.y < -50:
                balloons.remove(b)
                lives -= 1
                message = "😢 Balloon Escaped!"

        # draw
        draw_ui()

        for b in balloons:
            b.draw()

        pygame.display.update()

        if lives <= 0:
            game_over()

# -----------------------
# START
# -----------------------
main()