from __future__ import annotations

import time
from typing import TYPE_CHECKING

from pacman.agents.base import SearchAgent
from pacman.agents.evaluation import evaluate_state
from pacman.model.ghost import GhostState

if TYPE_CHECKING:
    from pacman.model.game_state import GameState


class MinimaxAgent(SearchAgent):
    """Adversarial Minimax agent (Pac-Man = MAX, active sensed ghosts = MIN)."""

    name = "Minimax"

    def get_action(self, state: GameState) -> str:
        t0 = time.perf_counter()
        self._reset_decision_telemetry()
        self._prepare_anti_pingpong(state)

        legal = state.legal_actions(0)
        if not legal:
            self.last_evaluation = evaluate_state(state)
            self.last_decision_time_ms = (time.perf_counter() - t0) * 1000.0
            return "STOP"

        active_ghost_ids = [
            g.ghost_id
            for g in getattr(state, "ghosts", [])
            if g.state not in (GhostState.IN_HOUSE, GhostState.EATEN)
        ]

        best_action = legal[0]
        best_val = float("-inf")

        for action in legal:
            adj = self._root_action_adjustment(state, action)
            nxt = state.successor(0, action)
            self.last_expanded += 1
            if active_ghost_ids:
                raw_val = self._min_value(nxt, depth=self.depth, ghost_idx=0, ghost_ids=active_ghost_ids)
            else:
                raw_val = self._max_value(nxt, depth=self.depth - 1, ghost_ids=active_ghost_ids)

            val = raw_val + adj
            if val > best_val:
                best_val = val
                best_action = action

        self._record_decision(state)
        self.last_evaluation = best_val
        self.last_decision_time_ms = (time.perf_counter() - t0) * 1000.0
        return best_action

    def _is_terminal(self, state: GameState, depth: int) -> bool:
        return depth <= 0 or getattr(state, "is_won", False) or getattr(state, "is_lost", False)

    def _max_value(self, state: GameState, depth: int, ghost_ids: list[int]) -> float:
        if self._is_terminal(state, depth):
            return evaluate_state(state)

        legal = state.legal_actions(0)
        if not legal:
            return evaluate_state(state)

        val = float("-inf")
        for action in legal:
            nxt = state.successor(0, action)
            self.last_expanded += 1
            if ghost_ids:
                score = self._min_value(nxt, depth=depth, ghost_idx=0, ghost_ids=ghost_ids)
            else:
                score = self._max_value(nxt, depth=depth - 1, ghost_ids=ghost_ids)
            if score > val:
                val = score
        return val

    def _min_value(
        self,
        state: GameState,
        depth: int,
        ghost_idx: int,
        ghost_ids: list[int],
    ) -> float:
        if getattr(state, "is_won", False) or getattr(state, "is_lost", False):
            return evaluate_state(state)

        gid = ghost_ids[ghost_idx]
        legal = state.legal_actions(gid)
        if not legal:
            legal = ["STOP"]

        val = float("inf")
        next_ghost_idx = ghost_idx + 1
        for action in legal:
            nxt = state.successor(gid, action)
            self.last_expanded += 1
            if next_ghost_idx < len(ghost_ids):
                score = self._min_value(nxt, depth=depth, ghost_idx=next_ghost_idx, ghost_ids=ghost_ids)
            else:
                score = self._max_value(nxt, depth=depth - 1, ghost_ids=ghost_ids)
            if score < val:
                val = score
        return val