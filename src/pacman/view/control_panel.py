"""Control panel sidebar for Pac-Man AI.

Provides real-time inspection of ghost states, expanded search nodes,
and dynamic switching of pathfinding algorithms (US2.6).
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
    0: (255, 0, 0),      # Blinky (Red)
    1: (255, 184, 255),  # Pinky (Pink)
    2: (0, 255, 255),    # Inky (Cyan)
    3: (255, 184, 82),   # Clyde (Orange)
}


class ControlPanel:
    """Sidebar widget displaying stats and allowing real-time algorithm changes."""

    def __init__(self, x_offset: int, width: int = 260, height: int = 800):
        self.x = x_offset
        self.width = width
        self.height = height
        self.show_path_overlay: bool = True

        self.font = pygame.font.SysFont("monospace", 14, bold=True)
        self.title_font = pygame.font.SysFont("monospace", 17, bold=True)
        self.small_font = pygame.font.SysFont("monospace", 12)

        # Algorithm selection
        self.algorithms = [
            ("A* Search", AStarPathFinder),
            ("Breadth-First (BFS)", BFSPathFinder),
            ("Depth-First (DFS)", DFSPathFinder),
            ("Greedy Best-First", GreedyBestFirstPathFinder),
        ]
        self.selected_algo_idx: int = 0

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

    def next_algorithm(self, state: GameState) -> None:
        """Cycle to the next search algorithm."""
        next_idx = (self.selected_algo_idx + 1) % len(self.algorithms)
        self.select_algorithm(next_idx, state)

    def handle_event(self, event: pygame.event.Event, state: GameState) -> None:
        """Handle keyboard shortcuts for panel configuration."""
        if event.type == pygame.KEYDOWN:
            # Toggle Path Overlay with O or TAB
            if event.key in (pygame.K_o, pygame.K_TAB):
                self.toggle_overlay()

            # Numeric keys 1..4 to select search algorithm
            if event.key == pygame.K_1:
                self.select_algorithm(0, state)  # A*
            elif event.key == pygame.K_2:
                self.select_algorithm(1, state)  # BFS
            elif event.key == pygame.K_3:
                self.select_algorithm(2, state)  # DFS
            elif event.key == pygame.K_4:
                self.select_algorithm(3, state)  # Greedy

    def draw(self, screen: pygame.Surface, state: GameState) -> None:
        """Render control panel sidebar."""
        panel_rect = pygame.Rect(self.x, 0, self.width, screen.get_height())
        pygame.draw.rect(screen, (15, 18, 25), panel_rect)
        pygame.draw.line(screen, (40, 50, 70), (self.x, 0), (self.x, screen.get_height()), 2)

        curr_y = 20

        # Title
        title_surf = self.title_font.render("AI CONTROL PANEL", True, (255, 215, 0))
        screen.blit(title_surf, (self.x + 15, curr_y))
        curr_y += 35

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

        # Search Algorithm Section
        algo_title = self.title_font.render("GHOST PATHFINDING", True, (150, 200, 255))
        screen.blit(algo_title, (self.x + 15, curr_y))
        curr_y += 25

        for i, (name, _) in enumerate(self.algorithms):
            is_active = (i == self.selected_algo_idx)
            btn_rect = pygame.Rect(self.x + 12, curr_y, self.width - 24, 26)
            bg_col = (30, 60, 100) if is_active else (25, 30, 40)
            border_col = (100, 180, 255) if is_active else (50, 60, 75)
            pygame.draw.rect(screen, bg_col, btn_rect, border_radius=4)
            pygame.draw.rect(screen, border_col, btn_rect, width=1, border_radius=4)

            text_col = (255, 255, 255) if is_active else (160, 160, 180)
            algo_surf = self.font.render(f"[{i+1}] {name}", True, text_col)
            screen.blit(algo_surf, (self.x + 20, curr_y + 4))
            curr_y += 32

        curr_y += 10

        # Path Overlay Status
        ov_text = "OVERLAY [O]: ON" if self.show_path_overlay else "OVERLAY [O]: OFF"
        ov_col = (100, 255, 100) if self.show_path_overlay else (180, 100, 100)
        ov_surf = self.font.render(ov_text, True, ov_col)
        screen.blit(ov_surf, (self.x + 15, curr_y))
        curr_y += 30

        # Ghost Metrics Section
        ghosts_title = self.title_font.render("GHOST METRICS", True, (255, 200, 150))
        screen.blit(ghosts_title, (self.x + 15, curr_y))
        curr_y += 25

        for g in state.ghosts:
            col = GHOST_COLORS.get(g.ghost_id, (200, 200, 200))
            # Ghost Header
            name_surf = self.font.render(f"{g.name}: {g.state.name}", True, col)
            screen.blit(name_surf, (self.x + 15, curr_y))
            curr_y += 18

            # Stats line
            stats_str = f"Path: {len(g.path)} | Exp: {g.last_expanded_nodes} ({g.last_search_time_ms:.1f}ms)"
            stats_surf = self.small_font.render(stats_str, True, (170, 170, 190))
            screen.blit(stats_surf, (self.x + 20, curr_y))
            curr_y += 24
