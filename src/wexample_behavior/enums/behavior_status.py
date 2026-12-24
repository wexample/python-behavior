from __future__ import annotations

from enum import Enum


class BehaviorStatus(str, Enum):
    """What a node answers: done and true (`success`), done and false (`failure`), or not done yet
    (`running`) — a task that lasts, which an evaluator with memory resumes where it left it. An evaluator
    without memory (StatelessBehaviorEvaluator) makes none of its own: it passes on a leaf's."""

    SUCCESS = "success"
    FAILURE = "failure"
    RUNNING = "running"

    def inverted(self) -> BehaviorStatus:
        """Success and failure swapped; what is still running stays so."""
        if self is BehaviorStatus.SUCCESS:
            return BehaviorStatus.FAILURE
        if self is BehaviorStatus.FAILURE:
            return BehaviorStatus.SUCCESS
        return self
