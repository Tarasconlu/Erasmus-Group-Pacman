"""Game state and simulation model.

Encapsulates all dynamic state of a running Pac-Man game, including ghosts,
timers, scoring, and search integration.
CRITICAL: Never import pygame in this module.
"""
from __future__ import annotations
import copy
import math
import random
import time
from typing import TYPE_CHECKING, Optional
from pacman import config
from pacman.model.pacman import PacMan, DIRECTIONS, OPPOSITE_DIRECTIONS
from pacman.model.ghost import Ghost, GhostState
from pacman.model.personalities import (
    BlinkyPersonality,
    PinkyPersonality,
    InkyPersonality,
    ClydePersonality,
)
from pacman.search.astar import AStarPathFinder
from pacman.search.pathfinder import PathFinder

if TYPE_CHECKING:
    from pacman.model.maze import Maze, Tile


class GameState:
    """The central state model representing the game at any moment."""

    def __init__(self, maze: Maze, pathfinder: Optional[PathFinder] = None):
        self.maze = maze
        self.pacman = PacMan(maze.pacman_start, config.PACMAN_SPEED)
        self.pathfinder: PathFinder = pathfinder if pathfinder is not None else AStarPathFinder()

        # Collectibles
        self.dots: set[Tile] = set(maze.initial_dots)
        self.energizers: set[Tile] = set(maze.initial_energizers)
        self.total_food: int = len(self.dots) + len(self.energizers)
        self.dots_eaten: int = 0
        self.is_post_death: bool = False
        self.dots_since_death: int = 0

        # Fruit state
        self.fruit_active: bool = False
        self.fruit_timer: float = 0.0
        self.fruit_events_triggered: set[int] = set()

        # Score, lives, clock
        self.score: int = 0
        self.lives: int = config.INITIAL_LIVES
        self.clock: float = 0.0

        # Global mode timer (Scatter / Chase schedule from Table 6)
        self.mode_schedule = config.SCATTER_CHASE_SCHEDULE
        self.schedule_index: int = 0
        self.mode_timer: float = self.mode_schedule[0][1]
        self.global_mode: str = self.mode_schedule[0][0]  # "SCATTER" or "CHASE"

        # Frightened state tracking
        self.frightened_timer: float = 0.0
        self.frightened_ghosts_eaten: int = 0

        # Game status flags
        self.is_started: bool = False
        self.is_paused: bool = False
        self.is_won: bool = False
        self.is_lost: bool = False

        # Audio / simulation events queue
        self.events: list[str] = []

        # Initialize the 4 ghosts
        self.ghosts: list[Ghost] = self._create_ghosts()

    def _create_ghosts(self) -> list[Ghost]:
        """Instantiate the 4 canonical ghosts with their personalities."""
        w, h = self.maze.width, self.maze.height
        ghosts = [
            Ghost(
                ghost_id=1,
                name="Blinky",
                start_tile=self.maze.ghost_starts[1],
                scatter_corner=(w - 2, 0),
                release_dots=config.PINKY_RELEASE_DOTS,  # 0
                personality=BlinkyPersonality(),
            ),
            Ghost(
                ghost_id=2,
                name="Pinky",
                start_tile=self.maze.ghost_starts[2],
                scatter_corner=(1, 0),
                release_dots=config.PINKY_RELEASE_DOTS,  # 0
                personality=PinkyPersonality(),
            ),
            Ghost(
                ghost_id=3,
                name="Inky",
                start_tile=self.maze.ghost_starts[3],
                scatter_corner=(w - 2, h - 1),
                release_dots=config.INKY_RELEASE_DOTS,  # 30
                personality=InkyPersonality(),
            ),
            Ghost(
                ghost_id=4,
                name="Clyde",
                start_tile=self.maze.ghost_starts[4],
                scatter_corner=(1, h - 1),
                release_dots=config.CLYDE_RELEASE_DOTS,  # 60
                personality=ClydePersonality(),
            ),
        ]
        return ghosts

    def set_pathfinder(self, pf: PathFinder) -> None:
        """Dynamically switch pathfinding strategy for all ghosts (US2.6)."""
        self.pathfinder = pf
        for g in self.ghosts:
            g.path = []

    def start_game(self) -> None:
        """Start the game from the title screen."""
        self.is_started = True

    def toggle_pause(self) -> None:
        """Toggle pause state (US0.0)."""
        if not self.is_started:
            self.start_game()
            return
        if not self.is_won and not self.is_lost:
            self.is_paused = not self.is_paused

    def restart(self) -> None:
        """Reset the game state to play again without restarting the program."""
        self.pacman.reset()
        for g in self.ghosts:
            g.reset()

        self.dots = set(self.maze.initial_dots)
        self.energizers = set(self.maze.initial_energizers)
        self.dots_eaten = 0
        self.is_post_death = False
        self.dots_since_death = 0
        self.fruit_active = False
        self.fruit_timer = 0.0
        self.fruit_events_triggered.clear()

        self.score = 0
        self.lives = config.INITIAL_LIVES
        self.clock = 0.0

        self.schedule_index = 0
        self.mode_timer = self.mode_schedule[0][1]
        self.global_mode = self.mode_schedule[0][0]
        self.frightened_timer = 0.0
        self.frightened_ghosts_eaten = 0

        self.is_started = True
        self.is_paused = False
        self.is_won = False
        self.is_lost = False
        self.events.clear()

    def reset_positions_after_death(self) -> None:
        """Reset Pac-Man and ghosts to spawn positions after losing a life."""
        self.pacman.reset()
        for g in self.ghosts:
            g.reset()

        # Reset scatter schedule after each respawn and activate arcade post-death staggered release
        self.is_post_death = True
        self.dots_since_death = 0
        self.schedule_index = 0
        self.global_mode = self.mode_schedule[0][0]  # "SCATTER"
        self.mode_timer = self.mode_schedule[0][1]   # 7.0 seconds
        self.frightened_timer = 0.0
        self.frightened_ghosts_eaten = 0
        self.events.append("loss")

    def update(self, dt: float) -> None:
        """Advance the simulation by dt seconds."""
        if not self.is_started or self.is_paused or self.is_won or self.is_lost:
            return

        self.clock += dt

        # 1. Update Mode Timers (Scatter/Chase schedule)
        self._update_mode_timers(dt)

        # 2. Update Pac-Man motion & food consumption
        self._update_pacman(dt)

        # 3. Update Ghosts release, navigation and movement
        self._update_ghosts(dt)

        # 4. Check Collisions between Pac-Man and Ghosts
        self._check_collisions()

        # 5. Check Win Condition
        if len(self.dots) == 0 and len(self.energizers) == 0 and not self.is_won:
            self.is_won = True
            self.events.append("win")

    def _update_mode_timers(self, dt: float) -> None:
        """Handle Scatter/Chase schedule transitions and Frightened countdown."""
        # Frightened timer countdown
        if self.frightened_timer > 0.0:
            self.frightened_timer -= dt
            if self.frightened_timer <= 0.0:
                self.frightened_timer = 0.0
                # Frightened ended: revert ghosts to current global mode (no reverse)
                for g in self.ghosts:
                    if g.state == GhostState.FRIGHTENED:
                        g.state = GhostState.SCATTER if self.global_mode == "SCATTER" else GhostState.CHASE
            return  # Mode timer is paused during frightened state!

        # Regular Scatter/Chase schedule
        if self.mode_timer != float("inf"):
            self.mode_timer -= dt
            if self.mode_timer <= 0.0:
                self.schedule_index = min(self.schedule_index + 1, len(self.mode_schedule) - 1)
                new_mode, duration = self.mode_schedule[self.schedule_index]
                self.global_mode = new_mode
                self.mode_timer = duration

                # State change: ghosts in Chase or Scatter reverse immediately!
                target_state = GhostState.SCATTER if new_mode == "SCATTER" else GhostState.CHASE
                for g in self.ghosts:
                    if g.state in (GhostState.SCATTER, GhostState.CHASE):
                        g.state = target_state
                        g.reverse()

    def _update_pacman(self, dt: float) -> None:
        """Advance Pac-Man and process eating events."""
        self.pacman.update(dt, self.maze)
        pac_tile = self.pacman.tile

        # Eat dot (+10)
        if pac_tile in self.dots:
            self.dots.remove(pac_tile)
            self.score += config.SCORE_DOT
            self.dots_eaten += 1
            if self.is_post_death:
                self.dots_since_death += 1
            self.events.append("dot1" if self.dots_eaten % 2 == 0 else "dot2")

            # Fruit spawn thresholds (70 & 170 dots)
            if self.dots_eaten == config.FRUIT_FIRST_DOT_COUNT and 1 not in self.fruit_events_triggered:
                self.fruit_active = True
                self.fruit_timer = config.FRUIT_DURATION
                self.fruit_events_triggered.add(1)
            elif self.dots_eaten == config.FRUIT_SECOND_DOT_COUNT and 2 not in self.fruit_events_triggered:
                self.fruit_active = True
                self.fruit_timer = config.FRUIT_DURATION
                self.fruit_events_triggered.add(2)

        # Eat energizer (+50)
        if pac_tile in self.energizers:
            self.energizers.remove(pac_tile)
            self.score += config.SCORE_ENERGIZER
            self.events.append("energizer")

            # Trigger Frightened state (6 seconds, resets consecutive eaten ghosts)
            self.frightened_timer = config.FRIGHTENED_DURATION
            self.frightened_ghosts_eaten = 0
            for g in self.ghosts:
                if g.state in (GhostState.CHASE, GhostState.SCATTER):
                    g.state = GhostState.FRIGHTENED
                    g.reverse()

        # Update fruit bonus (+100)
        if self.fruit_active:
            if pac_tile == self.maze.fruit_spawn:
                self.score += config.SCORE_FRUIT
                self.fruit_active = False
                self.fruit_timer = 0.0
                self.events.append("fruit")
            else:
                self.fruit_timer -= dt
                if self.fruit_timer <= 0.0:
                    self.fruit_active = False
                    self.fruit_timer = 0.0

    def _update_ghosts(self, dt: float) -> None:
        """Update each ghost's state, house release, target, pathfinding, and movement."""
        for ghost in self.ghosts:
            # 1. House release check
            if ghost.state == GhostState.IN_HOUSE:
                ghost.house_timer += dt
                # Gentle vertical bobbing while waiting inside house
                ghost.y = float(ghost.start_tile[1]) + 0.25 * math.sin(ghost.house_timer * 6.0)
                ghost.x = float(ghost.start_tile[0])

                if ghost.can_leave_house(self.dots_eaten, is_post_death=self.is_post_death, dots_since_death=self.dots_since_death):
                    # Exit house: target the tile right outside the door
                    ghost.state = GhostState.SCATTER if self.global_mode == "SCATTER" else GhostState.CHASE
                    start_out = self.maze.ghost_starts[1]
                    ghost.x = float(start_out[0])
                    ghost.y = float(start_out[1])
                    ghost.tile = start_out
                    ghost.direction = "LEFT"
                    ghost.next_tile = None
                    ghost.path = []
                else:
                    continue

            # 2. Reached destination if eaten (eyes reach house door -> revive)
            if ghost.state == GhostState.EATEN:
                if ghost.tile in self.maze.doors or ghost.tile in self.maze.ghost_house_tiles:
                    ghost.state = GhostState.SCATTER if self.global_mode == "SCATTER" else GhostState.CHASE
                    start_out = self.maze.ghost_starts[1]
                    ghost.x = float(start_out[0])
                    ghost.y = float(start_out[1])
                    ghost.tile = start_out
                    ghost.direction = "LEFT"
                    ghost.next_tile = None
                    ghost.path = []

            # 3. Determine target tile according to state
            if ghost.state == GhostState.SCATTER:
                ghost.target_tile = ghost.scatter_corner
            elif ghost.state == GhostState.CHASE:
                ghost.target_tile = ghost.personality.target(self, ghost)
            elif ghost.state == GhostState.EATEN:
                door_candidates = sorted(self.maze.doors, key=lambda d: abs(d[0] - self.maze.ghost_starts[1][0]))
                ghost.target_tile = door_candidates[0] if door_candidates else (13, 12)

            # 4. If ghost has reached its previous target tile, compute next path step
            if ghost.next_tile is None:
                ghost.x = float(ghost.tile[0])
                ghost.y = float(ghost.tile[1])

                if ghost.state == GhostState.FRIGHTENED:
                    # Frightened ghosts choose randomly at intersections without reversing
                    nbrs = self.maze.neighbours(ghost.tile, agent=ghost.ghost_id)
                    banned_tile = self._get_banned_tile(ghost)
                    valid_exits = [n for n in nbrs if n != banned_tile]
                    chosen = random.choice(valid_exits) if valid_exits else (random.choice(nbrs) if nbrs else ghost.tile)
                    ghost.next_tile = chosen
                    ghost.path = [chosen]
                else:
                    # Planned pathfinding (A*, BFS, DFS, Greedy)
                    banned_tile = self._get_banned_tile(ghost)

                    t0 = time.perf_counter()
                    path, expanded = self.pathfinder.find_path(
                        maze=self.maze,
                        start=ghost.tile,
                        goal=ghost.target_tile,
                        banned=banned_tile,
                        agent=ghost.ghost_id,
                    )
                    ghost.last_search_time_ms = (time.perf_counter() - t0) * 1000.0
                    ghost.last_expanded_nodes = expanded
                    ghost.path = path

                    if path:
                        ghost.next_tile = path[0]
                    else:
                        nbrs = self.maze.neighbours(ghost.tile, agent=ghost.ghost_id)
                        valid_exits = [n for n in nbrs if n != banned_tile]
                        ghost.next_tile = valid_exits[0] if valid_exits else (nbrs[0] if nbrs else ghost.tile)

            # 5. Move ghost towards next_tile
            if ghost.next_tile is not None and ghost.next_tile != ghost.tile:
                tx, ty = float(ghost.next_tile[0]), float(ghost.next_tile[1])
                is_tunnel = ghost.tile in self.maze.warp_tunnels and ghost.next_tile in self.maze.warp_tunnels

                # Handle continuous tunnel transition without teleport glitches
                if is_tunnel:
                    if ghost.tile[0] == 0 and ghost.next_tile[0] == self.maze.width - 1:
                        tx = -1.0
                    elif ghost.tile[0] == self.maze.width - 1 and ghost.next_tile[0] == 0:
                        tx = float(self.maze.width)

                dx = tx - ghost.x
                dy = ty - ghost.y
                dist = math.hypot(dx, dy)
                step = ghost.speed * dt

                if dist <= step or dist == 0.0:
                    ghost.x = float(ghost.next_tile[0])
                    ghost.y = float(ghost.next_tile[1])
                    ghost.tile = ghost.next_tile
                    ghost.next_tile = None
                else:
                    ghost.x += (dx / dist) * step
                    ghost.y += (dy / dist) * step

                # Warp tunnel boundary wrapping
                if ghost.x < -0.5:
                    ghost.x += float(self.maze.width)
                    ghost.tile = ghost.next_tile if ghost.next_tile is not None else ghost.tile
                    ghost.next_tile = None
                elif ghost.x >= float(self.maze.width) - 0.5:
                    ghost.x -= float(self.maze.width)
                    ghost.tile = ghost.next_tile if ghost.next_tile is not None else ghost.tile
                    ghost.next_tile = None

                # Update facing direction
                if abs(dx) > abs(dy):
                    ghost.direction = "RIGHT" if dx > 0 else "LEFT"
                elif abs(dy) > 0:
                    ghost.direction = "DOWN" if dy > 0 else "UP"

    def _check_collisions(self) -> None:
        """Detect and resolve collisions between Pac-Man and ghosts."""
        px, py = self.pacman.x, self.pacman.y

        for ghost in self.ghosts:
            if ghost.state == GhostState.IN_HOUSE or ghost.state == GhostState.EATEN:
                continue

            dist = math.hypot(ghost.x - px, ghost.y - py)
            if dist < 0.8:
                if ghost.state == GhostState.FRIGHTENED:
                    # Pac-Man eats frightened ghost!
                    self.frightened_ghosts_eaten += 1
                    reward_multipliers = [config.SCORE_GHOST_1, config.SCORE_GHOST_2, config.SCORE_GHOST_3, config.SCORE_GHOST_4]
                    idx = min(self.frightened_ghosts_eaten - 1, 3)
                    points = reward_multipliers[idx]
                    self.score += points
                    ghost.state = GhostState.EATEN
                    ghost.path = []
                    self.events.append("fruit")  # sound chime
                elif ghost.state in (GhostState.CHASE, GhostState.SCATTER):
                    # Ghost catches Pac-Man!
                    self.score += config.SCORE_CAUGHT_PENALTY  # -500 pts
                    self.lives -= 1
                    if self.lives <= 0:
                        self.is_lost = True
                        self.events.append("loss")
                    else:
                        self.reset_positions_after_death()
                    break

    def _get_banned_tile(self, ghost: Ghost) -> Tile:
        """Compute the tile immediately behind a ghost, accounting for warp tunnels."""
        opp = OPPOSITE_DIRECTIONS.get(ghost.direction, "NONE")
        opp_dx, opp_dy = DIRECTIONS.get(opp, (0, 0))
        return self._step_tile(ghost.tile, opp_dx, opp_dy)

    def _step_tile(self, tile: Tile, dx: int, dy: int) -> Tile:
        """Advance one grid step from tile, wrapping through warp tunnels when applicable."""
        nx, ny = tile[0] + dx, tile[1] + dy
        if tile in self.maze.warp_tunnels and (nx < 0 or nx >= self.maze.width):
            return self.maze.warp_tunnels[tile]
        return (nx, ny)

    def legal_actions(self, agent_id: int = 0) -> list[str]:
        """Return legal movements for agent (0=Pac-Man, 1..4=Ghosts)."""
        if agent_id == 0:
            tile = self.pacman.tile
            legal = []
            for d, (dx, dy) in config.DIRECTION_ORDER:
                nbr = self._step_tile(tile, dx, dy)
                if self.maze.is_walkable(nbr, agent=0):
                    legal.append(d)
            return legal if legal else ["STOP"]
        else:
            ghost = next((g for g in self.ghosts if g.ghost_id == agent_id), None)
            if not ghost or ghost.state in (GhostState.IN_HOUSE, GhostState.EATEN):
                return ["STOP"]
            nbrs = self.maze.neighbours(ghost.tile, agent=agent_id)
            banned_tile = self._get_banned_tile(ghost)
            valid = [n for n in nbrs if n != banned_tile]
            if not valid:
                valid = nbrs
            actions = []
            for d, (dx, dy) in config.DIRECTION_ORDER:
                target_n = self._step_tile(ghost.tile, dx, dy)
                if target_n in valid:
                    actions.append(d)
            return actions if actions else ["STOP"]

    def copy(self) -> GameState:
        """Create a deep copy of the game state for simulation."""
        new_state = copy.copy(self)
        new_state.pacman = copy.copy(self.pacman)
        new_state.ghosts = [copy.copy(g) for g in self.ghosts]
        new_state.dots = set(self.dots)
        new_state.energizers = set(self.energizers)
        new_state.fruit_events_triggered = set(self.fruit_events_triggered)
        new_state.events = []
        return new_state

    def observe(self, radius: int = config.DEFAULT_SENSING_RADIUS) -> GameState:
        """Return a state copy containing only ghosts within Manhattan distance r."""
        obs = self.copy()
        px, py = obs.pacman.tile
        sensed = []
        for g in obs.ghosts:
            gx, gy = g.tile
            manhattan = abs(px - gx) + abs(py - gy)
            if manhattan <= radius:
                sensed.append(g)
        obs.ghosts = sensed
        return obs

    def successor(self, agent_id: int, action: str) -> GameState:
        """Return a new state resulting from the given agent's action (Simplified model)."""
        next_state = self.copy()
        if action == "STOP":
            return next_state

        dx, dy = DIRECTIONS.get(action, (0, 0))

        if agent_id == 0:
            # Pac-Man move
            new_tile = next_state._step_tile(next_state.pacman.tile, dx, dy)
            if next_state.maze.is_walkable(new_tile, agent=0):
                next_state.pacman.tile = new_tile
                next_state.pacman.x = float(new_tile[0])
                next_state.pacman.y = float(new_tile[1])
                next_state.pacman.direction = action

                # Eating collectibles in simulation
                if new_tile in next_state.dots:
                    next_state.dots.remove(new_tile)
                    next_state.score += config.SCORE_DOT
                elif new_tile in next_state.energizers:
                    next_state.energizers.remove(new_tile)
                    next_state.score += config.SCORE_ENERGIZER
                    for g in next_state.ghosts:
                        if g.state in (GhostState.CHASE, GhostState.SCATTER):
                            g.state = GhostState.FRIGHTENED

                if not next_state.dots and not next_state.energizers:
                    next_state.is_won = True
        else:
            # Ghost move
            ghost = next((g for g in next_state.ghosts if g.ghost_id == agent_id), None)
            if ghost and ghost.state not in (GhostState.IN_HOUSE, GhostState.EATEN):
                new_tile = next_state._step_tile(ghost.tile, dx, dy)
                if next_state.maze.is_walkable(new_tile, agent=agent_id):
                    ghost.tile = new_tile
                    ghost.x = float(new_tile[0])
                    ghost.y = float(new_tile[1])
                    ghost.direction = action

        # Check collision in simulated successor
        px, py = next_state.pacman.tile
        for g in next_state.ghosts:
            if g.state == GhostState.FRIGHTENED and g.tile == (px, py):
                next_state.score += config.SCORE_GHOST_1
                g.state = GhostState.EATEN
            elif g.state in (GhostState.CHASE, GhostState.SCATTER) and g.tile == (px, py):
                next_state.score += config.SCORE_CAUGHT_PENALTY
                next_state.is_lost = True

        return next_state