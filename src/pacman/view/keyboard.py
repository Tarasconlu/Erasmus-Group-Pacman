"""Keyboard controller for manual play.

Translates pygame key events into Pac-Man movement commands and game controls.
"""
from __future__ import annotations
import pygame
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pacman.game import Game
    from pacman.model.game_state import GameState
    from pacman.view.sound import SoundManager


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

    def handle_event(
        self,
        event: pygame.event.Event,
        state: GameState,
        sound_mgr: SoundManager | None = None,
        game: Game | None = None,
    ) -> None:
        """Process keyboard events."""
        if event.type == pygame.KEYDOWN:
            # Mute toggle (M)
            if event.key == pygame.K_m and sound_mgr is not None:
                sound_mgr.toggle_mute()
                return

            # Start / Pause toggle (Space)
            if event.key == pygame.K_SPACE:
                if not state.is_started:
                    state.start_game()
                else:
                    state.toggle_pause()
                return

            # Restart (R)
            if event.key == pygame.K_r:
                state.restart()
                if game is not None:
                    game.on_game_restarted()
                return

            # Direction steering (also starts game if on start screen)
            if event.key in self.key_map:
                if not state.is_started:
                    state.start_game()
                direction = self.key_map[event.key]
                state.pacman.set_desired_direction(direction)
