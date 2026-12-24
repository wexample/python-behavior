from __future__ import annotations

from typing import TYPE_CHECKING, Any

from wexample_helpers.classes.abstract_method import abstract_method

if TYPE_CHECKING:
    from wexample_behavior.classes.behavior_leaf_outcome import BehaviorLeafOutcome


class AbstractBehaviorLeafType:
    """A kind of leaf, as an application defines it: what it answers at a reading, given its settings and
    what the application hands its tree (`context` — read only, by an evaluator without memory). The same
    type serves as a decorator. Its name is the one its catalog lists it under (BehaviorCatalog.leaves)."""

    @abstract_method
    def evaluate(self, settings: dict[str, Any], context: Any, node_id: str) -> BehaviorLeafOutcome:
        """Its answer now. `node_id`: the node it is read for — what a leaf drawing at random tells its draws
        apart by —, a subtree's nodes named under it (`subtree_id/node_id`)."""

    def settings_issues(self, settings: dict[str, Any]) -> list[str]:
        """What is wrong with these settings, a sentence each: a tree holding them is refused. None by default."""
        return []
