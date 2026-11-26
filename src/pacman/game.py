"""Game loop orchestrator.

Initializes Pygame, drives the main 60 FPS loop, coordinates input,
ghost search algorithms, Pac-Man AI controllers, and the control panel.
"""
from __future__ import annotations
import math
import pygame
from pacman import config
from pacman.agents import AlphaBetaAgent, MinimaxAgent, PacManController, ReflexAgent
from pacman.model.game_state import GameState
from pacman.model.maze import Maze
from pacman.view.control_panel import ControlPanel
from pacman.view.keyboard import KeyboardController
from pacman.view.renderer import Renderer
from pacman.view.sound import SoundManager


class Game:
    """Manages the main game loop, display lifecycle, subsystems and control panel."""

    def __init__(
        self,
        map_file: str = "maps/classic.txt",
        tile_size: int = 24,
        ai_mode: bool = False,
        agent_name: str = "Reflex",
        search_depth: int = config.DEFAULT_SEARCH_DEPTH,
        sensing_radius: int = config.DEFAULT_SENSING_RADIUS,
        ghost_algo: str | None = None,
    ):
        pygame.init()
        pygame.display.set_caption("Pac-Man AI - UTCN Project")

        self.tile_size = tile_size
        self.hud_height = 50
        self.panel_width = 280

        self.maze = Maze.load(map_file)
        self.state = GameState(self.maze)

        self.renderer = Renderer(tile_size=self.tile_size, hud_height=self.hud_height)
        self.controller = KeyboardController()
        self.sound_manager = SoundManager()

        board_width = self.maze.width * self.tile_size
        board_height = self.maze.height * self.tile_size + self.hud_height
        total_width = board_width + self.panel_width

        self.control_panel = ControlPanel(
            x_offset=board_width,
            width=self.panel_width,
            height=board_height,
        )

        self.ai_mode: bool = bool(ai_mode)
        self.search_depth: int = max(1, min(4, int(search_depth)))
        self.sensing_radius: int = max(1, int(sensing_radius))
        self.selected_agent_key: str = "Reflex"
        self.current_agent: PacManController = ReflexAgent()
        self._last_ai_tile: tuple[int, int] | None = None

        self.set_agent_by_key(agent_name)

        if ghost_algo:
            algo_map = {
                "astar": 0,
                "a*": 0,
                "bfs": 1,
                "dfs": 2,
                "greedy": 3,
            }
            idx = algo_map.get(ghost_algo.lower())
            if idx is not None:
                self.control_panel.select_algorithm(idx, self.state)

        self.screen = pygame.display.set_mode((total_width, board_height))
        self.clock = pygame.time.Clock()
        self.is_running = False

    def set_ai_mode(self, enabled: bool) -> None:
        self.ai_mode = bool(enabled)
        self._last_ai_tile = None
        if self.ai_mode and not self.state.is_started:
            self.state.start_game()

    def set_search_depth(self, depth: int) -> None:
        self.search_depth = max(1, min(4, int(depth)))
        if hasattr(self.current_agent, "depth"):
            self.current_agent.depth = self.search_depth

    def set_sensing_radius(self, radius: int) -> None:
        self.sensing_radius = max(1, int(radius))

    def set_agent_by_key(self, key: str) -> None:
        norm = (key or "Reflex").strip().lower()
        if norm in ("minimax",):
            self.selected_agent_key = "Minimax"
            self.current_agent = MinimaxAgent(depth=self.search_depth)
        elif norm in ("alphabeta", "alpha-beta", "alpha_beta", "ab"):
            self.selected_agent_key = "AlphaBeta"
            self.current_agent = AlphaBetaAgent(depth=self.search_depth)
        else:
            self.selected_agent_key = "Reflex"
            self.current_agent = ReflexAgent()
        self._last_ai_tile = None

    def on_game_restarted(self) -> None:
        self._last_ai_tile = None
        if hasattr(self.current_agent, "reset_stats"):
            self.current_agent.reset_stats()

    def _is_pacman_near_tile_center(self) -> bool:
        pac = self.state.pacman
        tx, ty = float(pac.tile[0]), float(pac.tile[1])
        return math.hypot(pac.x - tx, pac.y - ty) <= 0.18

    def _step_autonomous_pacman(self) -> None:
        if not self.ai_mode:
            return
        if not self.state.is_started or self.state.is_paused or self.state.is_won or self.state.is_lost:
            return

        # Autonomous timeout check
        if self.state.clock >= config.AUTONOMOUS_TIMEOUT:
            self.state.is_lost = True
            self.state.events.append("loss")
            return

        pac_tile = self.state.pacman.tile
        if pac_tile != self._last_ai_tile and self._is_pacman_near_tile_center():
            obs = self.state.observe(self.sensing_radius)
            action = self.current_agent.get_action(obs)
            self._last_ai_tile = pac_tile
            if action in ("UP", "DOWN", "LEFT", "RIGHT"):
                self.state.pacman.set_desired_direction(action)

    def run(self) -> None:
        """Execute the 60 FPS game loop."""
        self.is_running = True

        while self.is_running:
            dt = self.clock.tick(config.FPS) / 1000.0
            dt = min(dt, 0.05)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.is_running = False
                else:
                    self.controller.handle_event(event, self.state, self.sound_manager)
                    self.control_panel.handle_event(event, self.state, game=self)

            self._step_autonomous_pacman()
            self.state.update(dt)

            while self.state.events:
                evt = self.state.events.pop(0)
                self.sound_manager.play(evt)

            self.renderer.draw(
                self.screen,
                self.state,
                is_muted=self.sound_manager.muted,
                show_path_overlay=self.control_panel.show_path_overlay,
            )
            self.control_panel.draw(self.screen, self.state, game=self)

            pygame.display.flip()

        pygame.quit()