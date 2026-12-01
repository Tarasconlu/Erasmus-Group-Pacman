"""Game configuration and constants.

All game constants from Table 8 and Table 7 of the specification must be defined
here once and never repeated elsewhere in the codebase.
"""

# Screen and Tile Grid (Classic arcade specifications)
GRID_WIDTH: int = 28
GRID_HEIGHT: int = 36
FPS: int = 60

# Starting Lives
INITIAL_LIVES: int = 3

# Movement Speeds (in tiles per second)
PACMAN_SPEED: float = 7.6
GHOST_NORMAL_SPEED: float = 7.1
GHOST_FRIGHTENED_SPEED_MULTIPLIER: float = 0.5  # 50% of normal speed

# Ghost House Release Thresholds (dots eaten)
PINKY_RELEASE_DOTS: int = 0
INKY_RELEASE_DOTS: int = 30
CLYDE_RELEASE_DOTS: int = 60

# Post-Death Ghost House Release (Arcade staggered release)
POST_DEATH_RELEASE_DELAYS: dict[int, float] = {
    2: 1.0,  # Pinky leaves after 1.0s
    3: 3.5,  # Inky leaves after 3.5s
    4: 6.0,  # Clyde leaves after 6.0s
}
POST_DEATH_RELEASE_DOTS: dict[int, int] = {
    2: 7,    # Pinky leaves after 7 dots eaten post-death
    3: 17,   # Inky leaves after 17 dots eaten post-death
    4: 32,   # Clyde leaves after 32 dots eaten post-death
}

# Mode Timers & Schedules (in seconds)
# Sequence: Scatter -> Chase -> Scatter -> Chase -> ...
SCATTER_CHASE_SCHEDULE: list[tuple[str, float]] = [
    ("SCATTER", 7.0),
    ("CHASE", 20.0),
    ("SCATTER", 7.0),
    ("CHASE", 20.0),
    ("SCATTER", 5.0),
    ("CHASE", 20.0),
    ("SCATTER", 5.0),
    ("CHASE", float("inf")),
]

# Frightened State
FRIGHTENED_DURATION: float = 6.0       # total duration in seconds
FRIGHTENED_FLASH_DURATION: float = 2.0  # flashes during the last 2 seconds

# Ghost Personality Constants
CLYDE_SHYNESS_RADIUS: float = 8.0  # Euclidean distance threshold
PINKY_LOOK_AHEAD: int = 4          # tiles ahead of Pac-Man
INKY_LOOK_AHEAD: int = 2           # pivot tiles ahead of Pac-Man

# Bonus Fruit (Cherry)
FRUIT_FIRST_DOT_COUNT: int = 70
FRUIT_SECOND_DOT_COUNT: int = 170
FRUIT_DURATION: float = 9.0  # seconds on screen

# Scoring Table (Table 7)
SCORE_DOT: int = 10
SCORE_ENERGIZER: int = 50
SCORE_GHOST_1: int = 200
SCORE_GHOST_2: int = 400
SCORE_GHOST_3: int = 800
SCORE_GHOST_4: int = 1600
SCORE_FRUIT: int = 100
SCORE_CAUGHT_PENALTY: int = -500  # [Project rule: penalty for losing a life]

# Autonomous Mode & AI Search Settings
DEFAULT_SENSING_RADIUS: int = 8     # Manhattan distance
AUTONOMOUS_TIMEOUT: float = 180.0   # 3 minutes of game time in seconds
DEFAULT_SEARCH_DEPTH: int = 2       # Default minimax/alphabeta depth

# Autonomous Evaluation & Anti-Oscillation Weights
AI_FOOD_REMAINING_PENALTY: float = 100.0
AI_NEAREST_FOOD_WEIGHT: float = 45.0
AI_FRIGHTENED_GHOST_WEIGHT: float = 220.0
AI_DANGER_GHOST_IMMEDIATE_PENALTY: float = 2500.0
AI_DANGER_GHOST_RADIUS: int = 6
AI_DANGER_GHOST_WEIGHT: float = 600.0
AI_REVERSAL_PENALTY: float = 4.0
AI_REVISIT_PENALTY: float = 8.0
AI_RECENT_TILE_WINDOW: int = 12

# Tie-Breaking & Search Order (Project rule: Up, Left, Down, Right)
# Identified by direction vectors: (dx, dy) where y grows downwards
DIRECTION_ORDER: list[tuple[str, tuple[int, int]]] = [
    ("UP", (0, -1)),
    ("LEFT", (-1, 0)),
    ("DOWN", (0, 1)),
    ("RIGHT", (1, 0)),
]
