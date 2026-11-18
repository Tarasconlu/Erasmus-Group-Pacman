# Pac-Man AI (Project 1 - UTCN Artificial Intelligence)

A modular, clean, and extensible Pac-Man implementation built in Python 3.12 with Pygame and managed with `uv`.

## 🎮 How to Run

From the `Project/` directory:

```bash
# Sync dependencies (if not already done)
uv sync

# Launch the classic arcade maze
uv run pacman

# Or launch with the small demo map
uv run pacman --map maps/small.txt
```

*(You can also run directly from the parent repository folder with: `uv run --project Project pacman`)*

## 🕹️ Controls

### Pac-Man Steering (Manual Mode)
* **Arrow Keys** (or **WASD** / **ZQSD**): Steer Pac-Man (Up, Left, Down, Right)
* **SPACE**: Start Game / Pause / Resume
* **R**: Restart game with current settings
* **M**: Toggle audio mute on/off

### AI Control Panel (Phase 2)
* **Key [1]**: Select **A\* Search** pathfinding
* **Key [2]**: Select **Breadth-First Search (BFS)**
* **Key [3]**: Select **Depth-First Search (DFS)**
* **Key [4]**: Select **Greedy Best-First Search**
* **Key [O]** or **TAB**: Toggle real-time Ghost Path & Target Overlay

---

## 🌟 Implemented Features

### Phase 1: Playable Game
* **Strict Decoupled Architecture**: Zero Pygame imports in `model/` or `search/`.
* **Map Loading & Strict Validation (`US1.1`)**: Verifies graph connectivity, checks absence of dead ends ($\ge 2$ exits), and validates layout components.
* **Continuous Motion & Animation (`US1.2`)**: Exactly $7.6\text{ tiles/s}$, input buffer for intersections, bidirectional warp tunnels, 3-phase animated mouth facing direction.
* **Rules & Collectibles (`US1.3`)**: Dots (+10 pts), Energizers (+50 pts), bonus cherries (+100 pts) at 70 and 170 dots for 9s, 3 lives, win/replay screen.
* **Audio & Title Screen (`US1.5`)**: Synthesized 8-bit arcade audio, mute toggle key `M`.

### Phase 2: Ghost Intelligence & Search
* **4 Distinct Ghost Personalities (`US2.4`)**:
  - **Blinky (Red)**: Direct chaser targeting Pac-Man's exact tile.
  - **Pinky (Pink)**: Ambush hunter targeting 4 tiles ahead of Pac-Man.
  - **Inky (Cyan)**: Complex vector pivot doubling from Blinky through 2 tiles ahead.
  - **Clyde (Orange)**: Chases Pac-Man if distance $\ge 8$ tiles, else flees to bottom-left corner.
* **Pathfinding Algorithms (`US2.2`, `US2.3`, `US2.7`)**:
  - **BFS**: Optimal shortest path, reproducible expansion order (Up, Left, Down, Right).
  - **DFS**: Deep exploration with cycle avoidance.
  - **A\***: Informed search with Manhattan distance heuristic.
  - **Greedy Best-First**: Purely heuristic-driven search.
  - **Banned Tile Rule**: Ghosts never reverse direction on their own; backward tile is banned on first step.
* **Ghost State Machine & Timers (`US2.5`)**:
  - Timed Scatter / Chase schedule (Table 6).
  - Frightened state (6s, half speed, flashing last 2s, random turns, pause mode timer).
  - Ghost eating score bonuses: $+200, +400, +800, +1600$.
  - Eaten eyes navigating back to the house to revive.
  - Ghost capture penalty: $-500$ points, loss of life, board reset.
* **Live AI Control Panel & Path Overlay (`US2.6`)**:
  - Interactive sidebar displaying ghost states, path lengths, expanded nodes, and search execution time in ms.
  - Color-coded path overlays tracing future waypoints and target tiles.
