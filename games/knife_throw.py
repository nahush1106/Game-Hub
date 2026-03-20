"""
=============================================================
  KNIFE THROWER  🔪
  Press SPACE to throw knives at the rotating target.
  Hit the carrot for bonus points. Hit another knife = GAME OVER!
  ESC = back to Hub
=============================================================
"""

import pygame
import math
import random
import sys

W, H = 700, 720
FPS  = 60

# ── Colour palette ────────────────────────────────────────
BG_TOP      = (10,   8,  20)
BG_BTM      = (25,  15,  45)
TARGET_WOOD = (160,  90,  40)
TARGET_RING = (200, 120,  50)
TARGET_DARK = (120,  60,  25)
TARGET_CTR  = (220, 180,  80)
KNIFE_COL   = (210, 220, 235)
KNIFE_SHINE = (255, 255, 255)
KNIFE_HNDL  = (130,  70,  30)
CARROT_COL  = (255, 130,   0)
CARROT_LEAF = ( 60, 180,  40)
TEXT_COL    = (230, 220, 255)
SCORE_COL   = ( 80, 220, 180)
EASY_COL    = ( 60, 200,  80)
MED_COL     = (255, 180,   0)
HARD_COL    = (255,  60,  60)
SHADOW_COL  = (  0,   0,   0)
GLOW_COL    = (255, 200,  80)

# ── Layout ────────────────────────────────────────────────
TARGET_CX   = W // 2
TARGET_CY   = 230
TARGET_R    = 110          # outer radius
KNIFE_START_Y = H - 80    # where knives wait before throw
THROW_SPEED   = 14        # pixels/frame

DIFFICULTIES = {
    "Easy":   {"speed": 1.4,  "col": EASY_COL},
    "Medium": {"speed": 2.8,  "col": MED_COL},
    "Hard":   {"speed": 5.0,  "col": HARD_COL},
}


# ─────────────────────────────────────────────────────────
# Drawing helpers
# ─────────────────────────────────────────────────────────

def draw_gradient_bg(surf):
    for y in range(H):
        t = y / H
        r = int(BG_TOP[0] + (BG_BTM[0]-BG_TOP[0])*t)
        g = int(BG_TOP[1] + (BG_BTM[1]-BG_TOP[1])*t)
        b = int(BG_TOP[2] + (BG_BTM[2]-BG_BTM[2])*t)
        pygame.draw.line(surf, (r, g, b), (0, y), (W, y))


def draw_target(surf, cx, cy, radius, angle_deg):
    """Draw a wooden dartboard-style target rotated by angle_deg."""
    # Concentric ring colours (outer → inner)
    rings = [
        (radius,       TARGET_WOOD),
        (int(radius*0.82), TARGET_RING),
        (int(radius*0.64), TARGET_DARK),
        (int(radius*0.46), TARGET_RING),
        (int(radius*0.28), TARGET_DARK),
        (int(radius*0.14), TARGET_CTR),
    ]
    # Draw shadow
    shadow_surf = pygame.Surface((radius*2+20, radius*2+20), pygame.SRCALPHA)
    pygame.draw.circle(shadow_surf, (0,0,0,80), (radius+10, radius+14), radius)
    surf.blit(shadow_surf, (cx-radius-10, cy-radius-10))

    # Draw rings (no rotation needed – circles)
    for r, col in rings:
        pygame.draw.circle(surf, col, (cx, cy), r)

    # Draw 4 radial lines (rotated) to give the wood-grain look
    for i in range(4):
        a = math.radians(angle_deg + i * 45)
        x1 = cx + int((radius-4) * math.cos(a))
        y1 = cy + int((radius-4) * math.sin(a))
        x2 = cx - int((radius-4) * math.cos(a))
        y2 = cy - int((radius-4) * math.sin(a))
        pygame.draw.line(surf, TARGET_DARK, (x1, y1), (x2, y2), 3)

    # Outer border
    pygame.draw.circle(surf, TARGET_DARK, (cx, cy), radius, 5)


