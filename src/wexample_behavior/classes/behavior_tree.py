from __future__ import annotations

from typing import TYPE_CHECKING, Any

from wexample_helpers.classes.base_class import BaseClass
from wexample_helpers.classes.field import public_field
from wexample_helpers.decorator.base_class import base_class

from wexample_behavior.classes.behavior_node import BehaviorNode

if TYPE_CHECKING:
    from wexample_behavior.classes.behavior_catalog import BehaviorCatalog


@base_class
class BehaviorTree(BaseClass):
    """A tree of decision: its root, and every node under it. What it answers is its root's (an evaluator:
    StatelessBehaviorEvaluator); what its leaves are, its catalog says (BehaviorCatalog). Written as JSON —
    `{"root": {…}}` —, the same in every language reading it."""

    root: BehaviorNode = public_field(description="The node its answer is read from.")

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> BehaviorTree:
        """As written — checked first (BehaviorValidator): `load()` checks it on the way."""
        return cls(root=BehaviorNode.from_dict(data["root"]))

    @classmethod
    def load(cls, data: Any, catalog: BehaviorCatalog, name: str | None = None) -> BehaviorTree:
        """As written, checked against a catalog: refused with what is wrong with it
        (InvalidBehaviorTreeException). Its name, when it is one of the catalog's trees: a subtree of its
        own, through others or not, is a cycle."""
        from wexample_behavior.classes.behavior_validator import BehaviorValidator
        from wexample_behavior.exception.invalid_behavior_tree_exception import (
            InvalidBehaviorTreeException,
        )

        issues = BehaviorValidator(catalog=catalog).issues(data, name)
        if issues:
            raise InvalidBehaviorTreeException(issues)
        return cls.from_dict(data)

    def to_dict(self) -> dict[str, Any]:
        return {"root": self.root.to_dict()}
