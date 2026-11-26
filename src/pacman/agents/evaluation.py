from __future__ import annotations

from typing import TYPE_CHECKING

from pacman.model.ghost import GhostState

if TYPE_CHECKING:
    from pacman.model.game_state import GameState


def _manhattan(a: tuple[int, int], b: tuple[int, int]) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def evaluate_state(state: GameState) -> float:
    """Evaluate a game state from Pac-Man's perspective (higher is better).

    Weights:
    - Base score (`state.score`) + remaining food penalty (-15 per food item)
    - Nearest food bonus (+120 / (dist + 1)) to encourage progress
    - Dangerous ghost penalty (-400 / dist for ghosts at Manhattan dist <= 4)
    - Frightened ghost bonus (+180 / (dist + 1)) when safe to chase
    - Win / lose terminal adjustments
    """
    if getattr(state, "is_won", False):
        return float(state.score) + 10000.0
    if getattr(state, "is_lost", False):
        return float(state.score) - 10000.0

    score = float(state.score)
    pac_tile = state.pacman.tile

    foods = list(state.dots) + list(state.energizers)
    remaining_food = len(foods)
    score -= 15.0 * remaining_food

    if foods:
        nearest_food_dist = min(_manhattan(pac_tile, f) for f in foods)
        score += 120.0 / (nearest_food_dist + 1.0)

    for ghost in getattr(state, "ghosts", []):
        if ghost.state == GhostState.IN_HOUSE or ghost.state == GhostState.EATEN:
            continue
        dist = _manhattan(pac_tile, ghost.tile)
        if ghost.state == GhostState.FRIGHTENED:
            score += 180.0 / (dist + 1.0)
        elif ghost.state in (GhostState.CHASE, GhostState.SCATTER):
            if dist <= 1:
                score -= 2500.0
            elif dist <= 4:
                score -= 400.0 / dist

    return score