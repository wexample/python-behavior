from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_behavior.const.node_types import (
    COMPOSITE_NODE_TYPES,
    NODE_SELECTOR,
    NODE_SEQUENCE,
    NODE_SUBTREE,
    SUBTREE_SETTING,
)

if TYPE_CHECKING:
    from wexample_behavior.classes.behavior_catalog import BehaviorCatalog
    from wexample_behavior.classes.behavior_decorator import BehaviorDecorator
    from wexample_behavior.classes.behavior_node import BehaviorNode
    from wexample_behavior.classes.behavior_tree import BehaviorTree


def behavior_leaves(tree: BehaviorTree, catalog: BehaviorCatalog) -> list[tuple[str, BehaviorNode | BehaviorDecorator]]:
    """Every leaf a tree may read, and every decorator — each a leaf type of the catalog —, by the id a trace
    gives it (a subtree's under its own): what reading the tree may ask of its application ahead."""
    found: list[tuple[str, BehaviorNode | BehaviorDecorator]] = []
    _leaves(tree.root, catalog, "", found)
    return found


def _leaves(node: BehaviorNode, catalog: BehaviorCatalog, prefix: str, found: list[tuple[str, BehaviorNode | BehaviorDecorator]]) -> None:
    for decorator in node.decorators:
        found.append((prefix + decorator.id, decorator))
    if node.type in COMPOSITE_NODE_TYPES:
        for child in node.children:
            _leaves(child, catalog, prefix, found)
    elif node.type == NODE_SUBTREE:
        _leaves(catalog.trees[node.settings[SUBTREE_SETTING]].root, catalog, f"{prefix}{node.id}/", found)
    else:
        found.append((prefix + node.id, node))


def behavior_sufficient_leaves(tree: BehaviorTree, catalog: BehaviorCatalog) -> list[tuple[str, BehaviorNode]]:
    """The leaves whose success alone makes the tree succeed, whatever the others answer: reached from the
    root through selectors — and sequences of one child — alone, nothing inverted and no decorator on the
    way. What an application may act on ahead, as soon as one of them would succeed."""
    found: list[tuple[str, BehaviorNode]] = []
    _sufficient(tree.root, catalog, "", found)
    return found


def _sufficient(node: BehaviorNode, catalog: BehaviorCatalog, prefix: str, found: list[tuple[str, BehaviorNode]]) -> None:
    if node.decorators or node.invert:
        return
    if node.type == NODE_SELECTOR or (node.type == NODE_SEQUENCE and len(node.children) == 1):
        for child in node.children:
            _sufficient(child, catalog, prefix, found)
    elif node.type == NODE_SUBTREE:
        _sufficient(catalog.trees[node.settings[SUBTREE_SETTING]].root, catalog, f"{prefix}{node.id}/", found)
    elif node.type != NODE_SEQUENCE:
        found.append((prefix + node.id, node))


def behavior_subtree_names(node: BehaviorNode) -> list[str]:
    """The names of the trees a node reads in place of a subtree, under it or itself — not through them."""
    if node.type == NODE_SUBTREE:
        return [node.settings[SUBTREE_SETTING]]
    return [name for child in node.children for name in behavior_subtree_names(child)]
