"""Control panel sidebar for Pac-Man AI.

Provides real-time inspection of ghost states, expanded search nodes,
dynamic switching of pathfinding algorithms (US2.6), and mouse / keyboard interaction.
This module is part of view/ and is authorized to import and use pygame.
"""
from __future__ import annotations
import pygame
from typing import TYPE_CHECKING
from pacman.search import BFSPathFinder, DFSPathFinder, AStarPathFinder, GreedyBestFirstPathFinder

if TYPE_CHECKING:
    from pacman.model.game_state import GameState

# Ghost Colors
GHOST_COLORS = {
    0: (255, 0, 0),      # Legacy / fallback
    1: (255, 0, 0),      # Blinky (Red)
    2: (255, 184, 255),  # Pinky (Pink)
    3: (0, 255, 255),    # Inky (Cyan)
    4: (255, 184, 82),   # Clyde (Orange)
}


class ControlPanel:
    """Sidebar widget displaying stats and allowing real-time algorithm changes."""

    def __init__(self, x_offset: int, width: int = 280, height: int = 800):
        self.x = x_offset
        self.width = width
        self.height = height
        self.show_path_overlay: bool = True

        self.font = pygame.font.SysFont("monospace", 13, bold=True)
        self.title_font = pygame.font.SysFont("monospace", 16, bold=True)
        self.small_font = pygame.font.SysFont("monospace", 11)

        # Algorithm selection
        self.algorithms = [
            ("A* Search [1/A]", AStarPathFinder),
            ("Breadth-First [2/B]", BFSPathFinder),
            ("Depth-First [3/D]", DFSPathFinder),
            ("Greedy Best-First [4/G]", GreedyBestFirstPathFinder),
        ]
        self.selected_algo_idx: int = 0

        # Clickable button areas
        self.algo_button_rects: list[pygame.Rect] = []
        self.overlay_button_rect: pygame.Rect = pygame.Rect(self.x + 12, 0, self.width - 24, 28)
        self._update_button_rects()

    def _update_button_rects(self) -> None:
        """Calculate layout coordinates for interactive buttons."""
        base_y = 135
        self.algo_button_rects = [
            pygame.Rect(self.x + 12, base_y + i * 36, self.width - 24, 28)
            for i in range(len(self.algorithms))
        ]
        self.overlay_button_rect = pygame.Rect(
            self.x + 12, base_y + len(self.algorithms) * 36 + 12, self.width - 24, 28
        )

    def toggle_overlay(self) -> bool:
        """Toggle ghost path overlay on/off."""
        self.show_path_overlay = not self.show_path_overlay
        return self.show_path_overlay

    def select_algorithm(self, idx: int, state: GameState) -> None:
        """Switch the pathfinding algorithm across all ghosts."""
        if 0 <= idx < len(self.algorithms):
            self.selected_algo_idx = idx
            _, algo_cls = self.algorithms[idx]
            state.set_pathfinder(algo_cls())

    def handle_event(self, event: pygame.event.Event, state: GameState) -> None:
        """Handle mouse clicks and keyboard shortcuts for algorithm switching."""
        # 1. Mouse Click Support
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            for idx, rect in enumerate(self.algo_button_rects):
                if rect.collidepoint(mx, my):
                    self.select_algorithm(idx, state)
                    return
            if self.overlay_button_rect.collidepoint(mx, my):
                self.toggle_overlay()
                return

        # 2. Keyboard Shortcuts (QWERTY, AZERTY & Numpad)
        if event.type == pygame.KEYDOWN:
            # Path overlay toggle
            if event.key in (pygame.K_o, pygame.K_TAB):
                self.toggle_overlay()
                return

            # Direct keycodes
            key_map = {
                pygame.K_1: 0,
                pygame.K_KP1: 0,
                pygame.K_a: 0,
                pygame.K_2: 1,
                pygame.K_KP2: 1,
                pygame.K_b: 1,
                pygame.K_3: 2,
                pygame.K_KP3: 2,
                pygame.K_d: 2,
                pygame.K_4: 3,
                pygame.K_KP4: 3,
                pygame.K_g: 3,
            }
            if event.key in key_map:
                self.select_algorithm(key_map[event.key], state)
                return

            # AZERTY unicode top-row mappings
            char = event.unicode
            if char in ("1", "&", "a", "A"):
                self.select_algorithm(0, state)
            elif char in ("2", "é", "b", "B"):
                self.select_algorithm(1, state)
            elif char in ("3", '"', "d", "D"):
                self.select_algorithm(2, state)
            elif char in ("4", "'", "g", "G"):
                self.select_algorithm(3, state)
            elif char in ("o", "O"):
                self.toggle_overlay()

    def draw(self, screen: pygame.Surface, state: GameState) -> None:
        """Render control panel sidebar."""
        panel_rect = pygame.Rect(self.x, 0, self.width, screen.get_height())
        pygame.draw.rect(screen, (15, 18, 25), panel_rect)
        pygame.draw.line(screen, (40, 50, 70), (self.x, 0), (self.x, screen.get_height()), 2)

        curr_y = 18

        # Header Title
        title_surf = self.title_font.render("AI CONTROL PANEL", True, (255, 215, 0))
        screen.blit(title_surf, (self.x + 15, curr_y))
        curr_y += 32

        # Mode & Timers Section
        mode_label = f"MODE: {state.global_mode}"
        mode_color = (100, 255, 100) if state.global_mode == "SCATTER" else (255, 100, 100)
        mode_surf = self.font.render(mode_label, True, mode_color)
        screen.blit(mode_surf, (self.x + 15, curr_y))
        curr_y += 20

        timer_txt = f"Timer: {state.mode_timer:4.1f}s" if state.mode_timer != float("inf") else "Timer: INF"
        if state.frightened_timer > 0.0:
            timer_txt = f"FRIGHTENED: {state.frightened_timer:3.1f}s"
        timer_surf = self.font.render(timer_txt, True, (200, 200, 220))
        screen.blit(timer_surf, (self.x + 15, curr_y))
        curr_y += 30

        # Ghost Pathfinding Section Header
        algo_title = self.title_font.render("GHOST PATHFINDING", True, (150, 200, 255))
        screen.blit(algo_title, (self.x + 15, curr_y))
        curr_y += 25

        # Render Interactive Algorithm Buttons
        mouse_pos = pygame.mouse.get_pos()
        for i, (name, _) in enumerate(self.algorithms):
            btn_rect = self.algo_button_rects[i]
            is_active = (i == self.selected_algo_idx)
            is_hover = btn_rect.collidepoint(mouse_pos)

            if is_active:
                bg_col = (40, 80, 130)
                border_col = (130, 200, 255)
            elif is_hover:
                bg_col = (35, 45, 60)
                border_col = (100, 120, 150)
            else:
                bg_col = (25, 30, 40)
                border_col = (50, 60, 75)

            pygame.draw.rect(screen, bg_col, btn_rect, border_radius=4)
            pygame.draw.rect(screen, border_col, btn_rect, width=1, border_radius=4)

            text_col = (255, 255, 255) if is_active else (170, 170, 190)
            algo_surf = self.font.render(name, True, text_col)
            screen.blit(algo_surf, (btn_rect.x + 10, btn_rect.y + 6))

        curr_y = self.overlay_button_rect.y

        # Render Interactive Overlay Toggle Button
        is_ov_hover = self.overlay_button_rect.collidepoint(mouse_pos)
        ov_bg = (35, 55, 40) if self.show_path_overlay else (45, 30, 30)
        if is_ov_hover:
            ov_bg = (50, 75, 55) if self.show_path_overlay else (65, 40, 40)
        ov_border = (100, 220, 100) if self.show_path_overlay else (220, 100, 100)

        pygame.draw.rect(screen, ov_bg, self.overlay_button_rect, border_radius=4)
        pygame.draw.rect(screen, ov_border, self.overlay_button_rect, width=1, border_radius=4)

        ov_text = "PATH OVERLAY: ON [O]" if self.show_path_overlay else "PATH OVERLAY: OFF [O]"
        ov_surf = self.font.render(ov_text, True, (255, 255, 255))
        screen.blit(ov_surf, (self.overlay_button_rect.x + 10, self.overlay_button_rect.y + 6))

        curr_y += 45

        # Ghost Metrics Section
        ghosts_title = self.title_font.render("GHOST METRICS", True, (255, 200, 150))
        screen.blit(ghosts_title, (self.x + 15, curr_y))
        curr_y += 25

        for g in state.ghosts:
            col = GHOST_COLORS.get(g.ghost_id, (200, 200, 200))
            name_surf = self.font.render(f"{g.name}: {g.state.name}", True, col)
            screen.blit(name_surf, (self.x + 15, curr_y))
            curr_y += 18

            stats_str = f"Path: {len(g.path)} | Exp: {g.last_expanded_nodes} ({g.last_search_time_ms:.1f}ms)"
            stats_surf = self.small_font.render(stats_str, True, (170, 170, 190))
            screen.blit(stats_surf, (self.x + 20, curr_y))
            curr_y += 24
