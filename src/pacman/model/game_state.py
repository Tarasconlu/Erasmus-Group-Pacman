"""Game state and simulation model.

Encapsulates all dynamic state of a running Pac-Man game.
CRITICAL: Never import pygame in this module.
"""
from __future__ import annotations
import copy
from typing import TYPE_CHECKING
from pacman import config
from pacman.model.pacman import PacMan, DIRECTIONS

if TYPE_CHECKING:
    from pacman.model.maze import Maze, Tile


class GameState:
    """The central state model representing the game at any moment."""

    def __init__(self, maze: Maze):
        self.maze = maze
        self.pacman = PacMan(maze.pacman_start, config.PACMAN_SPEED)

        # Collectibles
        self.dots: set[Tile] = set(maze.initial_dots)
        self.energizers: set[Tile] = set(maze.initial_energizers)
        self.total_food: int = len(self.dots) + len(self.energizers)
        self.dots_eaten: int = 0

        # Fruit state
        self.fruit_active: bool = False
        self.fruit_timer: float = 0.0
        self.fruit_events_triggered: set[int] = set()

        # Score, lives, clock
        self.score: int = 0
        self.lives: int = config.INITIAL_LIVES
        self.clock: float = 0.0  # elapsed game time in seconds

        # Game status flags
        self.is_started: bool = False
        self.is_paused: bool = False
        self.is_won: bool = False
        self.is_lost: bool = False

        # Audio / simulation events queue
        self.events: list[str] = []

    def start_game(self) -> None:
        """Start the game from the title screen (US1.5)."""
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
        self.dots = set(self.maze.initial_dots)
        self.energizers = set(self.maze.initial_energizers)
        self.dots_eaten = 0
        self.fruit_active = False
        self.fruit_timer = 0.0
        self.fruit_events_triggered.clear()
        self.score = 0
        self.lives = config.INITIAL_LIVES
        self.clock = 0.0
        self.is_started = True
        self.is_paused = False
        self.is_won = False
        self.is_lost = False
        self.events.clear()

    def update(self, dt: float) -> None:
        """Advance the game simulation by dt seconds."""
        if not self.is_started or self.is_paused or self.is_won or self.is_lost:
            return

        self.clock += dt

        # 1. Update Pac-Man motion
        self.pacman.update(dt, self.maze)
        pac_tile = self.pacman.tile

        # 2. Check eating a dot (+10 pts)
        if pac_tile in self.dots:
            self.dots.remove(pac_tile)
            self.score += config.SCORE_DOT
            self.dots_eaten += 1
            self.events.append("dot1" if self.dots_eaten % 2 == 0 else "dot2")

            # Check fruit spawn thresholds (at 70 and 170 dots, for 9s)
            if self.dots_eaten == config.FRUIT_FIRST_DOT_COUNT and 1 not in self.fruit_events_triggered:
                self.fruit_active = True
                self.fruit_timer = config.FRUIT_DURATION
                self.fruit_events_triggered.add(1)
            elif self.dots_eaten == config.FRUIT_SECOND_DOT_COUNT and 2 not in self.fruit_events_triggered:
                self.fruit_active = True
                self.fruit_timer = config.FRUIT_DURATION
                self.fruit_events_triggered.add(2)

        # 3. Check eating an energizer (+50 pts)
        if pac_tile in self.energizers:
            self.energizers.remove(pac_tile)
            self.score += config.SCORE_ENERGIZER
            self.events.append("energizer")

        # 4. Update fruit timer and check fruit collection (+100 pts)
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

        # 5. Check win condition (all dots and energizers eaten)
        if len(self.dots) == 0 and len(self.energizers) == 0 and not self.is_won:
            self.is_won = True
            self.events.append("win")

    def legal_actions(self, agent: int = 0) -> list[str]:
        """Return legal direction names for the given agent."""
        if agent == 0:
            curr_tile = self.pacman.tile
            actions: list[str] = []
            for dname, (dx, dy) in config.DIRECTION_ORDER:
                nbr = (curr_tile[0] + dx, curr_tile[1] + dy)
                if curr_tile in self.maze.warp_tunnels:
                    if nbr[0] < 0 or nbr[0] >= self.maze.width:
                        nbr = self.maze.warp_tunnels[curr_tile]
                if self.maze.is_walkable(nbr, agent=0):
                    actions.append(dname)
            return actions
        return []

    def copy(self) -> "GameState":
        """Produce an independent deep copy of the game state for AI simulation."""
        new_state = copy.copy(self)
        new_state.pacman = copy.copy(self.pacman)
        new_state.dots = set(self.dots)
        new_state.energizers = set(self.energizers)
        new_state.fruit_events_triggered = set(self.fruit_events_triggered)
        return new_state
