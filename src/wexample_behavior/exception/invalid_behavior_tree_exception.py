from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from wexample_behavior.classes.behavior_issue import BehaviorIssue


class InvalidBehaviorTreeException(ValueError):
    """A tree refused (BehaviorTree.load), with what is wrong with it."""

    def __init__(self, issues: list[BehaviorIssue]) -> None:
        self.issues = issues
        super().__init__("; ".join(f"{issue.path or '/'}: {issue.message}" for issue in issues))
