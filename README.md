# Pac-Man AI (Project 1 - UTCN Artificial Intelligence)

A modular, clean, and extensible Pac-Man implementation built in Python 3.12 with Pygame and managed with `uv`.

## 🎮 How to Run

From the `Project/` directory:

```bash
# Sync dependencies (if not already done)
uv sync

# Launch the classic arcade maze in manual mode
uv run pacman

# Or launch with the small demo map
uv run pacman --map maps/small.txt
```

## 🕹️ Controls (Manual Mode)

* **Arrow Keys** (or **WASD** / **ZQSD**): Steer Pac-Man (Haut, Gauche, Bas, Droite)
* **SPACE**: Pause / Resume the game (`US0.0`)
* **R**: Restart game with current settings
* **Window Close Button**: Exit cleanly

## 🌟 Implemented Features (Phase 1 / Sprint 1)

* **Strict Architecture**: Separation of Model, AI and View. The model (`model/`) has **zero dependencies on Pygame**, allowing high-frequency simulation and headless runs.
* **Map Loading & Validation (`US1.1`)**: Strict validation of map files (rejects dead ends, checks graph connectivity from Pac-Man, validates house, fruit spawn and warp tunnels with exact line/column error reporting).
* **Pac-Man Continuous Movement (`US1.2`)**:
  - Moves at exactly $7.6\text{ tiles/sec}$ (Table 8).
  - Smooth cornering with input buffering.
  - Bidirectional warp tunnel traversal.
  - Dynamic 3-frame animated mouth facing the moving direction.
* **Score, Collectibles & Rules (`US1.3`)**:
  - Normal dots: $+10\text{ pts}$
  - Power pellets (Energizers): $+50\text{ pts}$ (pulsing visual)
  - Bonus fruit (Cherries): $+100\text{ pts}$ (appears at 70 and 170 dots for $9\text{ seconds}$)
  - Full HUD displaying Score, Food Remaining, Fruit Timer and Lives (3 lives).
  - Win condition: Game won when all dots & energizers are collected, with replay screen.
