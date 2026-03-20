"""
=============================================================
  SNAKE GAME
  Arrow keys to move  |  Eat food to grow  |  Don't crash!
=============================================================
"""

import pygame
import random
import sys

# ── Palette ───────────────────────────────────────────────
BG          = (10,  20,  10)
GRID_COL    = (18,  35,  18)
SNAKE_HEAD  = ( 50, 220,  50)
SNAKE_BODY  = ( 30, 170,  30)
FOOD_COL    = (255,  60,  60)
FOOD_GLOW   = (255, 120,  80)
TEXT_COL    = (220, 255, 220)
OVERLAY_COL = (  0,   0,   0, 180)
SCORE_COL   = (0,   255, 150)

CELL  = 28          # grid cell size in pixels
COLS  = 28          # number of columns
ROWS  = 22          # number of rows
W     = COLS * CELL  # 784
H     = ROWS * CELL  # 616
FPS   = 9           # snake speed (ticks per second)


# ── Helpers ───────────────────────────────────────────────
def cell_rect(cx, cy):
    """Return the pygame.Rect for a grid cell."""
    return pygame.Rect(cx * CELL + 2, cy * CELL + 2, CELL - 4, CELL - 4)


def random_food(snake):
    """Spawn food in a free cell."""
    occupied = set(snake)
    while True:
        pos = (random.randint(0, COLS-1), random.randint(0, ROWS-1))
        if pos not in occupied:
            return pos


def draw_grid(surf):
    for x in range(0, W, CELL):
        pygame.draw.line(surf, GRID_COL, (x, 0), (x, H))
    for y in range(0, H, CELL):
        pygame.draw.line(surf, GRID_COL, (0, y), (W, y))


def draw_snake(surf, snake, tick):
    for i, (cx, cy) in enumerate(snake):
        r = cell_rect(cx, cy)
        if i == 0:                           # head
            pygame.draw.rect(surf, SNAKE_HEAD, r, border_radius=6)
            # Eyes
            ex = r.x + (8 if True else r.width-10)
            pygame.draw.circle(surf, (0,0,0), (r.x+8,  r.y+8),  3)
            pygame.draw.circle(surf, (0,0,0), (r.x+r.width-8, r.y+8), 3)
        else:
            # Gradient from bright to dark along body
            t   = i / max(len(snake)-1, 1)
            col = (
                int(SNAKE_BODY[0] + (SNAKE_HEAD[0]-SNAKE_BODY[0]) * (1-t)),
                int(SNAKE_BODY[1] + (SNAKE_HEAD[1]-SNAKE_BODY[1]) * (1-t)),
                int(SNAKE_BODY[2] + (SNAKE_HEAD[2]-SNAKE_BODY[2]) * (1-t)),
            )
            pygame.draw.rect(surf, col, r, border_radius=5)


def draw_food(surf, fx, fy, tick):
    """Pulsing food circle."""
    import math
    r    = cell_rect(fx, fy)
    cx   = r.centerx
    cy   = r.centery
    rad  = 10 + int(2 * math.sin(tick * 0.25))
    # Glow ring
    glow = pygame.Surface((CELL*2, CELL*2), pygame.SRCALPHA)
    pygame.draw.circle(glow, (*FOOD_GLOW, 60), (CELL, CELL), rad+5)
    surf.blit(glow, (cx - CELL, cy - CELL))
    pygame.draw.circle(surf, FOOD_COL, (cx, cy), rad)
    pygame.draw.circle(surf, (255,180,180), (cx-3, cy-3), 4)


def draw_hud(surf, score, high, font):
    label = font.render(f"Score: {score}   Best: {high}", True, SCORE_COL)
    surf.blit(label, (10, 8))


def draw_overlay(surf, w, h, title, lines, font_big, font_med):
    ov = pygame.Surface((w, h), pygame.SRCALPHA)
    ov.fill((0, 0, 0, 170))
    surf.blit(ov, (0, 0))

    t = font_big.render(title, True, (255, 80, 80))
    surf.blit(t, (w//2 - t.get_width()//2, h//2 - 90))

    for i, line in enumerate(lines):
        l = font_med.render(line, True, TEXT_COL)
        surf.blit(l, (w//2 - l.get_width()//2, h//2 - 20 + i*36))


# ─────────────────────────────────────────────────────────
def run_snake(screen, clock):
    """Entry point called from main hub."""
    pygame.display.set_caption("Snake 🐍")

    # Resize window to fit snake grid
    surf = pygame.display.set_mode((W, H + 36))  # extra bar for HUD

    font_big = pygame.font.SysFont("segoeui", 52, bold=True)
    font_med = pygame.font.SysFont("segoeui", 24)
    font_hud = pygame.font.SysFont("segoeui", 20, bold=True)

    high_score = 0

    def new_game():
        snake = [(COLS//2, ROWS//2), (COLS//2-1, ROWS//2), (COLS//2-2, ROWS//2)]
        direction = (1, 0)
        food  = random_food(snake)
        score = 0
        alive = True
        return snake, direction, food, score, alive

    snake, direction, food, score, alive = new_game()
    pending_dir = direction
    tick = 0
    game_over_tick = 0

    running = True
    while running:
        clock.tick(FPS)
        tick += 1

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                # Direction (can't reverse)
                if alive:
                    if event.key == pygame.K_UP    and direction != (0,  1): pending_dir = (0, -1)
                    if event.key == pygame.K_DOWN  and direction != (0, -1): pending_dir = (0,  1)
                    if event.key == pygame.K_LEFT  and direction != (1,  0): pending_dir = (-1, 0)
                    if event.key == pygame.K_RIGHT and direction != (-1, 0): pending_dir = (1,  0)
                if not alive and event.key == pygame.K_r:
                    snake, direction, food, score, alive = new_game()
                    pending_dir = direction
                    tick = 0

        if alive:
            direction = pending_dir
            head = (snake[0][0] + direction[0], snake[0][1] + direction[1])

            # Wall collision
            if not (0 <= head[0] < COLS and 0 <= head[1] < ROWS):
                alive = False
                game_over_tick = tick
            elif head in snake:        # Self collision
                alive = False
                game_over_tick = tick
            else:
                snake.insert(0, head)
                if head == food:
                    score += 10
                    if score > high_score: high_score = score
                    food = random_food(snake)
                else:
                    snake.pop()

        # ── Draw ──────────────────────────────────────────
        surf.fill(BG)
        # HUD bar
        pygame.draw.rect(surf, (15, 30, 15), (0, 0, W, 32))
        draw_hud(surf, score, high_score, font_hud)

        # Game area (offset by HUD height)
        game_surf = pygame.Surface((W, H))
        game_surf.fill(BG)
        draw_grid(game_surf)
        draw_food(game_surf, food[0], food[1], tick)
        draw_snake(game_surf, snake, tick)
        surf.blit(game_surf, (0, 36))

        if not alive:
            elapsed = tick - game_over_tick
            draw_overlay(surf, W, H+36, "GAME OVER",
                         [f"Score: {score}", "Press R to restart  |  ESC to quit"],
                         font_big, font_med)

        pygame.display.flip()

    # Restore hub window size
    pygame.display.set_mode((900, 650))