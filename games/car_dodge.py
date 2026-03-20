"""
=============================================================
  CAR DODGE  –  Avoid the traffic!
  Left / Right arrows to steer  |  ESC = back  |  R = restart
=============================================================
"""

import pygame
import random
import sys
import math

W, H   = 600, 720
FPS    = 60

# ── Colours ───────────────────────────────────────────────
BG_SKY   = ( 20,  20,  45)
ROAD_COL = ( 40,  40,  45)
LANE_COL = (200, 200,  80)
GRASS_L  = ( 20,  80,  20)
GRASS_R  = ( 20,  80,  20)
TEXT_COL = (220, 220, 255)
HUD_BG   = ( 15,  15,  35)
SCORE_COL= ( 0,  220, 150)

# Road layout
ROAD_X = 120
ROAD_W = 360
LANES  = 3
LANE_W = ROAD_W // LANES

# Player car colour
P_BODY  = (50, 150, 255)
P_WIND  = (180, 220, 255)
P_WHEEL = (30, 30, 30)

# Enemy car colours
E_COLS = [
    (255, 60,  60),
    (255, 160,  0),
    (160,  60, 255),
    (255, 255,  60),
    (60,  220, 120),
]

PLAYER_W, PLAYER_H = 46, 80
ENEMY_W,  ENEMY_H  = 46, 80


# ── Drawing helpers ───────────────────────────────────────
def draw_car(surf, x, y, w, h, body_col, wind_col, facing_down=True):
    """Draw a simple pixel-art style car centred at (x, y)."""
    bx = x - w//2
    by = y - h//2

    # Body
    pygame.draw.rect(surf, body_col, (bx, by+10, w, h-20), border_radius=8)
    # Bonnet / boot
    pygame.draw.rect(surf, body_col, (bx+6, by, w-12, 18), border_radius=6)
    pygame.draw.rect(surf, body_col, (bx+6, by+h-18, w-12, 18), border_radius=6)

    # Windscreen
    if facing_down:
        pygame.draw.rect(surf, wind_col, (bx+8, by+h-32, w-16, 16), border_radius=4)
    else:
        pygame.draw.rect(surf, wind_col, (bx+8, by+16, w-16, 16), border_radius=4)

    # Wheels (4 corners)
    wr, wh = 9, 14
    for wx, wy in [(bx-4, by+12), (bx+w-5, by+12),
                   (bx-4, by+h-26), (bx+w-5, by+h-26)]:
        pygame.draw.rect(surf, P_WHEEL, (wx, wy, wr, wh), border_radius=3)

    # Headlights / tail lights
    lc = (255, 240, 150) if facing_down else (255, 60, 60)
    pygame.draw.circle(surf, lc, (bx+10, by+h-8), 5)
    pygame.draw.circle(surf, lc, (bx+w-10, by+h-8), 5)


def draw_road(surf, scroll, tick):
    """Road with scrolling lane dividers and grass shoulders."""
    # Grass
    pygame.draw.rect(surf, GRASS_L, (0, 0, ROAD_X, H))
    pygame.draw.rect(surf, GRASS_R, (ROAD_X+ROAD_W, 0, W-ROAD_X-ROAD_W, H))

    # Road
    pygame.draw.rect(surf, ROAD_COL, (ROAD_X, 0, ROAD_W, H))

    # Road edges
    pygame.draw.rect(surf, (220, 220, 220), (ROAD_X-4, 0, 6, H))
    pygame.draw.rect(surf, (220, 220, 220), (ROAD_X+ROAD_W-2, 0, 6, H))

    # Lane dashes (scroll animated)
    dash_h = 50
    gap_h  = 30
    period = dash_h + gap_h
    offset = int(scroll) % period
    for lane in range(1, LANES):
        lx = ROAD_X + lane * LANE_W - 2
        y  = -period + offset
        while y < H + period:
            pygame.draw.rect(surf, LANE_COL, (lx, y, 4, dash_h))
            y += period


