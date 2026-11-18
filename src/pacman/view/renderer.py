"""Pygame renderer module.

Draws the maze, Pac-Man animation, collectibles, fruit, HUD and status overlays.
This module is part of view/ and is authorized to import and use pygame.
"""
from __future__ import annotations
import math
import pygame
from typing import TYPE_CHECKING
from pacman import config

if TYPE_CHECKING:
    from pacman.model.game_state import GameState


# Colors
COLOR_BG = (0, 0, 0)
COLOR_WALL = (33, 33, 222)
COLOR_WALL_INNER = (0, 0, 80)
COLOR_DOOR = (255, 184, 255)
COLOR_DOT = (255, 230, 180)
COLOR_ENERGIZER = (255, 200, 160)
COLOR_PACMAN = (255, 255, 0)
COLOR_FRUIT_CHERRY = (220, 20, 60)
COLOR_FRUIT_STEM = (34, 139, 34)
COLOR_TEXT = (255, 255, 255)
COLOR_OVERLAY_BG = (0, 0, 0, 180)
COLOR_WIN_GOLD = (255, 215, 0)


class Renderer:
    """Handles all visual rendering using Pygame surfaces."""

    def __init__(self, tile_size: int = 24, hud_height: int = 50):
        self.tile_size = tile_size
        self.hud_height = hud_height
        self.font = pygame.font.SysFont("monospace", 16, bold=True)
        self.big_font = pygame.font.SysFont("monospace", 28, bold=True)

    def draw(self, screen: pygame.Surface, state: GameState, is_muted: bool = False) -> None:
        """Render the complete frame."""
        screen.fill(COLOR_BG)

        # 1. Draw Maze
        self._draw_maze(screen, state)

        # 2. Draw Collectibles & Fruit
        self._draw_collectibles(screen, state)

        # 3. Draw Pac-Man
        self._draw_pacman(screen, state)

        # 4. Draw HUD (Score, Lives, Timers, Mute status)
        self._draw_hud(screen, state, is_muted)

        # 5. Draw Overlays (Start Screen, Paused, Victory)
        self._draw_overlays(screen, state)

    def _draw_maze(self, screen: pygame.Surface, state: GameState) -> None:
        """Render walls and special tiles."""
        maze = state.maze
        ts = self.tile_size
        hud = self.hud_height

        for y in range(maze.height):
            for x in range(maze.width):
                char = maze.grid[y][x]
                px = x * ts
                py = y * ts + hud
                rect = pygame.Rect(px, py, ts, ts)

                if char == "#":
                    # Neon wall with inner shading
                    pygame.draw.rect(screen, COLOR_WALL, rect)
                    inner_rect = rect.inflate(-4, -4)
                    pygame.draw.rect(screen, COLOR_WALL_INNER, inner_rect)
                elif char == "-":
                    # Ghost door: thin barrier
                    door_rect = pygame.Rect(px, py + ts // 2 - 2, ts, 4)
                    pygame.draw.rect(screen, COLOR_DOOR, door_rect)

    def _draw_collectibles(self, screen: pygame.Surface, state: GameState) -> None:
        """Render dots, flashing energizers and bonus fruit."""
        ts = self.tile_size
        hud = self.hud_height

        # Regular dots (+10)
        dot_radius = max(2, ts // 8)
        for x, y in state.dots:
            cx = int(x * ts + ts // 2)
            cy = int(y * ts + ts // 2 + hud)
            pygame.draw.circle(screen, COLOR_DOT, (cx, cy), dot_radius)

        # Energizers (+50) with pulsing flashing animation
        flash_phase = (math.sin(state.clock * 8.0) + 1.0) * 0.5  # 0.0 to 1.0
        energizer_radius = int(ts // 3.2 + flash_phase * 2)
        for x, y in state.energizers:
            cx = int(x * ts + ts // 2)
            cy = int(y * ts + ts // 2 + hud)
            # Pulsing color
            color = (
                int(220 + 35 * flash_phase),
                int(160 + 60 * flash_phase),
                int(120 + 60 * flash_phase),
            )
            pygame.draw.circle(screen, color, (cx, cy), energizer_radius)

        # Fruit bonus (+100)
        if state.fruit_active:
            fx, fy = state.maze.fruit_spawn
            fcx = fx * ts + ts // 2
            fcy = fy * ts + ts // 2 + hud
            # Draw twin cherries
            r = ts // 5
            pygame.draw.circle(screen, COLOR_FRUIT_CHERRY, (fcx - r, fcy + r // 2), r)
            pygame.draw.circle(screen, COLOR_FRUIT_CHERRY, (fcx + r, fcy + r // 2), r)
            # Cherry stems
            pygame.draw.line(screen, COLOR_FRUIT_STEM, (fcx - r, fcy), (fcx, fcy - r), 2)
            pygame.draw.line(screen, COLOR_FRUIT_STEM, (fcx + r, fcy), (fcx, fcy - r), 2)

    def _draw_pacman(self, screen: pygame.Surface, state: GameState) -> None:
        """Render animated Pac-Man with 3 distinct mouth open/close frames."""
        pacman = state.pacman
        ts = self.tile_size
        hud = self.hud_height

        # Exact pixel position from continuous coordinates
        center_x = int(pacman.x * ts + ts // 2)
        center_y = int(pacman.y * ts + ts // 2 + hud)
        radius = int(ts // 2) - 1

        # Determine mouth angle based on animation cycle (at least 3 frames: closed, half, open)
        # anim_frame cycles from 0.0 to 4.0: 0->closed, 1->half, 2->wide, 3->half
        cycle_step = int(pacman.anim_frame) % 4
        if cycle_step == 0 or pacman.direction == "NONE":
            mouth_half_angle = 0.0  # Frame 1: Closed mouth
        elif cycle_step in (1, 3):
            mouth_half_angle = math.radians(25)  # Frame 2: Semi-open mouth
        else:
            mouth_half_angle = math.radians(48)  # Frame 3: Wide open mouth

        # Orientation angle in radians (Pygame y grows downwards)
        dir_angles = {
            "RIGHT": 0.0,
            "DOWN": math.pi * 0.5,
            "LEFT": math.pi,
            "UP": math.pi * 1.5,
            "NONE": 0.0,
        }
        facing_angle = dir_angles.get(pacman.direction, 0.0)

        if mouth_half_angle == 0.0:
            # Full circle
            pygame.draw.circle(screen, COLOR_PACMAN, (center_x, center_y), radius)
        else:
            # Wedge polygon: center -> arc points -> back to center
            start_angle = facing_angle + mouth_half_angle
            end_angle = facing_angle + 2.0 * math.pi - mouth_half_angle

            points = [(center_x, center_y)]
            num_points = 24
            for i in range(num_points + 1):
                ang = start_angle + (end_angle - start_angle) * (i / num_points)
                px = center_x + radius * math.cos(ang)
                py = center_y + radius * math.sin(ang)
                points.append((px, py))

            pygame.draw.polygon(screen, COLOR_PACMAN, points)

    def _draw_hud(self, screen: pygame.Surface, state: GameState, is_muted: bool = False) -> None:
        """Render HUD bar with Score, Lives, Clock and Sound status."""
        hud_rect = pygame.Rect(0, 0, screen.get_width(), self.hud_height)
        pygame.draw.rect(screen, (10, 10, 15), hud_rect)
        pygame.draw.line(screen, (50, 50, 70), (0, self.hud_height - 1), (screen.get_width(), self.hud_height - 1))

        # Score
        score_surf = self.font.render(f"SCORE: {state.score}", True, COLOR_TEXT)
        screen.blit(score_surf, (15, 15))

        # Food Remaining
        remaining = len(state.dots) + len(state.energizers)
        food_surf = self.font.render(f"FOOD: {remaining}/{state.total_food}", True, (180, 180, 200))
        screen.blit(food_surf, (screen.get_width() // 2 - 110, 15))

        # Sound Mute Status
        snd_text = "MUTED" if is_muted else "SND:ON"
        snd_color = (255, 100, 100) if is_muted else (100, 220, 100)
        snd_surf = self.font.render(snd_text, True, snd_color)
        screen.blit(snd_surf, (screen.get_width() // 2 + 35, 15))

        # Fruit Timer Indicator
        if state.fruit_active:
            fruit_txt = self.font.render(f"FRUIT: {state.fruit_timer:3.1f}s", True, (255, 80, 100))
            screen.blit(fruit_txt, (screen.get_width() // 2 + 115, 15))

        # Lives (Mini Pac-Man icons)
        lives_x = screen.get_width() - 95
        lives_lbl = self.font.render("LIVES:", True, COLOR_TEXT)
        screen.blit(lives_lbl, (lives_x - 65, 15))

        mini_radius = 7
        for i in range(state.lives):
            lx = lives_x + i * 20
            ly = 24
            pygame.draw.circle(screen, COLOR_PACMAN, (lx, ly), mini_radius)

    def _draw_overlays(self, screen: pygame.Surface, state: GameState) -> None:
        """Draw Start Screen, Pause or Victory banners."""
        w, h = screen.get_width(), screen.get_height()

        if not state.is_started:
            overlay = pygame.Surface((w, h), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 200))
            screen.blit(overlay, (0, 0))

            title = self.big_font.render("PAC-MAN AI", True, COLOR_PACMAN)
            sub = self.big_font.render("READY!", True, COLOR_WIN_GOLD)
            prompt = self.font.render("Press SPACE to Start", True, (255, 255, 255))
            ctrl1 = self.font.render("Move: Arrow Keys or ZQSD", True, (180, 180, 180))
            ctrl2 = self.font.render("Space: Pause | M: Mute | R: Restart", True, (140, 140, 160))

            screen.blit(title, (w // 2 - title.get_width() // 2, h // 2 - 100))
            screen.blit(sub, (w // 2 - sub.get_width() // 2, h // 2 - 40))
            screen.blit(prompt, (w // 2 - prompt.get_width() // 2, h // 2 + 20))
            screen.blit(ctrl1, (w // 2 - ctrl1.get_width() // 2, h // 2 + 70))
            screen.blit(ctrl2, (w // 2 - ctrl2.get_width() // 2, h // 2 + 100))

        elif state.is_paused:
            overlay = pygame.Surface((w, h), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 160))
            screen.blit(overlay, (0, 0))

            text = self.big_font.render("PAUSED", True, (255, 255, 255))
            sub = self.font.render("Press SPACE to resume", True, (200, 200, 200))
            screen.blit(text, (w // 2 - text.get_width() // 2, h // 2 - 30))
            screen.blit(sub, (w // 2 - sub.get_width() // 2, h // 2 + 15))

        elif state.is_won:
            overlay = pygame.Surface((w, h), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))

            win_txt = self.big_font.render("VICTORY!", True, COLOR_WIN_GOLD)
            score_txt = self.font.render(f"Final Score: {state.score}", True, (255, 255, 255))
            restart_txt = self.font.render("Press R to play again", True, (180, 255, 180))

            screen.blit(win_txt, (w // 2 - win_txt.get_width() // 2, h // 2 - 50))
            screen.blit(score_txt, (w // 2 - score_txt.get_width() // 2, h // 2))
            screen.blit(restart_txt, (w // 2 - restart_txt.get_width() // 2, h // 2 + 35))
