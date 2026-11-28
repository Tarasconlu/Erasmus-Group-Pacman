"""Control panel sidebar for Pac-Man AI.

Provides real-time inspection of ghost states, expanded search nodes,
dynamic switching of pathfinding algorithms and Pac-Man AI controllers,
and mouse / keyboard interaction.
This module is part of view/ and is authorized to import and use pygame.
"""
from __future__ import annotations
from typing import TYPE_CHECKING
import pygame
from pacman import config
from pacman.search import (
    AStarPathFinder,
    BFSPathFinder,
    DFSPathFinder,
    GreedyBestFirstPathFinder,
)

if TYPE_CHECKING:
    from pacman.game import Game
    from pacman.model.game_state import GameState

GHOST_COLORS = {
    0: (255, 0, 0),
    1: (255, 0, 0),      # Blinky (Red)
    2: (255, 184, 255),  # Pinky (Pink)
    3: (0, 255, 255),    # Inky (Cyan)
    4: (255, 184, 82),   # Clyde (Orange)
}


class ControlPanel:
    """Sidebar widget displaying stats and allowing real-time AI changes."""

    def __init__(self, x_offset: int, width: int = 280, height: int = 800):
        self.x = x_offset
        self.width = width
        self.height = height
        self.show_path_overlay: bool = True
        self.show_sensing_overlay: bool = True

        self.font = pygame.font.SysFont("monospace", 12, bold=True)
        self.title_font = pygame.font.SysFont("monospace", 15, bold=True)
        self.small_font = pygame.font.SysFont("monospace", 11)

        # Ghost pathfinding algorithms
        self.algorithms = [
            ("A* [1/A]", AStarPathFinder),
            ("BFS [2/B]", BFSPathFinder),
            ("DFS [3/D]", DFSPathFinder),
            ("Greedy [4/G]", GreedyBestFirstPathFinder),
        ]
        self.selected_algo_idx: int = 0

        # Pac-Man AI controllers
        self.agent_names = ["Reflex", "Minimax", "AlphaBeta"]
        self.selected_agent_idx: int = 0

        # Rects calculated dynamically during draw
        self.mode_button_rect = pygame.Rect(self.x + 12, 0, self.width - 24, 24)
        self.agent_button_rects: list[pygame.Rect] = []
        self.depth_minus_rect = pygame.Rect(self.x + 12, 0, 26, 22)
        self.depth_plus_rect = pygame.Rect(self.x + 44, 0, 26, 22)
        self.radius_minus_rect = pygame.Rect(self.x + 140, 0, 26, 22)
        self.radius_plus_rect = pygame.Rect(self.x + 172, 0, 26, 22)
        self.algo_button_rects: list[pygame.Rect] = []
        self.overlay_button_rect = pygame.Rect(self.x + 12, 0, (self.width - 30) // 2, 24)
        self.sensing_button_rect = pygame.Rect(self.x + 18 + (self.width - 30) // 2, 0, (self.width - 30) // 2, 24)
        self.restart_button_rect = pygame.Rect(self.x + 12, 0, self.width - 24, 24)

    def toggle_overlay(self) -> bool:
        self.show_path_overlay = not self.show_path_overlay
        return self.show_path_overlay

    def toggle_sensing_overlay(self) -> bool:
        self.show_sensing_overlay = not self.show_sensing_overlay
        return self.show_sensing_overlay

    def select_algorithm(self, idx: int, state: GameState) -> None:
        if 0 <= idx < len(self.algorithms):
            self.selected_algo_idx = idx
            _, algo_cls = self.algorithms[idx]
            state.set_pathfinder(algo_cls())

    def _sync_from_game(self, game: Game | None) -> None:
        if game is None:
            return
        try:
            idx = self.agent_names.index(game.selected_agent_key)
            self.selected_agent_idx = idx
        except ValueError:
            pass

    def handle_event(
        self,
        event: pygame.event.Event,
        state: GameState,
        game: Game | None = None,
    ) -> None:
        """Handle mouse clicks and keyboard shortcuts."""
        self._sync_from_game(game)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos

            if self.mode_button_rect.collidepoint(mx, my) and game is not None:
                game.set_ai_mode(not game.ai_mode)
                return

            if self.restart_button_rect.collidepoint(mx, my):
                state.restart()
                if game is not None:
                    game.on_game_restarted()
                return

            for idx, rect in enumerate(self.agent_button_rects):
                if rect.collidepoint(mx, my) and game is not None:
                    self.selected_agent_idx = idx
                    game.set_agent_by_key(self.agent_names[idx])
                    return

            if game is not None:
                if self.depth_minus_rect.collidepoint(mx, my):
                    game.set_search_depth(game.search_depth - 1)
                    return
                if self.depth_plus_rect.collidepoint(mx, my):
                    game.set_search_depth(game.search_depth + 1)
                    return
                if self.radius_minus_rect.collidepoint(mx, my):
                    game.set_sensing_radius(game.sensing_radius - 1)
                    return
                if self.radius_plus_rect.collidepoint(mx, my):
                    game.set_sensing_radius(game.sensing_radius + 1)
                    return

            for idx, rect in enumerate(self.algo_button_rects):
                if rect.collidepoint(mx, my):
                    self.select_algorithm(idx, state)
                    return

            if self.overlay_button_rect.collidepoint(mx, my):
                self.toggle_overlay()
                return
            if self.sensing_button_rect.collidepoint(mx, my):
                self.toggle_sensing_overlay()
                return

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_o, pygame.K_TAB):
                self.toggle_overlay()
                return
            if event.key == pygame.K_i:
                self.toggle_sensing_overlay()
                return
            if event.key == pygame.K_v and game is not None:
                game.set_ai_mode(not game.ai_mode)
                return

            key_map = {
                pygame.K_1: 0,
                pygame.K_KP1: 0,
                pygame.K_2: 1,
                pygame.K_KP2: 1,
                pygame.K_b: 1,
                pygame.K_3: 2,
                pygame.K_KP3: 2,
                pygame.K_4: 3,
                pygame.K_KP4: 3,
                pygame.K_g: 3,
            }
            if game is None or game.ai_mode:
                key_map[pygame.K_a] = 0
                key_map[pygame.K_d] = 2
            if event.key in key_map:
                self.select_algorithm(key_map[event.key], state)
                return

            char = event.unicode
            is_ai_or_unlinked = game is None or game.ai_mode
            if char in ("1", "&") or (is_ai_or_unlinked and char in ("a", "A")):
                self.select_algorithm(0, state)
            elif char in ("2", "é", "b", "B"):
                self.select_algorithm(1, state)
            elif char in ("3", '"') or (is_ai_or_unlinked and char in ("d", "D")):
                self.select_algorithm(2, state)
            elif char in ("4", "'", "g", "G"):
                self.select_algorithm(3, state)
            elif char in ("o", "O"):
                self.toggle_overlay()
            elif char in ("i", "I"):
                self.toggle_sensing_overlay()

    def _draw_btn(
        self,
        screen: pygame.Surface,
        rect: pygame.Rect,
        label: str,
        active: bool,
        mouse_pos: tuple[int, int],
        accent: tuple[int, int, int] = (130, 200, 255),
    ) -> None:
        hover = rect.collidepoint(mouse_pos)
        if active:
            bg = (40, 80, 130)
            border = accent
            fg = (255, 255, 255)
        elif hover:
            bg = (35, 45, 60)
            border = (100, 120, 150)
            fg = (225, 225, 240)
        else:
            bg = (25, 30, 40)
            border = (50, 60, 75)
            fg = (170, 170, 190)

        pygame.draw.rect(screen, bg, rect, border_radius=4)
        pygame.draw.rect(screen, border, rect, width=1, border_radius=4)
        surf = self.font.render(label, True, fg)
        screen.blit(surf, (rect.x + 8, rect.y + (rect.height - surf.get_height()) // 2))

    def draw(
        self,
        screen: pygame.Surface,
        state: GameState,
        game: Game | None = None,
    ) -> None:
        """Render control panel sidebar."""
        self._sync_from_game(game)
        panel_rect = pygame.Rect(self.x, 0, self.width, screen.get_height())
        pygame.draw.rect(screen, (15, 18, 25), panel_rect)
        pygame.draw.line(screen, (40, 50, 70), (self.x, 0), (self.x, screen.get_height()), 2)

        mouse_pos = pygame.mouse.get_pos()
        y = 12

        title = self.title_font.render("AI CONTROL PANEL", True, (255, 215, 0))
        screen.blit(title, (self.x + 12, y))
        y += 24

        # Clock & mode timers
        timer_txt = f"{state.mode_timer:4.1f}s" if state.mode_timer != float("inf") else "INF"
        if state.frightened_timer > 0.0:
            timer_txt = f"FRIGHT {state.frightened_timer:3.1f}s"
        info_line = f"{state.global_mode} ({timer_txt}) | Clock: {state.clock:5.1f}s"
        screen.blit(self.small_font.render(info_line, True, (200, 210, 230)), (self.x + 12, y))
        y += 18

        # Mode switch + Restart
        is_ai = bool(game and game.ai_mode)
        self.mode_button_rect = pygame.Rect(self.x + 12, y, self.width - 24, 24)
        self._draw_btn(
            screen,
            self.mode_button_rect,
            f"MODE: {'AUTONOMOUS [V]' if is_ai else 'MANUAL [V]'}",
            is_ai,
            mouse_pos,
            accent=(100, 230, 140) if is_ai else (130, 200, 255),
        )
        y += 28

        # Pac-Man AI agent buttons
        screen.blit(self.font.render("PAC-MAN AGENT", True, (255, 220, 120)), (self.x + 12, y))
        y += 18
        btn_w = (self.width - 32) // 3
        self.agent_button_rects = []
        for i, label in enumerate(self.agent_names):
            r = pygame.Rect(self.x + 12 + i * (btn_w + 4), y, btn_w, 22)
            self.agent_button_rects.append(r)
            self._draw_btn(screen, r, label, i == self.selected_agent_idx, mouse_pos)
        y += 28

        # Depth & Sensing radius controls
        depth_val = game.search_depth if game else config.DEFAULT_SEARCH_DEPTH
        radius_val = game.sensing_radius if game else config.DEFAULT_SENSING_RADIUS

        self.depth_minus_rect = pygame.Rect(self.x + 12, y, 22, 20)
        self.depth_plus_rect = pygame.Rect(self.x + 38, y, 22, 20)
        self._draw_btn(screen, self.depth_minus_rect, "-", False, mouse_pos)
        self._draw_btn(screen, self.depth_plus_rect, "+", False, mouse_pos)
        screen.blit(self.small_font.render(f"Depth:{depth_val}", True, (220, 220, 235)), (self.x + 64, y + 3))

        self.radius_minus_rect = pygame.Rect(self.x + 142, y, 22, 20)
        self.radius_plus_rect = pygame.Rect(self.x + 168, y, 22, 20)
        self._draw_btn(screen, self.radius_minus_rect, "-", False, mouse_pos)
        self._draw_btn(screen, self.radius_plus_rect, "+", False, mouse_pos)
        screen.blit(self.small_font.render(f"Rad:{radius_val}", True, (220, 220, 235)), (self.x + 194, y + 3))
        y += 26

        # Agent metrics
        agent = game.current_agent if game else None
        exp_n = getattr(agent, "last_expanded", 0)
        dec_ms = getattr(agent, "last_decision_time_ms", 0.0)
        eval_v = getattr(agent, "last_evaluation", 0.0)
        screen.blit(
            self.small_font.render(f"Agent Exp:{exp_n} | Time:{dec_ms:.1f}ms", True, (180, 220, 190)),
            (self.x + 12, y),
        )
        y += 15
        screen.blit(
            self.small_font.render(f"Eval: {eval_v:.1f}", True, (180, 220, 190)),
            (self.x + 12, y),
        )
        y += 22

        # Ghost pathfinding section
        screen.blit(self.font.render("GHOST SEARCH", True, (150, 200, 255)), (self.x + 12, y))
        y += 18
        self.algo_button_rects = []
        for i, (name, _) in enumerate(self.algorithms):
            r = pygame.Rect(self.x + 12, y + i * 25, self.width - 24, 22)
            self.algo_button_rects.append(r)
            self._draw_btn(screen, r, name, i == self.selected_algo_idx, mouse_pos)
        y += len(self.algorithms) * 25 + 6

        # Overlays & Restart
        half_w = (self.width - 28) // 2
        self.overlay_button_rect = pygame.Rect(self.x + 12, y, half_w, 22)
        self.sensing_button_rect = pygame.Rect(self.x + 16 + half_w, y, half_w, 22)
        self._draw_btn(
            screen,
            self.overlay_button_rect,
            "PATH:ON [O]" if self.show_path_overlay else "PATH:OFF [O]",
            self.show_path_overlay,
            mouse_pos,
            accent=(100, 220, 100),
        )
        self._draw_btn(
            screen,
            self.sensing_button_rect,
            "SENS:ON [I]" if self.show_sensing_overlay else "SENS:OFF [I]",
            self.show_sensing_overlay,
            mouse_pos,
            accent=(240, 190, 80),
        )
        y += 26

        self.restart_button_rect = pygame.Rect(self.x + 12, y, self.width - 24, 22)
        self._draw_btn(screen, self.restart_button_rect, "RESTART GAME [R]", False, mouse_pos)
        y += 28

        # Ghost status summary
        for g in state.ghosts:
            if y + 14 > screen.get_height():
                break
            col = GHOST_COLORS.get(g.ghost_id, (200, 200, 200))
            line = f"{g.name[:5]}:{g.state.name[:5]} P:{len(g.path)} E:{g.last_expanded_nodes}"
            screen.blit(self.small_font.render(line, True, col), (self.x + 12, y))
            y += 14