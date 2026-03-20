"""
=============================================================
  TIC TAC TOE  –  Two-Player
  Click a square to place X or O  |  R = restart  |  ESC = back
=============================================================
"""

import pygame
import sys

W, H = 600, 680
CELL = 160   # inner cell size

# ── Colours ───────────────────────────────────────────────
BG        = ( 15,  15,  35)
LINE_COL  = ( 80,  80, 160)
X_COL     = (255,  80,  80)
O_COL     = ( 80, 200, 255)
WIN_LINE  = (255, 220,   0)
TEXT_COL  = (220, 220, 255)
HOVER_COL = ( 30,  30,  60)


def cell_center(row, col):
    ox = (W - 3*CELL) // 2
    oy = 120
    return ox + col*CELL + CELL//2, oy + row*CELL + CELL//2


def draw_board(surf, board, hover_cell, font_x):
    ox = (W - 3*CELL) // 2
    oy = 120

    # Hover highlight
    if hover_cell:
        r, c = hover_cell
        if board[r][c] == "":
            rect = pygame.Rect(ox + c*CELL + 4, oy + r*CELL + 4, CELL-8, CELL-8)
            pygame.draw.rect(surf, HOVER_COL, rect, border_radius=8)

    # Grid lines
    for i in range(1, 3):
        pygame.draw.line(surf, LINE_COL, (ox + i*CELL, oy), (ox + i*CELL, oy + 3*CELL), 4)
        pygame.draw.line(surf, LINE_COL, (ox, oy + i*CELL), (ox + 3*CELL, oy + i*CELL), 4)

    # Outer border
    pygame.draw.rect(surf, LINE_COL, (ox-3, oy-3, 3*CELL+6, 3*CELL+6), 4, border_radius=8)

    # X / O symbols
    for r in range(3):
        for c in range(3):
            cx, cy = cell_center(r, c)
            val = board[r][c]
            if val == "X":
                s = 52
                pygame.draw.line(surf, X_COL, (cx-s, cy-s), (cx+s, cy+s), 8)
                pygame.draw.line(surf, X_COL, (cx+s, cy-s), (cx-s, cy+s), 8)
            elif val == "O":
                pygame.draw.circle(surf, O_COL, (cx, cy), 54, 8)


def check_winner(board):
    lines = [
        [(0,0),(0,1),(0,2)], [(1,0),(1,1),(1,2)], [(2,0),(2,1),(2,2)],
        [(0,0),(1,0),(2,0)], [(0,1),(1,1),(2,1)], [(0,2),(1,2),(2,2)],
        [(0,0),(1,1),(2,2)], [(0,2),(1,1),(2,0)],
    ]
    for line in lines:
        vals = [board[r][c] for r, c in line]
        if vals[0] and vals[0] == vals[1] == vals[2]:
            return vals[0], line
    flat = [board[r][c] for r in range(3) for c in range(3)]
    if all(flat):
        return "Draw", None
    return None, None


def draw_win_line(surf, line):
    if not line:
        return
    p1 = cell_center(*line[0])
    p2 = cell_center(*line[2])
    pygame.draw.line(surf, WIN_LINE, p1, p2, 8)


def get_cell(mx, my):
    ox = (W - 3*CELL) // 2
    oy = 120
    col = (mx - ox) // CELL
    row = (my - oy) // CELL
    if 0 <= row < 3 and 0 <= col < 3:
        return row, col
    return None


# ─────────────────────────────────────────────────────────
def run_tictactoe(screen, clock):
    pygame.display.set_caption("Tic Tac Toe ❌⭕")
    surf = pygame.display.set_mode((W, H))

    font_big  = pygame.font.SysFont("segoeui", 52, bold=True)
    font_med  = pygame.font.SysFont("segoeui", 30, bold=True)
    font_small= pygame.font.SysFont("segoeui", 22)

    scores = {"X": 0, "O": 0}

    def new_game():
        return [["","",""],["","",""],["","",""]], "X", None, None, False

    board, turn, winner, win_line, game_over = new_game()

    running = True
    while running:
        clock.tick(60)
        mx, my = pygame.mouse.get_pos()
        hover  = get_cell(mx, my) if not game_over else None

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_r:
                    board, turn, winner, win_line, game_over = new_game()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not game_over:
                cell = get_cell(mx, my)
                if cell and board[cell[0]][cell[1]] == "":
                    board[cell[0]][cell[1]] = turn
                    winner, win_line = check_winner(board)
                    if winner:
                        game_over = True
                        if winner in scores:
                            scores[winner] += 1
                    else:
                        turn = "O" if turn == "X" else "X"

        # ── Draw ──────────────────────────────────────────
        surf.fill(BG)

        # Title
        title = font_big.render("TIC  TAC  TOE", True, TEXT_COL)
        surf.blit(title, (W//2 - title.get_width()//2, 20))

        # Score
        sc_txt = font_small.render(
            f"❌ X: {scores['X']}     ⭕ O: {scores['O']}", True, (180,180,220))
        surf.blit(sc_txt, (W//2 - sc_txt.get_width()//2, 80))

        draw_board(surf, board, hover, font_med)

        if game_over and win_line:
            draw_win_line(surf, win_line)

        # Status bar
        if not game_over:
            col   = X_COL if turn == "X" else O_COL
            sym   = "X" if turn == "X" else "O"
            msg   = font_med.render(f"Player {sym}'s turn", True, col)
        elif winner == "Draw":
            msg   = font_med.render("It's a Draw!", True, (255,220,0))
        else:
            col   = X_COL if winner == "X" else O_COL
            msg   = font_med.render(f"Player {winner} Wins! 🎉", True, col)

        surf.blit(msg, (W//2 - msg.get_width()//2, 570 + 10))

        hint = font_small.render("R = restart  |  ESC = back to Hub", True, (100,100,140))
        surf.blit(hint, (W//2 - hint.get_width()//2, H - 28))

        pygame.display.flip()

    pygame.display.set_mode((900, 650))