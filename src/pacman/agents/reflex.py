from __future__ import annotations

import time
from typing import TYPE_CHECKING

from pacman.agents.base import PacManController
from pacman.agents.evaluation import evaluate_state

if TYPE_CHECKING:
    from pacman.model.game_state import GameState


class ReflexAgent(PacManController):
    """One-step lookahead agent that picks the highest-evaluating legal move."""

    name = "Reflex"

    def __init__(self) -> None:
        self.last_expanded: int = 0
        self.last_decision_time_ms: float = 0.0
        self.last_evaluation: float = 0.0

    def reset_stats(self) -> None:
        """Reset per-decision telemetry counters."""
        self.last_expanded = 0
        self.last_decision_time_ms = 0.0
        self.last_evaluation = 0.0

    def get_action(self, state: GameState) -> str:
        t0 = time.perf_counter()
        legal = state.legal_actions(0)
        if not legal:
            self.last_expanded = 0
            self.last_decision_time_ms = (time.perf_counter() - t0) * 1000.0
            self.last_evaluation = evaluate_state(state)
            return "STOP"

        best_action = legal[0]
        best_val = float("-inf")
        expanded = 0

        for action in legal:
            nxt = state.successor(0, action)
            expanded += 1
            val = evaluate_state(nxt)
            if val > best_val:
                best_val = val
                best_action = action

        self.last_expanded = expanded
        self.last_decision_time_ms = (time.perf_counter() - t0) * 1000.0
        self.last_evaluation = best_val
        return best_action