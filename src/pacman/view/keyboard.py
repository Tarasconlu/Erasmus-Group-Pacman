"""Keyboard controller for manual play.

Translates pygame key events into Pac-Man movement commands and game controls.
"""
from __future__ import annotations
import pygame
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pacman.model.game_state import GameState


class KeyboardController:
    """Handles keyboard input for manual play."""

    def __init__(self):
        # Key mapping for 4-way movement (Arrow keys + WASD / ZQSD)
        self.key_map = {
            pygame.K_UP: "UP",
            pygame.K_w: "UP",
            pygame.K_z: "UP",
            pygame.K_DOWN: "DOWN",
            pygame.K_s: "DOWN",
            pygame.K_LEFT: "LEFT",
            pygame.K_a: "LEFT",
            pygame.K_q: "LEFT",
            pygame.K_RIGHT: "RIGHT",
            pygame.K_d: "RIGHT",
        }

    def handle_event(self, event: pygame.event.Event, state: GameState) -> None:
        """Process keyboard events."""
        if event.type == pygame.KEYDOWN:
            # Pause toggle (Space)
            if event.key == pygame.K_SPACE:
                state.toggle_pause()
                return

            # Restart (R)
            if event.key == pygame.K_r:
                state.restart()
                return

            # Direction steering
            if event.key in self.key_map:
                direction = self.key_map[event.key]
                state.pacman.set_desired_direction(direction)
