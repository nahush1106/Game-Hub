"""
=============================================================
  GAME HUB - Main Launcher
  A professional game launcher built with Python & Pygame
=============================================================
"""

import pygame
import sys
import math
import os

# ── Import individual games ───────────────────────────────
from games.snake       import run_snake
from games.tictactoe   import run_tictactoe
from games.rps         import run_rps
from games.car_dodge   import run_car_dodge
from games.knife_throw import run_knife_throw

# ── Initialise Pygame ─────────────────────────────────────
pygame.init()
pygame.mixer.init()

# ── Constants ─────────────────────────────────────────────
WIDTH, HEIGHT = 900, 650
FPS           = 60
TITLE         = "🎮  GAME  HUB"

# Colour palette
BG_TOP        = (10,  10,  30)
BG_BTM        = (20,  30,  60)
ACCENT        = (0,  200, 255)
ACCENT2       = (180,  0, 255)
WHITE         = (255, 255, 255)
GREY          = (180, 180, 200)
DARK          = ( 20,  20,  40)
BTN_NORMAL    = ( 25,  35,  70)
BTN_HOVER     = ( 40,  55, 120)
BTN_BORDER    = (  0, 180, 255)
SHADOW        = (  0,   0,   0, 120)

# Game catalogue  ─────────────────────────────────────────
GAMES = [
    {"name": "🐍  Snake",           "desc": "Classic snake – eat, grow, survive!",      "fn": run_snake,     "color": (0, 210, 80)},
    {"name": "❌  Tic Tac Toe",     "desc": "Two-player X vs O battle.",                "fn": run_tictactoe, "color": (255, 200, 0)},
    {"name": "✊  Rock Paper Scissors","desc": "Beat the computer – best of luck!",     "fn": run_rps,       "color": (255, 100, 50)},
    {"name": "🚗  Car Dodge",        "desc": "Dodge traffic – survive as long as you can!", "fn": run_car_dodge,   "color": (0, 180, 255)},
    {"name": "🔪  Knife Thrower",   "desc": "Throw knives – hit the carrot, miss the blades!", "fn": run_knife_throw, "color": (220, 80, 255)},
]

# ── Fonts ──────────────────────────────────────────────────
def load_fonts():
    big   = pygame.font.SysFont("segoeui", 64, bold=True)
    med   = pygame.font.SysFont("segoeui", 28, bold=True)
    small = pygame.font.SysFont("segoeui", 18)
    tiny  = pygame.font.SysFont("segoeui", 14)
    return big, med, small, tiny


# ─────────────────────────────────────────────────────────
class Particle:
    """Simple floating star particle for the background."""
    def __init__(self, w, h):
        import random
        self.x  = random.randint(0, w)
        self.y  = random.randint(0, h)
        self.r  = random.uniform(0.5, 2.5)
        self.vy = random.uniform(0.1, 0.5)
        self.vx = random.uniform(-0.15, 0.15)
        self.alpha = random.randint(80, 255)
        self.w, self.h = w, h

    def update(self):
        self.y -= self.vy
        self.x += self.vx
        if self.y < -5:
            self.y = self.h + 5
        if self.x < 0:   self.x = self.w
        if self.x > self.w: self.x = 0

    def draw(self, surf):
        s = pygame.Surface((int(self.r*2+2), int(self.r*2+2)), pygame.SRCALPHA)
        pygame.draw.circle(s, (255, 255, 255, self.alpha), (int(self.r+1), int(self.r+1)), int(self.r))
        surf.blit(s, (int(self.x), int(self.y)))


