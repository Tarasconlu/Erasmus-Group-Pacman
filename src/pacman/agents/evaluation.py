from __future__ import annotations

from typing import TYPE_CHECKING

from pacman import config
from pacman.model.ghost import GhostState

if TYPE_CHECKING:
    from pacman.model.game_state import GameState


def _manhattan(a: tuple[int, int], b: tuple[int, int]) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def evaluate_state(state: GameState) -> float:
    """Evaluate a game state from Pac-Man's perspective (higher is better).

    Uses exact maze shortest-path distances (respecting walls and warp tunnels)
    and calibrated food weights so consuming a dot is always strictly better
    than hovering next to it, plus a smooth ghost danger curve without cliffs.
    """
    if getattr(state, "is_won", False):
        return float(state.score) + 10000.0
    if getattr(state, "is_lost", False):
        return float(state.score) - 10000.0

    score = float(state.score)
    pac_tile = state.pacman.tile
    maze = state.maze

    all_food = state.dots | state.energizers
    remaining_food = len(all_food)
    score -= config.AI_FOOD_REMAINING_PENALTY * remaining_food

    if remaining_food > 0:
        nearest_food_dist = maze.nearest_target_distance(pac_tile, all_food)
        if nearest_food_dist is None:
            nearest_food_dist = min(_manhattan(pac_tile, f) for f in all_food)
        score += config.AI_NEAREST_FOOD_WEIGHT / (nearest_food_dist + 1.0)

    danger_radius = config.AI_DANGER_GHOST_RADIUS
    danger_cutoff_inv = 1.0 / (danger_radius + 1.0)

    for ghost in getattr(state, "ghosts", []):
        if ghost.state == GhostState.IN_HOUSE or ghost.state == GhostState.EATEN:
            continue
        dist = maze.shortest_distance(pac_tile, ghost.tile)
        if ghost.state == GhostState.FRIGHTENED:
            score += config.AI_FRIGHTENED_GHOST_WEIGHT / (dist + 1.0)
        elif ghost.state in (GhostState.CHASE, GhostState.SCATTER):
            if dist <= 1:
                score -= config.AI_DANGER_GHOST_IMMEDIATE_PENALTY
            elif dist <= danger_radius:
                score -= config.AI_DANGER_GHOST_WEIGHT * ((1.0 / dist) - danger_cutoff_inv)

    return score