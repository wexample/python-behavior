from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_helpers.classes.base_class import BaseClass
from wexample_helpers.classes.field import public_field
from wexample_helpers.decorator.base_class import base_class

if TYPE_CHECKING:
    from wexample_behavior.classes.abstract_behavior_leaf_type import (
        AbstractBehaviorLeafType,
    )
    from wexample_behavior.classes.behavior_tree import BehaviorTree


@base_class
class BehaviorCatalog(BaseClass):
    """What an application's trees may be made of beyond the composites: its leaf types, by name, and its
    named trees — each one a subtree may stand for."""

    leaves: dict[str, AbstractBehaviorLeafType] = public_field(factory=dict, description="The leaf types, by the name a node calls them by.")
    trees: dict[str, BehaviorTree] = public_field(factory=dict, description="The named trees, each checked when it was kept.")