def draw_knife(surf, x, y, angle_deg=270, length=52, stuck=False):
    """
    Draw a knife.
    angle_deg=270 → pointing straight up (tip at top).
    For stuck knives the angle encodes where it's embedded.
    """
    rad = math.radians(angle_deg)
    # Tip of blade
    tip_x = x + int(length * 0.55 * math.cos(rad))
    tip_y = y + int(length * 0.55 * math.sin(rad))
    # Base of blade / top of handle
    bx = x - int(length * 0.3 * math.cos(rad))
    by = y - int(length * 0.3 * math.sin(rad))
    # End of handle
    hx = x - int(length * 0.55 * math.cos(rad))
    hy = y - int(length * 0.55 * math.sin(rad))

    # Blade (sharp triangle)
    perp = math.radians(angle_deg + 90)
    w2   = 4
    l1x = bx + int(w2 * math.cos(perp))
    l1y = by + int(w2 * math.sin(perp))
    l2x = bx - int(w2 * math.cos(perp))
    l2y = by - int(w2 * math.sin(perp))
    pygame.draw.polygon(surf, KNIFE_COL, [(tip_x, tip_y), (l1x, l1y), (l2x, l2y)])
    # Shine
    pygame.draw.line(surf, KNIFE_SHINE, tip_x, tip_y,
                     (int((tip_x+bx)//2), int((tip_y+by)//2)), 1) if False else None
    pygame.draw.line(surf, KNIFE_SHINE,
                     (int((tip_x*2+bx)//3), int((tip_y*2+by)//3)),
                     (bx, by), 1)

    # Guard
    gw = 6
    g1x = bx + int(gw * math.cos(perp));  g1y = by + int(gw * math.sin(perp))
    g2x = bx - int(gw * math.cos(perp));  g2y = by - int(gw * math.sin(perp))
    pygame.draw.line(surf, (180, 180, 200), (g1x, g1y), (g2x, g2y), 3)

    # Handle
    hw = 5
    h1x = hx + int(hw * math.cos(perp)); h1y = hy + int(hw * math.sin(perp))
    h2x = hx - int(hw * math.cos(perp)); h2y = hy - int(hw * math.sin(perp))
    pygame.draw.polygon(surf, KNIFE_HNDL, [(g1x,g1y),(g2x,g2y),(h2x,h2y),(h1x,h1y)])
    # Handle wrap lines
    for t in [0.3, 0.6]:
        mx2 = int(g1x + (h1x-g1x)*t); my2 = int(g1y + (h1y-g1y)*t)
        mx3 = int(g2x + (h2x-g2x)*t); my3 = int(g2y + (h2y-g2y)*t)
        pygame.draw.line(surf, (90,45,15), (mx2,my2),(mx3,my3), 1)


def draw_carrot(surf, x, y, angle_deg):
    """Draw a small carrot at (x,y) rotated by angle_deg on the target rim."""
    rad  = math.radians(angle_deg)
    perp = math.radians(angle_deg + 90)
    length = 22

    tip_x = x + int(length * math.cos(rad))
    tip_y = y + int(length * math.sin(rad))
    bx    = x - int(8  * math.cos(rad))
    by    = y - int(8  * math.sin(rad))
    w     = 6
    l1x   = bx + int(w * math.cos(perp));  l1y = by + int(w * math.sin(perp))
    l2x   = bx - int(w * math.cos(perp));  l2y = by - int(w * math.sin(perp))
    pygame.draw.polygon(surf, CARROT_COL, [(tip_x,tip_y),(l1x,l1y),(l2x,l2y)])

    # Leaf tufts
    for off in [-12, 0, 12]:
        a2  = math.radians(angle_deg + 180 + off)
        lx2 = bx + int(12 * math.cos(a2))
        ly2 = by + int(12 * math.sin(a2))
        pygame.draw.line(surf, CARROT_LEAF, (bx, by), (lx2, ly2), 2)


def draw_diff_buttons(surf, current, font, mx, my):
    """Three difficulty buttons — returns which one is clicked."""
    labels = list(DIFFICULTIES.keys())
    total_w = 340
    bw      = 100
    gap     = 20
    start_x = W//2 - total_w//2
    by_pos  = H - 56
    bh      = 36
    rects   = []
    for i, label in enumerate(labels):
        bx = start_x + i * (bw + gap)
        r  = pygame.Rect(bx, by_pos, bw, bh)
        rects.append((r, label))
        col  = DIFFICULTIES[label]["col"]
        is_active = (label == current)
        is_hover  = r.collidepoint(mx, my)
        bg   = (*col, 200) if is_active else ((50,50,80,200) if not is_hover else (70,70,110,200))
        s    = pygame.Surface((bw, bh), pygame.SRCALPHA)
        s.fill(bg if len(bg)==4 else (*bg, 200))
        pygame.draw.rect(s, col, (0,0,bw,bh), 2, border_radius=8)
        surf.blit(s, (bx, by_pos))
        lbl = font.render(label, True, (255,255,255) if is_active else col)
        surf.blit(lbl, (bx + bw//2 - lbl.get_width()//2, by_pos + bh//2 - lbl.get_height()//2))
    return rects


# ─────────────────────────────────────────────────────────
# Game State helpers
# ─────────────────────────────────────────────────────────

def angle_on_target(knife_x, knife_y, target_x, target_y):
    """Return angle in degrees of knife position relative to target centre."""
    return math.degrees(math.atan2(knife_y - target_y, knife_x - target_x))


def point_on_rim(center_x, center_y, radius, angle_deg):
    rad = math.radians(angle_deg)
    return (center_x + int(radius * math.cos(rad)),
            center_y + int(radius * math.sin(rad)))


def knives_collide(new_x, new_y, stuck_knives, margin=20):
    for (kx, ky, _) in stuck_knives:
        if math.hypot(new_x - kx, new_y - ky) < margin:
            return True
    return False


# ─────────────────────────────────────────────────────────
def run_knife_throw(screen, clock):
    pygame.display.set_caption("Knife Thrower 🔪")
    surf = pygame.display.set_mode((W, H))

    font_big   = pygame.font.SysFont("segoeui", 58, bold=True)
    font_med   = pygame.font.SysFont("segoeui", 30, bold=True)
    font_small = pygame.font.SysFont("segoeui", 20)
    font_tiny  = pygame.font.SysFont("segoeui", 16)

    # Pre-render gradient bg
    bg_surf = pygame.Surface((W, H))
    draw_gradient_bg(bg_surf)

    high_score = 0

    def new_game():
        return dict(
            target_angle = 0.0,
            stuck_knives = [],   # list of (x, y, angle_at_embed)
            carrot_angle = random.uniform(0, 360),
            flying_knife = None,   # dict with y, speed
            score        = 0,
            alive        = True,
            can_throw    = True,
            hit_flash    = 0,
            miss_flash   = 0,
            carrot_hit   = False,
        )

    difficulty = "Medium"
    state = new_game()
    tick  = 0
    diff_rects = []

    running = True
    while running:
        clock.tick(FPS)
        tick += 1
        mx, my = pygame.mouse.get_pos()

        rot_speed = DIFFICULTIES[difficulty]["speed"]

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_SPACE:
                    if state["alive"] and state["can_throw"] and state["flying_knife"] is None:
                        state["flying_knife"] = {"y": KNIFE_START_Y}
                        state["can_throw"]    = False
                    if not state["alive"]:
                        state = new_game()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if not state["alive"]:
                    state = new_game()
                # Check difficulty buttons
                for (r, label) in diff_rects:
                    if r.collidepoint(mx, my):
                        difficulty = label

        # ── Game logic ────────────────────────────────────
        if state["alive"]:
            # Rotate target
            state["target_angle"] = (state["target_angle"] + rot_speed) % 360

            # Move carrot with target
            state["carrot_angle"] = (state["carrot_angle"] + rot_speed) % 360

            # Move flying knife
            fk = state["flying_knife"]
            if fk is not None:
                fk["y"] -= THROW_SPEED
                knife_cx = W // 2
                knife_cy = int(fk["y"])

                # Distance from target centre
                dist = math.hypot(knife_cx - TARGET_CX, knife_cy - TARGET_CY)

                if dist <= TARGET_R + 2:
                    # Embed angle
                    embed_angle = angle_on_target(knife_cx, knife_cy, TARGET_CX, TARGET_CY)
                    # Position on rim
                    rim_x, rim_y = point_on_rim(TARGET_CX, TARGET_CY,
                                                TARGET_R - 12, embed_angle)

                    # Check carrot hit
                    carrot_rim = point_on_rim(TARGET_CX, TARGET_CY,
                                              TARGET_R - 8, state["carrot_angle"])
                    if math.hypot(rim_x - carrot_rim[0], rim_y - carrot_rim[1]) < 26:
                        state["score"]      += 3
                        state["hit_flash"]   = 40
                        state["carrot_hit"]  = True
                        # Respawn carrot
                        state["carrot_angle"] = random.uniform(0, 360)
                    else:
                        state["score"] += 1

                    # Check knife-on-knife collision
                    if knives_collide(rim_x, rim_y, state["stuck_knives"]):
                        state["alive"]      = False
                        state["miss_flash"] = 60
                        if state["score"] > high_score:
                            high_score = state["score"]
                    else:
                        state["stuck_knives"].append((rim_x, rim_y, embed_angle))

                    state["flying_knife"] = None
                    state["can_throw"]    = True

                elif knife_cy < -20:
                    # Missed (flew off screen – shouldn't happen but safety net)
                    state["flying_knife"] = None
                    state["can_throw"]    = True

            # Decay flash
            if state["hit_flash"]  > 0: state["hit_flash"]  -= 1
            if state["miss_flash"] > 0: state["miss_flash"] -= 1

        # ── Draw ──────────────────────────────────────────
        surf.blit(bg_surf, (0, 0))

        # Glow under target when hit
        if state["hit_flash"] > 0:
            alpha = int(state["hit_flash"] / 40 * 160)
            glow  = pygame.Surface((TARGET_R*2+60, TARGET_R*2+60), pygame.SRCALPHA)
            pygame.draw.circle(glow, (*GLOW_COL, alpha),
                               (TARGET_R+30, TARGET_R+30), TARGET_R+20)
            surf.blit(glow, (TARGET_CX-TARGET_R-30, TARGET_CY-TARGET_R-30))

        # Target
        draw_target(surf, TARGET_CX, TARGET_CY, TARGET_R, state["target_angle"])

        # Carrot on target rim
        if not state.get("carrot_hit"):
            cx2, cy2 = point_on_rim(TARGET_CX, TARGET_CY, TARGET_R - 8, state["carrot_angle"])
            draw_carrot(surf, cx2, cy2, state["carrot_angle"])

        # Stuck knives (rotate with target)
        # Each knife was embedded at a certain world angle; now rotated by target_angle delta.
        # We store them as relative angles: initial angle is embed_angle_at_embed.
        # Actually we track absolute angles; update each stuck knife angle too.
        rotated_stuck = []
        for (kx, ky, ka) in state["stuck_knives"]:
            # Recompute position based on rotating angle
            new_angle = ka + rot_speed
            rx, ry    = point_on_rim(TARGET_CX, TARGET_CY, TARGET_R - 12, new_angle)
            rotated_stuck.append((rx, ry, new_angle))
            draw_knife(surf, rx, ry, new_angle + 90, stuck=True)
        state["stuck_knives"] = rotated_stuck

        # Flying knife
        if state["flying_knife"] is not None:
            draw_knife(surf, W//2, state["flying_knife"]["y"], 270)

        # Waiting knife at bottom (next throw)
        if state["alive"] and state["flying_knife"] is None:
            # Idle bob
            bob = int(4 * math.sin(tick * 0.08))
            draw_knife(surf, W//2, KNIFE_START_Y + bob, 270)

        # HUD – score
        sc  = font_med.render(f"Score: {state['score']}   Best: {high_score}", True, SCORE_COL)
        surf.blit(sc, (W//2 - sc.get_width()//2, 14))

        # Miss flash overlay
        if state["miss_flash"] > 0:
            alpha = int(state["miss_flash"] / 60 * 120)
            ov    = pygame.Surface((W, H), pygame.SRCALPHA)
            ov.fill((255, 30, 30, alpha))
            surf.blit(ov, (0, 0))

        # Hit flash label
        if state["carrot_hit"] and state["hit_flash"] > 0:
            plus = font_med.render("+3  CARROT! 🥕", True, CARROT_COL)
            surf.blit(plus, (W//2 - plus.get_width()//2, TARGET_CY + TARGET_R + 16))
            if state["hit_flash"] == 1:
                state["carrot_hit"] = False

        # Game over screen
        if not state["alive"]:
            ov2 = pygame.Surface((W, H), pygame.SRCALPHA)
            ov2.fill((0, 0, 0, 160))
            surf.blit(ov2, (0,0))
            go = font_big.render("💥  KNIFE HIT!", True, (255, 60, 60))
            surf.blit(go, (W//2 - go.get_width()//2, H//2 - 90))
            sc2 = font_med.render(f"Final Score: {state['score']}", True, TEXT_COL)
            surf.blit(sc2, (W//2 - sc2.get_width()//2, H//2 - 10))
            hint2 = font_small.render("SPACE or Click to restart  |  ESC = Hub", True, (180,180,220))
            surf.blit(hint2, (W//2 - hint2.get_width()//2, H//2 + 44))

        # Difficulty buttons
        pygame.draw.rect(surf, (15,10,30), (0, H-70, W, 70))
        diff_label = font_tiny.render("DIFFICULTY:", True, (140,130,180))
        surf.blit(diff_label, (W//2 - 220, H - 48))
        diff_rects = draw_diff_buttons(surf, difficulty, font_small, mx, my)

        # Throw hint
        if state["alive"]:
            hint = font_tiny.render("SPACE = throw knife", True, (100,100,150))
            surf.blit(hint, (W//2 - hint.get_width()//2, H - 86))

        pygame.display.flip()

    pygame.display.set_mode((900, 650))