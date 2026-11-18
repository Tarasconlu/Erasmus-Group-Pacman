"""Game loop orchestrator.

Initializes Pygame, drives the main 60 FPS loop, coordinates input and rendering.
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


class Game:
    """Manages the main game loop, display lifecycle and subsystems."""

    def __init__(self, map_file: str = "maps/classic.txt", tile_size: int = 24):
        pygame.init()
        pygame.display.set_caption("Pac-Man AI - Manual Mode")

        self.tile_size = tile_size
        self.hud_height = 50

        # Load maze and initialize state
        self.maze = Maze.load(map_file)
        self.state = GameState(self.maze)

        # View, audio and controller
        self.renderer = Renderer(tile_size=self.tile_size, hud_height=self.hud_height)
        self.controller = KeyboardController()
        self.sound_manager = SoundManager()

        # Display surface
        window_width = self.maze.width * self.tile_size
        window_height = self.maze.height * self.tile_size + self.hud_height
        self.screen = pygame.display.set_mode((window_width, window_height))

        self.clock = pygame.time.Clock()
        self.is_running = False

    def run(self) -> None:
        """Execute the 60 FPS game loop."""
        self.is_running = True

        while self.is_running:
            # Fixed or delta time targeting 60 FPS
            dt = self.clock.tick(config.FPS) / 1000.0
            # Clamp dt to prevent tunneling on lag spikes
            dt = min(dt, 0.05)

            # Event processing
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.is_running = False
                else:
                    self.controller.handle_event(event, self.state, self.sound_manager)

            # Update game logic
            self.state.update(dt)

            # Dispatch sound events
            while self.state.events:
                evt = self.state.events.pop(0)
                self.sound_manager.play(evt)

            # Render frame
            self.renderer.draw(self.screen, self.state, is_muted=self.sound_manager.muted)
            pygame.display.flip()

        pygame.quit()
