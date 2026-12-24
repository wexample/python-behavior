from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_helpers.classes.base_class import BaseClass
from wexample_helpers.classes.field import public_field
from wexample_helpers.decorator.base_class import base_class

if TYPE_CHECKING:
    from wexample_behavior.classes.behavior_leaf_outcome import BehaviorLeafOutcome
    from wexample_behavior.classes.behavior_trace_step import BehaviorTraceStep
    from wexample_behavior.enums.behavior_status import BehaviorStatus


@base_class
class BehaviorResult(BaseClass):
    """What a tree answered, and why: its root's status; the leaf or the decorator that settled it
    (`decided_by`) — the one that won a selector, the last one a sequence needed, or the one that cut —
    with what it answered (`outcome`, none for a composite holding no child); and, when asked for, every
    node read on the way (`trace`), in the order their answers were known."""

    status: BehaviorStatus = public_field(description="The tree's answer.")
    decided_by: str = public_field(description="The id of the leaf or decorator that settled it, a subtree's under its own.")
    outcome: BehaviorLeafOutcome | None = public_field(default=None, description="What that one answered.")
    trace: list[BehaviorTraceStep] = public_field(factory=list, description="The nodes read, when asked for.")
