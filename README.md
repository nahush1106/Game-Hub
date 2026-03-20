# 🎮 Game Hub — Python & Pygame

A professional mini game launcher with four built-in games, built entirely with Python and Pygame.

---

## 📁 Project Structure

```
game_hub/
├── main.py                 ← Game Hub launcher (run this)
├── requirements.txt
├── README.md
├── assets/                 ← (optional) place custom images/sounds here
└── games/
    ├── __init__.py
    ├── snake.py            ← Snake Game
    ├── tictactoe.py        ← Tic Tac Toe
    ├── rps.py              ← Rock Paper Scissors
    └── car_dodge.py        ← Car Dodge / Racing
```

---

## ⚙️ Installation

### 1. Install Python 3.8+
Download from https://python.org

### 2. Install Pygame
```bash
pip install pygame
```

### 3. Run the Game Hub
```bash
cd game_hub
python main.py
```

---

## 🕹️ Controls

### Hub Menu
| Key / Action | Effect |
|---|---|
| Mouse hover | Highlight game card |
| Left click  | Launch game |
| ESC / Q     | Quit Hub |

### 🐍 Snake
| Key | Action |
|---|---|
| Arrow keys | Change direction |
| R | Restart |
| ESC | Back to Hub |

### ❌ Tic Tac Toe
| Key | Action |
|---|---|
| Left click on cell | Place X or O |
| R | Restart round |
| ESC | Back to Hub |

### ✊ Rock Paper Scissors
| Key | Action |
|---|---|
| Click Rock / Paper / Scissors | Make your choice |
| R | Reset scores |
| ESC | Back to Hub |

### 🚗 Car Dodge
| Key | Action |
|---|---|
| ← → Arrow keys | Steer car |
| R | Restart |
| ESC | Back to Hub |

---

## 🎮 Games Overview

### Snake
Classic snake game on a 28×22 grid. Eat red food to grow and score points. Hit a wall or yourself and it's game over. High score is tracked per session.

### Tic Tac Toe
Two-player turn-based X vs O game. Hover cells to preview moves. Win detection with animated winning line. Score tracked across rounds.

### Rock Paper Scissors
Player vs Computer. Computer picks randomly. Your choice is shown alongside the CPU's choice with an animated result reveal. Session score tracked.

### Car Dodge
Dodge enemy cars coming from the top. Speed increases over time. Three lanes, colourful enemy cars, crash detection, and an ever-climbing high score.

---

## 🖼️ Assets Folder
The `assets/` folder is reserved for custom images and sound files. The games draw everything procedurally by default, so no assets are required to run.

---

## 💡 Tips
- The hub window is 900×650. Each game uses its own window size and restores the hub window on exit.
- All games are self-contained in their own file under `games/`.
- To add a new game, create `games/mygame.py` with a `run_mygame(screen, clock)` function, then add it to the `GAMES` list in `main.py`.

---

*Made with Python 3 & Pygame — perfect for a college project!*