# ── Enemy class ───────────────────────────────────────────
class Enemy:
    def __init__(self, speed):
        self.lane  = random.randint(0, LANES-1)
        self.x     = ROAD_X + self.lane*LANE_W + LANE_W//2
        self.y     = -ENEMY_H - random.randint(0, 200)
        self.speed = speed + random.uniform(-1, 1)
        self.col   = random.choice(E_COLS)

    def update(self):
        self.y += self.speed

    def draw(self, surf):
        draw_car(surf, self.x, self.y, ENEMY_W, ENEMY_H, self.col, (220,240,255), False)

    def rect(self):
        return pygame.Rect(self.x-ENEMY_W//2+4, self.y-ENEMY_H//2+6,
                           ENEMY_W-8, ENEMY_H-12)


# ─────────────────────────────────────────────────────────
def run_car_dodge(screen, clock):
    pygame.display.set_caption("Car Dodge 🚗")
    surf = pygame.display.set_mode((W, H))

    font_big  = pygame.font.SysFont("segoeui", 52, bold=True)
    font_med  = pygame.font.SysFont("segoeui", 28, bold=True)
    font_small= pygame.font.SysFont("segoeui", 20)

    high_score = 0

    def new_game():
        player_x = W // 2
        player_y = H - 130
        enemies  = []
        score    = 0
        speed    = 5.0
        scroll   = 0.0
        alive    = True
        spawn_cd = 0
        return player_x, player_y, enemies, score, speed, scroll, alive, spawn_cd

    px, py, enemies, score, speed, scroll, alive, spawn_cd = new_game()
    MOVE_SPEED = 5

    tick = 0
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
                if not alive and event.key == pygame.K_r:
                    px, py, enemies, score, speed, scroll, alive, spawn_cd = new_game()

        if alive:
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT]:
                px = max(ROAD_X + PLAYER_W//2 + 4, px - MOVE_SPEED)
            if keys[pygame.K_RIGHT]:
                px = min(ROAD_X + ROAD_W - PLAYER_W//2 - 4, px + MOVE_SPEED)

            # Scroll road
            scroll  += speed
            # Increase difficulty over time
            speed    = 5.0 + score * 0.008
            score   += 1

            if score > high_score:
                high_score = score

            # Spawn enemies
            spawn_cd -= 1
            if spawn_cd <= 0:
                enemies.append(Enemy(speed))
                spawn_cd = max(25, 80 - score // 200)

            # Update enemies
            enemies = [e for e in enemies if e.y < H + ENEMY_H + 50]
            player_rect = pygame.Rect(px-PLAYER_W//2+4, py-PLAYER_H//2+6,
                                      PLAYER_W-8, PLAYER_H-12)
            for e in enemies:
                e.update()
                if player_rect.colliderect(e.rect()):
                    alive = False

        # ── Draw ──────────────────────────────────────────
        surf.fill(BG_SKY)
        draw_road(surf, scroll, tick)

        for e in enemies:
            e.draw(surf)

        if alive:
            draw_car(surf, px, py, PLAYER_W, PLAYER_H, P_BODY, P_WIND, True)
        else:
            # Flash crashed car
            if (tick // 8) % 2 == 0:
                draw_car(surf, px, py, PLAYER_W, PLAYER_H, (255,80,80), (255,200,200), True)

        # HUD
        pygame.draw.rect(surf, HUD_BG, (0, 0, W, 40))
        sc_txt = font_small.render(f"Score: {score}   Best: {high_score}   Speed: {speed:.1f}", True, SCORE_COL)
        surf.blit(sc_txt, (10, 10))

        if not alive:
            ov = pygame.Surface((W, H), pygame.SRCALPHA)
            ov.fill((0,0,0,150))
            surf.blit(ov, (0,0))

            go = font_big.render("CRASH!", True, (255,60,60))
            surf.blit(go, (W//2 - go.get_width()//2, H//2 - 80))

            sc2 = font_med.render(f"Score: {score}", True, TEXT_COL)
            surf.blit(sc2, (W//2 - sc2.get_width()//2, H//2 - 10))

            hint = font_small.render("R = restart  |  ESC = back to Hub", True, (180,180,220))
            surf.blit(hint, (W//2 - hint.get_width()//2, H//2 + 40))

        # Steer hint (only first 3 seconds)
        if alive and tick < FPS * 3:
            hint = font_small.render("← → Arrow keys to steer", True, (150,150,200))
            surf.blit(hint, (W//2 - hint.get_width()//2, H - 36))

        pygame.display.flip()

    pygame.display.set_mode((900, 650))