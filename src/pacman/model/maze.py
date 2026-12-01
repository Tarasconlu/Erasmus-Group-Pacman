"""Maze module for Pac-Man.

Represents the grid of tiles, handles loading and strict validation of map files,
and provides pathfinding neighbor queries.
CRITICAL: Never import pygame in this module.
"""
from __future__ import annotations
from collections import deque
from pathlib import Path
from typing import Union


Tile = tuple[int, int]  # (x, y) = (col, row)


class MazeValidationError(ValueError):
    """Raised when a map file violates specification rules."""

    def __init__(self, message: str, line: int = 1, column: int = 1):
        super().__init__(f"Map error at line {line}, col {column}: {message}")
        self.message = message
        self.line = line
        self.column = column


class Maze:
    """The maze grid representation and spatial query engine."""

    # Valid tile characters defined in Table 9
    VALID_CHARS = {"#", ".", "o", " ", "F", "-", "H", "P", "0", "1", "2", "3"}

    # Directions in strict order: UP, LEFT, DOWN, RIGHT (Section 3.4 & Table 8)
    DIRECTIONS: list[tuple[str, tuple[int, int]]] = [
        ("UP", (0, -1)),
        ("LEFT", (-1, 0)),
        ("DOWN", (0, 1)),
        ("RIGHT", (1, 0)),
    ]

    def __init__(self, raw_lines: list[str], path: Union[str, Path] = "<string>", is_test_map: bool = False):
        self.path = Path(path)
        self.raw_lines = [line.rstrip("\r\n") for line in raw_lines]
        self.height = len(self.raw_lines)
        self.width = len(self.raw_lines[0]) if self.height > 0 else 0
        self.is_test_map = is_test_map

        # Parsed entities and locations
        self.pacman_start: Tile = (0, 0)
        self.ghost_starts: dict[int, Tile] = {}  # 0: Blinky, 1: Pinky, 2: Inky, 3: Clyde
        self.fruit_spawn: Tile = (0, 0)
        self.doors: set[Tile] = set()
        self.ghost_house_tiles: set[Tile] = set()
        self.initial_dots: set[Tile] = set()
        self.initial_energizers: set[Tile] = set()
        self.warp_tunnels: dict[Tile, Tile] = {}  # (0, y) <-> (width-1, y)

        # 2D grid of characters
        self.grid: list[list[str]] = []

        # Lazy caches for O(1) Pac-Man shortest-path queries
        self._pac_nbrs_cache: dict[Tile, tuple[Tile, ...]] | None = None
        self._pac_dist_cache: dict[Tile, dict[Tile, int]] = {}

        self._parse_and_validate()

    @classmethod
    def load(cls, map_path: Union[str, Path]) -> "Maze":
        """Load and validate a maze from a text file, resolving relative paths flexibly."""
        p = Path(map_path)
        if not p.is_file():
            # Search candidate paths relative to cwd and project root
            project_root = Path(__file__).resolve().parents[3]
            candidates = [
                p,
                Path.cwd() / p,
                Path.cwd() / "Project" / p,
                project_root / p,
                project_root / "maps" / p.name,
            ]
            for cand in candidates:
                if cand.is_file():
                    p = cand
                    break
            else:
                raise FileNotFoundError(f"Map file not found: {map_path}")

        with open(p, "r", encoding="utf-8") as f:
            lines = [line for line in f]
        is_test = "small" in p.name.lower() or "test" in p.name.lower()
        return cls(lines, path=p, is_test_map=is_test)

    def _parse_and_validate(self) -> None:
        """Parse grid characters and strictly validate all rules from section 3.2."""
        if self.height == 0 or self.width == 0:
            raise MazeValidationError("Map is empty", 1, 1)

        # Check line lengths
        for row_idx, line in enumerate(self.raw_lines):
            if len(line) != self.width:
                raise MazeValidationError(
                    f"Inconsistent line length: expected {self.width}, got {len(line)}",
                    row_idx + 1,
                    len(line) + 1,
                )

        self.grid = [list(line) for line in self.raw_lines]

        # Scan and identify elements
        for y in range(self.height):
            for x in range(self.width):
                char = self.grid[y][x]
                if char not in self.VALID_CHARS:
                    raise MazeValidationError(f"Invalid character '{char}'", y + 1, x + 1)

                tile = (x, y)
                if char == ".":
                    self.initial_dots.add(tile)
                elif char == "o":
                    self.initial_energizers.add(tile)
                elif char == "P":
                    if self.pacman_start != (0, 0) and self.pacman_start in self.grid_locations("P"):
                        raise MazeValidationError("Multiple Pac-Man starts found", y + 1, x + 1)
                    self.pacman_start = tile
                elif char in {"0", "1", "2", "3"}:
                    # Ghosts are numbered 1..4 (1: Blinky, 2: Pinky, 3: Inky, 4: Clyde; agent 0 is Pac-Man)
                    ghost_id = int(char) + 1
                    if ghost_id in self.ghost_starts:
                        raise MazeValidationError(f"Duplicate ghost start for {char}", y + 1, x + 1)
                    self.ghost_starts[ghost_id] = tile
                elif char == "F":
                    if self.fruit_spawn != (0, 0):
                        raise MazeValidationError("Multiple fruit spawn locations found", y + 1, x + 1)
                    self.fruit_spawn = tile
                elif char == "-":
                    self.doors.add(tile)
                elif char == "H":
                    self.ghost_house_tiles.add(tile)

        # Validate presence of required elements
        if self.pacman_start == (0, 0) and self.grid[0][0] != "P":
            raise MazeValidationError("Pac-Man start 'P' is missing", 1, 1)

        for gid in range(1, 5):
            if gid not in self.ghost_starts:
                raise MazeValidationError(f"Ghost start '{gid-1}' is missing", 1, 1)

        if not self.doors:
            raise MazeValidationError("Ghost door '-' is missing", 1, 1)

        if len(self.initial_energizers) != 4:
            raise MazeValidationError(
                f"Expected exactly 4 energizers, found {len(self.initial_energizers)}", 1, 1
            )

        if self.fruit_spawn == (0, 0) and self.grid[0][0] != "F":
            raise MazeValidationError("Fruit spawn 'F' is missing", 1, 1)

        # Detect warp tunnels (corridor tiles on opposite edges of the same row)
        for y in range(self.height):
            left_char = self.grid[y][0]
            right_char = self.grid[y][self.width - 1]
            if left_char != "#" and right_char != "#":
                self.warp_tunnels[(0, y)] = (self.width - 1, y)
                self.warp_tunnels[(self.width - 1, y)] = (0, y)

        if not self.warp_tunnels:
            raise MazeValidationError("At least one pair of warp tunnels is required", 1, 1)

        # Check dot count rule (>= 170 dots for standard maps)
        if not self.is_test_map and len(self.initial_dots) < 170:
            raise MazeValidationError(
                f"Standard map must contain at least 170 dots, found {len(self.initial_dots)}", 1, 1
            )

        # Check dead-ends (every corridor tile must have at least 2 free neighbors)
        self._validate_no_dead_ends()

        # Check connectivity (every corridor tile reachable from Pac-Man's start)
        self._validate_connectivity()

    def grid_locations(self, char: str) -> list[Tile]:
        """Return all tile coordinates matching a character."""
        return [(x, y) for y in range(self.height) for x in range(self.width) if self.grid[y][x] == char]

    def is_in_bounds(self, tile: Tile) -> bool:
        """Check if a tile coordinate is within the grid."""
        x, y = tile
        return 0 <= x < self.width and 0 <= y < self.height

    def is_walkable(self, tile: Tile, agent: Union[int, str] = 0) -> bool:
        """Check if a tile is walkable by the given agent.

        Agent 0 / 'pacman': Pac-Man (door '-' is considered a wall).
        Agents 1..4 / 'ghost': Ghosts (can pass through door '-').
        """
        x, y = tile
        if not self.is_in_bounds(tile):
            return False

        char = self.grid[y][x]
        if char == "#":
            return False

        # Door '-' is open to ghosts only
        is_ghost = (isinstance(agent, int) and agent != 0) or (isinstance(agent, str) and agent.lower() != "pacman")
        if char == "-":
            return is_ghost

        # Ghost house interior 'H' is for ghosts only
        if char == "H":
            return is_ghost

        return True

    def neighbours(self, tile: Tile, agent: Union[int, str] = 0) -> list[Tile]:
        """Return walkable neighboring tiles in strict order: UP, LEFT, DOWN, RIGHT.

        Handles warp tunnel wraparound seamlessly.
        """
        x, y = tile
        result: list[Tile] = []

        for _, (dx, dy) in self.DIRECTIONS:
            nx, ny = x + dx, y + dy

            # Check warp tunnel transition
            if (x, y) in self.warp_tunnels:
                # If moving off left edge
                if nx < 0 and dx == -1:
                    nx, ny = self.warp_tunnels[(x, y)]
                # If moving off right edge
                elif nx >= self.width and dx == 1:
                    nx, ny = self.warp_tunnels[(x, y)]

            neighbor = (nx, ny)
            if self.is_walkable(neighbor, agent):
                result.append(neighbor)

        return result

    def _ensure_pac_graph(self) -> dict[Tile, tuple[Tile, ...]]:
        """Lazily build the static adjacency graph for Pac-Man walkable tiles."""
        if self._pac_nbrs_cache is None:
            graph: dict[Tile, tuple[Tile, ...]] = {}
            for y in range(self.height):
                for x in range(self.width):
                    tile = (x, y)
                    if self.is_walkable(tile, agent=0):
                        graph[tile] = tuple(self.neighbours(tile, agent=0))
            self._pac_nbrs_cache = graph
        return self._pac_nbrs_cache

    def _distances_from(self, start: Tile) -> dict[Tile, int]:
        """Return cached BFS shortest-path distances from `start` to all Pac-Man tiles."""
        cached = self._pac_dist_cache.get(start)
        if cached is not None:
            return cached

        graph = self._ensure_pac_graph()
        if start not in graph:
            return {}

        dist_map: dict[Tile, int] = {start: 0}
        queue: deque[Tile] = deque([start])
        while queue:
            curr = queue.popleft()
            next_d = dist_map[curr] + 1
            for nbr in graph[curr]:
                if nbr not in dist_map:
                    dist_map[nbr] = next_d
                    queue.append(nbr)

        self._pac_dist_cache[start] = dist_map
        return dist_map

    def shortest_distance(self, start: Tile, goal: Tile) -> int:
        """Return exact maze shortest-path distance between `start` and `goal` for Pac-Man."""
        if start == goal:
            return 0
        dist_map = self._distances_from(start)
        d = dist_map.get(goal)
        if d is not None:
            return d

        # Fallback if goal is on a ghost-only tile (e.g. door '-') adjacent to corridor
        best = min((dist_map[n] + 1 for n in self.neighbours(goal, agent=1) if n in dist_map), default=None)
        if best is not None:
            return best
        return abs(start[0] - goal[0]) + abs(start[1] - goal[1])

    def nearest_target_distance(self, start: Tile, targets: set[Tile]) -> int | None:
        """Return exact maze shortest-path distance from `start` to the nearest tile in `targets`."""
        if not targets:
            return None
        if start in targets:
            return 0

        dist_map = self._distances_from(start)
        if not dist_map:
            return min(abs(start[0] - t[0]) + abs(start[1] - t[1]) for t in targets)

        if len(targets) <= 16:
            return min((dist_map[t] for t in targets if t in dist_map), default=None)

        # Early-exit BFS is faster when many food items remain on the board
        graph = self._ensure_pac_graph()
        visited: set[Tile] = {start}
        queue: deque[tuple[Tile, int]] = deque([(start, 0)])
        while queue:
            curr, d = queue.popleft()
            nd = d + 1
            for nbr in graph[curr]:
                if nbr in targets:
                    return nd
                if nbr not in visited:
                    visited.add(nbr)
                    queue.append((nbr, nd))
        return None

    def _validate_no_dead_ends(self) -> None:
        """Ensure no corridor tile is a dead end (must have at least 2 walkable neighbors)."""
        # Corridor tiles that player moves on (excluding ghost house interior)
        for y in range(self.height):
            for x in range(self.width):
                char = self.grid[y][x]
                if char in {".", "o", " ", "P", "F"}:
                    tile = (x, y)
                    nbrs = self.neighbours(tile, agent=0)
                    if len(nbrs) < 2:
                        raise MazeValidationError(
                            f"Dead-end corridor detected at tile ({x}, {y}) with only {len(nbrs)} exits",
                            y + 1,
                            x + 1,
                        )

    def _validate_connectivity(self) -> None:
        """Ensure every corridor tile can be reached from Pac-Man's start tile."""
        start = self.pacman_start
        visited: set[Tile] = {start}
        queue: deque[Tile] = deque([start])

        while queue:
            current = queue.popleft()
            for nbr in self.neighbours(current, agent=0):
                if nbr not in visited:
                    visited.add(nbr)
                    queue.append(nbr)

        # Check all dots, energizers and fruit spawn
        for y in range(self.height):
            for x in range(self.width):
                char = self.grid[y][x]
                if char in {".", "o", "F"}:
                    tile = (x, y)
                    if tile not in visited:
                        raise MazeValidationError(
                            f"Corridor tile ({x}, {y}) '{char}' is unreachable from Pac-Man start",
                            y + 1,
                            x + 1,
                        )
