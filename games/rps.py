"""
=============================================================
  ROCK PAPER SCISSORS  –  Player vs Computer
  Click a button to throw  |  ESC = back
=============================================================
"""

import pygame
import random
import sys
import math

W, H = 700, 580

BG       = (15, 10, 30)
TEXT_COL = (220, 220, 255)
WIN_COL  = ( 80, 255, 130)
LOSE_COL = (255,  80,  80)
DRAW_COL = (255, 200,   0)
BTN_COL  = ( 30,  30,  70)
BTN_HOV  = ( 50,  50, 120)
BTN_BOR  = (100, 100, 200)

CHOICES = ["Rock", "Paper", "Scissors"]
EMOJIS  = {"Rock": "✊", "Paper": "✋", "Scissors": "✌️"}

BEATS = {"Rock": "Scissors", "Paper": "Rock", "Scissors": "Paper"}


# ── Draw helpers ──────────────────────────────────────────
def draw_choice_circle(surf, cx, cy, choice, label, font, is_hover=False):
    """Draw a circular button with emoji-style symbol."""
    r = 72
    col = BTN_HOV if is_hover else BTN_COL

    # Shadow
    s = pygame.Surface((r*2+20, r*2+20), pygame.SRCALPHA)
    pygame.draw.circle(s, (0,0,0,80), (r+10, r+12), r)
    surf.blit(s, (cx-r-10+10, cy-r-10+12))

    # Circle body
    pygame.draw.circle(surf, col, (cx, cy), r)
    border = BTN_BOR if not is_hover else (180, 180, 255)
    pygame.draw.circle(surf, border, (cx, cy), r, 3)

    # Emoji text
    em   = font.render(EMOJIS[choice], True, TEXT_COL)
    surf.blit(em, (cx - em.get_width()//2, cy - em.get_height()//2 - 8))

    # Label below
    lf  = pygame.font.SysFont("segoeui", 18, bold=True)
    lbl = lf.render(label, True, TEXT_COL)
    surf.blit(lbl, (cx - lbl.get_width()//2, cy + r + 8))


def draw_result_symbol(surf, cx, cy, choice, col, font):
    """Large symbol in result area."""
    em  = font.render(EMOJIS[choice], True, col)
    surf.blit(em, (cx - em.get_width()//2, cy - em.get_height()//2))


# ─────────────────────────────────────────────────────────
def run_rps(screen, clock):
    pygame.display.set_caption("Rock Paper Scissors ✊")
    surf = pygame.display.set_mode((W, H))

    font_big  = pygame.font.SysFont("segoeui", 52, bold=True)
    font_med  = pygame.font.SysFont("segoeui", 30, bold=True)
    font_em   = pygame.font.SysFont("segoeuiemoji", 52)  # emoji font
    font_small= pygame.font.SysFont("segoeui", 20)

    p_score  = 0
    c_score  = 0
    draws    = 0

    player_choice = None
    comp_choice   = None
    result_text   = ""
    result_col    = TEXT_COL
    anim_tick     = 0
    show_result   = False

    # Button centres (3 across)
    btn_y  = 360
    btn_xs = [W//2 - 200, W//2, W//2 + 200]
    btn_r  = 72

    def resolve(pc):
        nonlocal player_choice, comp_choice, result_text, result_col, anim_tick, show_result
        player_choice = pc
        comp_choice   = random.choice(CHOICES)
        if player_choice == comp_choice:
            result_text = "DRAW!"
            result_col  = DRAW_COL
            nonlocal draws
            draws += 1
        elif BEATS[player_choice] == comp_choice:
            result_text = "YOU WIN! 🎉"
            result_col  = WIN_COL
            nonlocal p_score
            p_score += 1
        else:
            result_text = "YOU LOSE 😞"
            result_col  = LOSE_COL
            nonlocal c_score
            c_score += 1
        anim_tick  = 0
        show_result = True

    running = True
    tick    = 0
    while running:
        clock.tick(60)
        tick += 1
        if show_result: anim_tick += 1
        mx, my = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_r:
                    player_choice = comp_choice = None
                    show_result = False
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i, (bx, by) in enumerate([(bx, btn_y) for bx in btn_xs]):
                    dist = math.hypot(mx - bx, my - by)
                    if dist <= btn_r:
                        resolve(CHOICES[i])

        # ── Draw ──────────────────────────────────────────
        surf.fill(BG)

        # Title
        t = font_big.render("Rock Paper Scissors", True, TEXT_COL)
        surf.blit(t, (W//2 - t.get_width()//2, 18))

        # Score bar
        sc = font_small.render(
            f"You: {p_score}   Draws: {draws}   CPU: {c_score}", True, (180,180,220))
        surf.blit(sc, (W//2 - sc.get_width()//2, 80))

        # Divider
        pygame.draw.line(surf, (50,50,100), (60, 108), (W-60, 108), 2)

        # Result area
        if show_result:
            # Player symbol
            lbl = font_small.render("YOU", True, (150,150,200))
            surf.blit(lbl, (W//4 - lbl.get_width()//2, 120))
            draw_result_symbol(surf, W//4, 185, player_choice, WIN_COL, font_em)

            # vs
            vs = font_med.render("vs", True, (100,100,140))
            surf.blit(vs, (W//2 - vs.get_width()//2, 165))

            # CPU symbol
            lbl2 = font_small.render("CPU", True, (150,150,200))
            surf.blit(lbl2, (3*W//4 - lbl2.get_width()//2, 120))
            draw_result_symbol(surf, 3*W//4, 185, comp_choice, LOSE_COL, font_em)

            # Result text (with bounce-in)
            scale  = min(1.0, anim_tick / 15)
            rt     = font_big.render(result_text, True, result_col)
            scaled = pygame.transform.smoothscale(rt,
                         (int(rt.get_width()*scale), int(rt.get_height()*scale)))
            surf.blit(scaled, (W//2 - scaled.get_width()//2, 255))
        else:
            instr = font_med.render("Choose your weapon!", True, (180,180,220))
            surf.blit(instr, (W//2 - instr.get_width()//2, 170))

        # Choice buttons
        for i, (bx, choice) in enumerate(zip(btn_xs, CHOICES)):
            dist   = math.hypot(mx - bx, my - btn_y)
            hover  = dist <= btn_r
            draw_choice_circle(surf, bx, btn_y, choice, choice, font_em, hover)

        # Hint
        hint = font_small.render("Click a button to play  |  R = reset  |  ESC = back", True, (90,90,130))
        surf.blit(hint, (W//2 - hint.get_width()//2, H - 28))

        pygame.display.flip()

    pygame.display.set_mode((900, 650))