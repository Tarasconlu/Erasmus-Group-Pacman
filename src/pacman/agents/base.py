from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pacman.model.game_state import GameState


class PacManController(ABC):
    """Interface for any Pac-Man controller (manual or AI)."""

    name: str = "Controller"

    @abstractmethod
    def get_action(self, state: GameState) -> str:
        """Choose an action ('UP', 'LEFT', 'DOWN', 'RIGHT', or 'STOP') for Pac-Man."""


class SearchAgent(PacManController, ABC):
    """Base class for autonomous search-based Pac-Man agents."""

    def __init__(self, depth: int = 2) -> None:
        self.depth: int = max(1, int(depth))
        self.last_expanded: int = 0
        self.last_decision_time_ms: float = 0.0
        self.last_evaluation: float = 0.0

    def reset_stats(self) -> None:
        """Reset per-decision telemetry counters."""
        self.last_expanded = 0
        self.last_decision_time_ms = 0.0
        self.last_evaluation = 0.0