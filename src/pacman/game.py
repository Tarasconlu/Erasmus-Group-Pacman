"""Game loop orchestrator.

Initializes Pygame, drives the main 60 FPS loop, coordinates input,
ghost search algorithms, and the AI control panel.
"""
from __future__ import annotations
import sys
import pygame
from typing import Optional
from pacman import config
from pacman.model.maze import Maze
from pacman.model.game_state import GameState
from pacman.view.renderer import Renderer
from pacman.view.keyboard import KeyboardController
from pacman.view.sound import SoundManager
from pacman.view.control_panel import ControlPanel


class Game:
    """Manages the main game loop, display lifecycle, subsystems and control panel."""

    def __init__(self, map_file: str = "maps/classic.txt", tile_size: int = 24):
        pygame.init()
        pygame.display.set_caption("Pac-Man AI - UTCN Project")

        self.tile_size = tile_size
        self.hud_height = 50
        self.panel_width = 280

        # Load maze and initialize state
        self.maze = Maze.load(map_file)
        self.state = GameState(self.maze)

        # View, audio, control panel and controller
        self.renderer = Renderer(tile_size=self.tile_size, hud_height=self.hud_height)
        self.controller = KeyboardController()
        self.sound_manager = SoundManager()

        board_width = self.maze.width * self.tile_size
        board_height = self.maze.height * self.tile_size + self.hud_height
        total_width = board_width + self.panel_width

        self.control_panel = ControlPanel(x_offset=board_width, width=self.panel_width, height=board_height)

        # Display surface
        self.screen = pygame.display.set_mode((total_width, board_height))

        self.clock = pygame.time.Clock()
        self.is_running = False

    def run(self) -> None:
        """Execute the 60 FPS game loop."""
        self.is_running = True

        while self.is_running:
            # Fixed or delta time targeting 60 FPS
            dt = self.clock.tick(config.FPS) / 1000.0
            dt = min(dt, 0.05)

            # Event processing
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.is_running = False
                else:
                    self.controller.handle_event(event, self.state, self.sound_manager)
                    self.control_panel.handle_event(event, self.state)

            # Update game simulation (Pac-Man, ghosts, search, timers)
            self.state.update(dt)

            # Dispatch sound events
            while self.state.events:
                evt = self.state.events.pop(0)
                self.sound_manager.play(evt)

            # Render frame
            self.renderer.draw(
                self.screen,
                self.state,
                is_muted=self.sound_manager.muted,
                show_path_overlay=self.control_panel.show_path_overlay,
            )
            # Render AI Control Panel
            self.control_panel.draw(self.screen, self.state)

            pygame.display.flip()

        pygame.quit()
