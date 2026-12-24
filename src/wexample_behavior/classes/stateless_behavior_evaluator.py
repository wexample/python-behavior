from __future__ import annotations

from typing import TYPE_CHECKING, Any

from wexample_helpers.classes.base_class import BaseClass
from wexample_helpers.classes.field import public_field
from wexample_helpers.decorator.base_class import base_class

from wexample_behavior.classes.behavior_result import BehaviorResult
from wexample_behavior.classes.behavior_trace_step import BehaviorTraceStep
from wexample_behavior.const.node_types import (
    NODE_SELECTOR,
    NODE_SEQUENCE,
    NODE_SUBTREE,
    SUBTREE_SETTING,
)
from wexample_behavior.enums.behavior_status import BehaviorStatus

if TYPE_CHECKING:
    from wexample_behavior.classes.behavior_catalog import BehaviorCatalog
    from wexample_behavior.classes.behavior_leaf_outcome import BehaviorLeafOutcome
    from wexample_behavior.classes.behavior_node import BehaviorNode
    from wexample_behavior.classes.behavior_tree import BehaviorTree


@base_class
class StatelessBehaviorEvaluator(BaseClass):
    """A tree read whole at each reading, from its root, keeping nothing from one reading to the next: the
    same tree and the same context answer the same, whenever and however often they are read — what makes
    a decision replayable. A leaf still running is passed on as it is, never resumed: resuming is an
    evaluator with memory's, which may stand beside this one.

    A node's decorators are read first, in their order: the first not succeeding answers for the node, left
    unread — its inversion, which is its own answer's, not applied. A sequence reads its children until one
    does not succeed, a selector until one does not fail; that one answers for it, else the last read."""

    catalog: BehaviorCatalog = public_field(description="The leaf types and the named trees the trees read use.")

    def evaluate(self, tree: BehaviorTree, context: Any, trace: bool = False) -> BehaviorResult:
        """The tree's answer in that context — handed to its leaves as it is —, and, asked for (`trace`),
        every node read on the way."""
        steps: list[BehaviorTraceStep] | None = [] if trace else None
        status, decided_by, outcome = self._node(tree.root, context, "", steps)
        return BehaviorResult(status=status, decided_by=decided_by, outcome=outcome, trace=steps or [])

    def _node(
        self, node: BehaviorNode, context: Any, prefix: str, steps: list[BehaviorTraceStep] | None
    ) -> tuple[BehaviorStatus, str, BehaviorLeafOutcome | None]:
        for decorator in node.decorators:
            decorator_id = prefix + decorator.id
            outcome = self.catalog.leaves[decorator.type].evaluate(decorator.settings, context, decorator_id)
            status = outcome.status.inverted() if decorator.invert else outcome.status
            if steps is not None:
                steps.append(BehaviorTraceStep(id=decorator_id, status=status, value=outcome.value, reason=outcome.reason))
            if status is not BehaviorStatus.SUCCESS:
                return status, decorator_id, outcome
        node_id = prefix + node.id
        leaf = False
        if node.type == NODE_SEQUENCE or node.type == NODE_SELECTOR:
            # The answer that reads on: a success in a sequence, a failure in a selector — what a composite
            # holding no child answers.
            going_on = BehaviorStatus.SUCCESS if node.type == NODE_SEQUENCE else BehaviorStatus.FAILURE
            status, decided_by, outcome = going_on, node_id, None
            for child in node.children:
                status, decided_by, outcome = self._node(child, context, prefix, steps)
                if status is not going_on:
                    break
        elif node.type == NODE_SUBTREE:
            status, decided_by, outcome = self._node(self.catalog.trees[node.settings[SUBTREE_SETTING]].root, context, f"{node_id}/", steps)
        else:
            leaf = True
            outcome = self.catalog.leaves[node.type].evaluate(node.settings, context, node_id)
            status, decided_by = outcome.status, node_id
        if node.invert:
            status = status.inverted()
        if steps is not None:
            # A leaf's step tells what it read; a composite's, a subtree's, only how it answered.
            steps.append(BehaviorTraceStep(id=node_id, status=status, value=outcome.value, reason=outcome.reason) if leaf else BehaviorTraceStep(id=node_id, status=status))
        return status, decided_by, outcome