# ─────────────────────────────────────────────────────────
class Button:
    """Animated game-select button."""
    CARD_W, CARD_H = 380, 100

    def __init__(self, x, y, game, font_med, font_small):
        self.rect       = pygame.Rect(x, y, self.CARD_W, self.CARD_H)
        self.game       = game
        self.font_med   = font_med
        self.font_small = font_small
        self.hover      = False
        self.scale      = 1.0          # for hover scale animation
        self.click_anim = 0            # shrink on click

    def update(self, mx, my):
        self.hover = self.rect.collidepoint(mx, my)
        target     = 1.04 if self.hover else 1.0
        self.scale += (target - self.scale) * 0.15
        if self.click_anim > 0:
            self.click_anim -= 1

    def draw(self, surf, tick):
        sw   = int(self.CARD_W * self.scale)
        sh   = int(self.CARD_H * self.scale)
        dx   = (self.CARD_W - sw) // 2
        dy   = (self.CARD_H - sh) // 2
        rx   = self.rect.x + dx
        ry   = self.rect.y + dy

        # Shadow
        shadow_surf = pygame.Surface((sw + 10, sh + 10), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surf, (0,0,0,80), (5, 5, sw, sh), border_radius=16)
        surf.blit(shadow_surf, (rx-3, ry+6))

        # Card body
        body = pygame.Surface((sw, sh), pygame.SRCALPHA)
        col  = BTN_HOVER if self.hover else BTN_NORMAL
        pygame.draw.rect(body, (*col, 230), (0, 0, sw, sh), border_radius=16)
        # Coloured left stripe
        pygame.draw.rect(body, (*self.game["color"], 220), (0, 0, 8, sh), border_radius=16)
        surf.blit(body, (rx, ry))

        # Border glow when hovered
        if self.hover:
            glow = pygame.Surface((sw+4, sh+4), pygame.SRCALPHA)
            pulse = int(80 + 60 * math.sin(tick * 0.07))
            pygame.draw.rect(glow, (*self.game["color"], pulse), (0, 0, sw+4, sh+4), 2, border_radius=17)
            surf.blit(glow, (rx-2, ry-2))

        # Texts
        name_surf = self.font_med.render(self.game["name"], True, WHITE)
        desc_surf = self.font_small.render(self.game["desc"], True, GREY)
        surf.blit(name_surf, (rx + 22, ry + 18))
        surf.blit(desc_surf, (rx + 22, ry + 60))

        # Arrow icon on right
        arr_col = self.game["color"] if self.hover else (80,80,120)
        ax, ay  = rx + sw - 36, ry + sh//2
        pygame.draw.polygon(surf, arr_col, [(ax,ay-10),(ax+18,ay),(ax,ay+10)])

    def is_clicked(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.click_anim = 6
                return True
        return False


# ─────────────────────────────────────────────────────────
def draw_gradient_bg(surf, w, h):
    """Vertical gradient background."""
    for y in range(h):
        t   = y / h
        r   = int(BG_TOP[0] + (BG_BTM[0]-BG_TOP[0]) * t)
        g   = int(BG_TOP[1] + (BG_BTM[1]-BG_TOP[1]) * t)
        b   = int(BG_TOP[2] + (BG_BTM[2]-BG_TOP[2]) * t)
        pygame.draw.line(surf, (r,g,b), (0,y), (w,y))


def draw_header(surf, font_big, font_small, tick, w):
    """Animated title + subtitle."""
    pulse  = 1.0 + 0.03 * math.sin(tick * 0.04)
    title  = font_big.render(TITLE, True, WHITE)
    tw, th = title.get_size()
    scaled = pygame.transform.smoothscale(title, (int(tw*pulse), int(th*pulse)))
    surf.blit(scaled, (w//2 - scaled.get_width()//2, 28))

    # Glowing underline
    lw     = 280
    lx     = w//2 - lw//2
    for i in range(3):
        alpha = 200 - i*60
        glw   = pygame.Surface((lw, 4), pygame.SRCALPHA)
        glw.fill((*ACCENT, alpha))
        surf.blit(glw, (lx, 104 + i))

    sub = font_small.render("Choose a game and start playing!", True, GREY)
    surf.blit(sub, (w//2 - sub.get_width()//2, 118))


def draw_footer(surf, font_tiny, w, h):
    txt = font_tiny.render("ESC / Q  – quit  |  Hover a card and click to launch", True, (100,100,140))
    surf.blit(txt, (w//2 - txt.get_width()//2, h - 26))


# ─────────────────────────────────────────────────────────
def main():
    screen  = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Game Hub")
    clock   = pygame.time.Clock()

    font_big, font_med, font_small, font_tiny = load_fonts()

    # Build buttons — first 4 in 2×2 grid, 5th centred below
    buttons = []
    cols  = 2
    pad_x, pad_y = 60, 160
    gap_x, gap_y = 30, 20
    for i, game in enumerate(GAMES):
        if i < 4:
            col = i % cols
            row = i // cols
            bx  = pad_x + col * (Button.CARD_W + gap_x)
            by  = pad_y + row * (Button.CARD_H + gap_y)
        else:
            # 5th card centred
            bx  = WIDTH // 2 - Button.CARD_W // 2
            by  = pad_y + 2 * (Button.CARD_H + gap_y)
        buttons.append(Button(bx, by, game, font_med, font_small))

    # Particles
    import random
    particles = [Particle(WIDTH, HEIGHT) for _ in range(110)]

    # Pre-render static gradient to a surface for speed
    bg_surf = pygame.Surface((WIDTH, HEIGHT))
    draw_gradient_bg(bg_surf, WIDTH, HEIGHT)

    tick = 0
    running = True

    while running:
        clock.tick(FPS)
        tick += 1
        mx, my = pygame.mouse.get_pos()

        # ── Events ────────────────────────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False
            for btn in buttons:
                if btn.is_clicked(event):
                    # Launch the game – it runs in its own loop
                    btn.game["fn"](screen, clock)
                    # Restore display caption after returning
                    pygame.display.set_caption("Game Hub")

        # ── Update ────────────────────────────────────────
        for p in particles: p.update()
        for btn in buttons: btn.update(mx, my)

        # ── Draw ──────────────────────────────────────────
        screen.blit(bg_surf, (0, 0))
        for p in particles: p.draw(screen)

        draw_header(screen, font_big, font_small, tick, WIDTH)
        for btn in buttons:
            btn.draw(screen, tick)
        draw_footer(screen, font_tiny, WIDTH, HEIGHT)

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()