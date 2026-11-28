"""Pygame renderer module.

Draws the maze, Pac-Man animation, ghosts with 4 distinct personalities,
collectibles, fruit, HUD, path overlays and status screens.
This module is part of view/ and is authorized to import and use pygame.
"""
from __future__ import annotations
import math
import pygame
from typing import TYPE_CHECKING
from pacman import config
from pacman.model.ghost import Ghost, GhostState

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
COLOR_WIN_GOLD = (255, 215, 0)
COLOR_LOSS_RED = (255, 50, 50)

# Ghost palette
GHOST_COLORS = {
    0: (255, 0, 0),      # Legacy / fallback
    1: (255, 0, 0),      # Blinky (Red)
    2: (255, 184, 255),  # Pinky (Pink)
    3: (0, 255, 255),    # Inky (Cyan)
    4: (255, 184, 82),   # Clyde (Orange)
}
COLOR_FRIGHTENED_BLUE = (33, 33, 222)
COLOR_FRIGHTENED_WHITE = (235, 235, 255)


class Renderer:
    """Handles all visual rendering using Pygame surfaces."""

    def __init__(self, tile_size: int = 24, hud_height: int = 50):
        self.tile_size = tile_size
        self.hud_height = hud_height
        self.font = pygame.font.SysFont("monospace", 15, bold=True)
        self.big_font = pygame.font.SysFont("monospace", 28, bold=True)

    def draw(
        self,
        screen: pygame.Surface,
        state: GameState,
        is_muted: bool = False,
        show_path_overlay: bool = True,
        show_sensing_overlay: bool = False,
        sensing_radius: int = config.DEFAULT_SENSING_RADIUS,
    ) -> None:
        """Render the complete frame."""
        # 1. Fill game board area
        board_w = state.maze.width * self.tile_size
        board_h = screen.get_height()
        pygame.draw.rect(screen, COLOR_BG, (0, 0, board_w, board_h))

        # 2. Draw Maze
        self._draw_maze(screen, state)

        # 3. Draw Collectibles & Fruit
        self._draw_collectibles(screen, state)

        # 4. Draw Sensing Radius Overlay (US3.1)
        if show_sensing_overlay:
            self._draw_sensing_overlay(screen, state, sensing_radius)

        # 5. Draw Path Overlay (US2.6)
        if show_path_overlay:
            self._draw_path_overlay(screen, state)

        # 6. Draw Pac-Man
        self._draw_pacman(screen, state)

        # 7. Draw Ghosts (US2.1, US2.4, US2.5)
        self._draw_ghosts(screen, state)

        # 8. Draw HUD (Score, Lives, Timers, Mute status)
        self._draw_hud(screen, state, is_muted)

        # 9. Draw Overlays (Start Screen, Paused, Victory, Game Over)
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
                    pygame.draw.rect(screen, COLOR_WALL, rect)
                    inner_rect = rect.inflate(-4, -4)
                    pygame.draw.rect(screen, COLOR_WALL_INNER, inner_rect)
                elif char == "-":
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

        # Energizers (+50)
        flash_phase = (math.sin(state.clock * 8.0) + 1.0) * 0.5
        energizer_radius = int(ts // 3.2 + flash_phase * 2)
        for x, y in state.energizers:
            cx = int(x * ts + ts // 2)
            cy = int(y * ts + ts // 2 + hud)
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
            r = ts // 5
            pygame.draw.circle(screen, COLOR_FRUIT_CHERRY, (fcx - r, fcy + r // 2), r)
            pygame.draw.circle(screen, COLOR_FRUIT_CHERRY, (fcx + r, fcy + r // 2), r)
            pygame.draw.line(screen, COLOR_FRUIT_STEM, (fcx - r, fcy), (fcx, fcy - r), 2)
            pygame.draw.line(screen, COLOR_FRUIT_STEM, (fcx + r, fcy), (fcx, fcy - r), 2)

    def _draw_sensing_overlay(
        self,
        screen: pygame.Surface,
        state: GameState,
        sensing_radius: int,
    ) -> None:
        """Draw the Manhattan sensing diamond around Pac-Man and highlight detected ghosts."""
        ts = self.tile_size
        hud = self.hud_height
        board_w = state.maze.width * ts
        maze_h = state.maze.height * ts

        px, py = state.pacman.tile
        cx = int(px * ts + ts // 2)
        cy = int(py * ts + ts // 2)
        r_px = int((sensing_radius + 0.5) * ts)

        diamond = [
            (cx, cy - r_px),
            (cx + r_px, cy),
            (cx, cy + r_px),
            (cx - r_px, cy),
        ]
        overlay = pygame.Surface((board_w, maze_h), pygame.SRCALPHA)
        pygame.draw.polygon(overlay, (255, 200, 60, 28), diamond)
        pygame.draw.polygon(overlay, (255, 200, 60, 140), diamond, width=2)
        screen.blit(overlay, (0, hud))

        # Highlight ghosts inside Manhattan sensing radius
        ghost_ring_r = int(ts // 2) + 3
        for ghost in state.ghosts:
            gx, gy = ghost.tile
            if abs(px - gx) + abs(py - gy) <= sensing_radius:
                gcx = int(ghost.x * ts + ts // 2)
                gcy = int(ghost.y * ts + ts // 2 + hud)
                pygame.draw.circle(screen, (255, 220, 80), (gcx, gcy), ghost_ring_r, width=2)

    def _draw_path_overlay(self, screen: pygame.Surface, state: GameState) -> None:
        """Draw path trails and target markers in ghost colors (US2.6)."""
        ts = self.tile_size
        hud = self.hud_height

        for ghost in state.ghosts:
            if ghost.state == GhostState.IN_HOUSE:
                continue

            col = GHOST_COLORS.get(ghost.ghost_id, (255, 255, 255))

            # 1. Target tile outline
            tx, ty = ghost.target_tile
            if state.maze.is_in_bounds(ghost.target_tile):
                t_rect = pygame.Rect(tx * ts + 2, ty * ts + hud + 2, ts - 4, ts - 4)
                pygame.draw.rect(screen, col, t_rect, width=2, border_radius=3)

            # 2. Path line connecting waypoints
            if len(ghost.path) > 1:
                points = []
                for px, py in ghost.path:
                    cx = int(px * ts + ts // 2)
                    cy = int(py * ts + ts // 2 + hud)
                    points.append((cx, cy))
                # Only draw segments that do not jump across the warp tunnel
                for i in range(len(points) - 1):
                    p1, p2 = points[i], points[i + 1]
                    if abs(p1[0] - p2[0]) < ts * 3:
                        pygame.draw.line(screen, col, p1, p2, width=2)

    def _draw_pacman(self, screen: pygame.Surface, state: GameState) -> None:
        """Render animated Pac-Man with 3 distinct mouth open/close frames."""
        pacman = state.pacman
        ts = self.tile_size
        hud = self.hud_height

        center_x = int(pacman.x * ts + ts // 2)
        center_y = int(pacman.y * ts + ts // 2 + hud)
        radius = int(ts // 2) - 1

        cycle_step = int(pacman.anim_frame) % 4
        if cycle_step == 0 or pacman.direction == "NONE":
            mouth_half_angle = 0.0
        elif cycle_step in (1, 3):
            mouth_half_angle = math.radians(25)
        else:
            mouth_half_angle = math.radians(48)

        dir_angles = {
            "RIGHT": 0.0,
            "DOWN": math.pi * 0.5,
            "LEFT": math.pi,
            "UP": math.pi * 1.5,
            "NONE": 0.0,
        }
        facing_angle = dir_angles.get(pacman.direction, 0.0)

        if mouth_half_angle == 0.0:
            pygame.draw.circle(screen, COLOR_PACMAN, (center_x, center_y), radius)
        else:
            start_angle = facing_angle + mouth_half_angle
            end_angle = facing_angle + 2.0 * math.pi - mouth_half_angle

            points = [(center_x, center_y)]
            for i in range(25):
                ang = start_angle + (end_angle - start_angle) * (i / 24.0)
                px = center_x + radius * math.cos(ang)
                py = center_y + radius * math.sin(ang)
                points.append((px, py))

            pygame.draw.polygon(screen, COLOR_PACMAN, points)

    def _draw_ghosts(self, screen: pygame.Surface, state: GameState) -> None:
        """Render ghosts with bodies, animated skirts, and eyes facing direction."""
        ts = self.tile_size
        hud = self.hud_height

        for ghost in state.ghosts:
            cx = int(ghost.x * ts + ts // 2)
            cy = int(ghost.y * ts + ts // 2 + hud)
            r = int(ts // 2) - 1

            # Decide ghost body color
            if ghost.state == GhostState.EATEN:
                body_color = None  # Only draw eyes
            elif ghost.state == GhostState.FRIGHTENED:
                # Flashing in the last 2 seconds
                if state.frightened_timer <= 2.0 and int(state.clock * 5.0) % 2 == 1:
                    body_color = COLOR_FRIGHTENED_WHITE
                else:
                    body_color = COLOR_FRIGHTENED_BLUE
            else:
                body_color = GHOST_COLORS.get(ghost.ghost_id, (255, 0, 0))

            # 1. Draw Body & Wavy Tentacles
            if body_color is not None:
                # Top half circle
                pygame.draw.circle(screen, body_color, (cx, cy), r)
                # Lower rectangular skirt
                skirt_rect = pygame.Rect(cx - r, cy, 2 * r, r)
                pygame.draw.rect(screen, body_color, skirt_rect)
                # Wavy skirt cutouts at bottom
                skirt_r = max(2, r // 3)
                for i in range(3):
                    sx = cx - r + skirt_r + i * (2 * skirt_r)
                    pygame.draw.circle(screen, COLOR_BG, (sx, cy + r), skirt_r // 2)

            # 2. Draw Eyes & Pupils
            eye_offset_x = 0
            eye_offset_y = 0
            if ghost.direction == "LEFT":
                eye_offset_x = -2
            elif ghost.direction == "RIGHT":
                eye_offset_x = 2
            elif ghost.direction == "UP":
                eye_offset_y = -2
            elif ghost.direction == "DOWN":
                eye_offset_y = 2

            eye_r = max(2, r // 3)
            pupil_r = max(1, eye_r // 2)
            left_eye = (cx - r // 2 + eye_offset_x, cy - r // 4 + eye_offset_y)
            right_eye = (cx + r // 2 + eye_offset_x, cy - r // 4 + eye_offset_y)

            # Eye whites
            pygame.draw.circle(screen, (255, 255, 255), left_eye, eye_r)
            pygame.draw.circle(screen, (255, 255, 255), right_eye, eye_r)

            # Pupils (Blue normally, Orange if Frightened)
            pupil_col = (255, 100, 0) if ghost.state == GhostState.FRIGHTENED else (0, 0, 200)
            pygame.draw.circle(screen, pupil_col, (left_eye[0] + eye_offset_x // 2, left_eye[1] + eye_offset_y // 2), pupil_r)
            pygame.draw.circle(screen, pupil_col, (right_eye[0] + eye_offset_x // 2, right_eye[1] + eye_offset_y // 2), pupil_r)

    def _draw_hud(self, screen: pygame.Surface, state: GameState, is_muted: bool = False) -> None:
        """Render HUD bar with Score, Food, Lives and Sound status."""
        board_w = state.maze.width * self.tile_size
        hud_rect = pygame.Rect(0, 0, board_w, self.hud_height)
        pygame.draw.rect(screen, (10, 10, 15), hud_rect)
        pygame.draw.line(screen, (50, 50, 70), (0, self.hud_height - 1), (board_w, self.hud_height - 1))

        # Score
        score_surf = self.font.render(f"SCORE: {state.score}", True, COLOR_TEXT)
        screen.blit(score_surf, (15, 15))

        # Food Remaining
        remaining = len(state.dots) + len(state.energizers)
        food_surf = self.font.render(f"FOOD: {remaining}/{state.total_food}", True, (180, 180, 200))
        screen.blit(food_surf, (board_w // 2 - 110, 15))

        # Sound Mute Status
        snd_text = "MUTED" if is_muted else "SND:ON"
        snd_color = (255, 100, 100) if is_muted else (100, 220, 100)
        snd_surf = self.font.render(snd_text, True, snd_color)
        screen.blit(snd_surf, (board_w // 2 + 35, 15))

        # Lives
        lives_x = board_w - 95
        lives_lbl = self.font.render("LIVES:", True, COLOR_TEXT)
        screen.blit(lives_lbl, (lives_x - 60, 15))

        mini_radius = 7
        for i in range(state.lives):
            lx = lives_x + i * 20
            ly = 24
            pygame.draw.circle(screen, COLOR_PACMAN, (lx, ly), mini_radius)

    def _draw_overlays(self, screen: pygame.Surface, state: GameState) -> None:
        """Draw Start Screen, Pause, Victory or Game Over banners."""
        board_w = state.maze.width * self.tile_size
        h = screen.get_height()

        if not state.is_started:
            overlay = pygame.Surface((board_w, h), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 210))
            screen.blit(overlay, (0, 0))

            title = self.big_font.render("PAC-MAN AI", True, COLOR_PACMAN)
            sub = self.big_font.render("READY!", True, COLOR_WIN_GOLD)
            prompt = self.font.render("Press SPACE to Start", True, (255, 255, 255))
            ctrl1 = self.font.render("Move: Arrow Keys or ZQSD", True, (180, 180, 180))
            ctrl2 = self.font.render("1-4: AI Pathfinder | O: Path Overlay", True, (140, 180, 255))

            screen.blit(title, (board_w // 2 - title.get_width() // 2, h // 2 - 110))
            screen.blit(sub, (board_w // 2 - sub.get_width() // 2, h // 2 - 50))
            screen.blit(prompt, (board_w // 2 - prompt.get_width() // 2, h // 2 + 10))
            screen.blit(ctrl1, (board_w // 2 - ctrl1.get_width() // 2, h // 2 + 60))
            screen.blit(ctrl2, (board_w // 2 - ctrl2.get_width() // 2, h // 2 + 90))

        elif state.is_paused:
            overlay = pygame.Surface((board_w, h), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 160))
            screen.blit(overlay, (0, 0))

            text = self.big_font.render("PAUSED", True, (255, 255, 255))
            sub = self.font.render("Press SPACE to resume", True, (200, 200, 200))
            screen.blit(text, (board_w // 2 - text.get_width() // 2, h // 2 - 30))
            screen.blit(sub, (board_w // 2 - sub.get_width() // 2, h // 2 + 15))

        elif state.is_won:
            overlay = pygame.Surface((board_w, h), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))

            win_txt = self.big_font.render("VICTORY!", True, COLOR_WIN_GOLD)
            score_txt = self.font.render(f"Final Score: {state.score}", True, (255, 255, 255))
            restart_txt = self.font.render("Press R to play again", True, (180, 255, 180))

            screen.blit(win_txt, (board_w // 2 - win_txt.get_width() // 2, h // 2 - 50))
            screen.blit(score_txt, (board_w // 2 - score_txt.get_width() // 2, h // 2))
            screen.blit(restart_txt, (board_w // 2 - restart_txt.get_width() // 2, h // 2 + 35))

        elif state.is_lost:
            overlay = pygame.Surface((board_w, h), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 200))
            screen.blit(overlay, (0, 0))

            loss_txt = self.big_font.render("GAME OVER", True, COLOR_LOSS_RED)
            score_txt = self.font.render(f"Final Score: {state.score}", True, (255, 255, 255))
            restart_txt = self.font.render("Press R to try again", True, (255, 180, 180))

            screen.blit(loss_txt, (board_w // 2 - loss_txt.get_width() // 2, h // 2 - 50))
            screen.blit(score_txt, (board_w // 2 - score_txt.get_width() // 2, h // 2))
            screen.blit(restart_txt, (board_w // 2 - restart_txt.get_width() // 2, h // 2 + 35))
