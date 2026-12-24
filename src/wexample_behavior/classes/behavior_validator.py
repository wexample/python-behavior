from __future__ import annotations

from typing import TYPE_CHECKING, Any

from wexample_helpers.classes.base_class import BaseClass
from wexample_helpers.classes.field import public_field
from wexample_helpers.decorator.base_class import base_class

from wexample_behavior.classes.behavior_issue import BehaviorIssue
from wexample_behavior.const.issue_codes import (
    ISSUE_CHILDREN_NOT_ALLOWED,
    ISSUE_CHILDREN_NOT_LIST,
    ISSUE_COMPOSITE_EMPTY,
    ISSUE_DECORATORS_NOT_LIST,
    ISSUE_INVERT_NOT_BOOLEAN,
    ISSUE_KEY_UNKNOWN,
    ISSUE_LABEL_NOT_STRING,
    ISSUE_NODE_ID_DUPLICATE,
    ISSUE_NODE_ID_MISSING,
    ISSUE_NODE_NOT_OBJECT,
    ISSUE_NODE_TYPE_MISSING,
    ISSUE_NODE_TYPE_UNKNOWN,
    ISSUE_ROOT_MISSING,
    ISSUE_SETTINGS_INVALID,
    ISSUE_SETTINGS_NOT_OBJECT,
    ISSUE_SUBTREE_CYCLE,
    ISSUE_SUBTREE_UNKNOWN,
    ISSUE_TREE_NOT_OBJECT,
)
from wexample_behavior.const.node_types import (
    COMPOSITE_NODE_TYPES,
    NODE_SUBTREE,
    SUBTREE_SETTING,
)
from wexample_behavior.helper.behavior_tree import behavior_subtree_names

if TYPE_CHECKING:
    from wexample_behavior.classes.behavior_catalog import BehaviorCatalog

# What a tree, a node and a decorator may hold: anything else is a mistake to say, not a key to drop.
TREE_KEYS = ("root",)
NODE_KEYS = ("id", "type", "label", "settings", "children", "decorators", "invert")
DECORATOR_KEYS = ("id", "type", "label", "settings", "invert")


@base_class
class BehaviorValidator(BaseClass):
    """Whether a tree, as written, may be read with a catalog: every issue found at once, each with where it
    stands — a tree is refused on any. Its rules, and their codes, are the same in every language a tree is
    checked in: the cases every one of them plays are shared."""

    catalog: BehaviorCatalog = public_field(description="The leaf types and the named trees a tree may use.")

    @staticmethod
    def _keys(data: dict[str, Any], allowed: tuple[str, ...], path: str, issues: list[BehaviorIssue]) -> None:
        for key in data:
            if key not in allowed:
                issues.append(BehaviorIssue(code=ISSUE_KEY_UNKNOWN, path=f"{path}/{key}", message=f"Nothing is read from « {key} »."))

    def issues(self, data: Any, name: str | None = None) -> list[BehaviorIssue]:
        """Everything wrong with that tree, nothing for one that may be read. Its name, when it is kept among
        the catalog's trees: a subtree reaching it again, through others or not, is a cycle."""
        if not isinstance(data, dict):
            return [BehaviorIssue(code=ISSUE_TREE_NOT_OBJECT, path="", message="A tree is an object holding its root.")]
        issues: list[BehaviorIssue] = []
        self._keys(data, TREE_KEYS, "", issues)
        if not isinstance(data.get("root"), dict):
            issues.append(BehaviorIssue(code=ISSUE_ROOT_MISSING, path="/root", message="A tree holds its root, a node."))
            return issues
        self._node(data["root"], "/root", set(), name, issues)
        return issues

    def _common(self, node: dict[str, Any], path: str, ids: set[str], issues: list[BehaviorIssue]) -> None:
        """What a node and a decorator hold alike: an id of their own, a type, maybe a label, settings and an inversion."""
        node_id = node.get("id")
        if not isinstance(node_id, str) or not node_id:
            issues.append(BehaviorIssue(code=ISSUE_NODE_ID_MISSING, path=path, message="Every node has an id."))
        elif node_id in ids:
            issues.append(BehaviorIssue(code=ISSUE_NODE_ID_DUPLICATE, path=path, message=f"The id « {node_id} » is another node's."))
        else:
            ids.add(node_id)
        kind = node.get("type")
        if not isinstance(kind, str) or not kind:
            issues.append(BehaviorIssue(code=ISSUE_NODE_TYPE_MISSING, path=path, message="Every node has a type."))
        if "label" in node and not isinstance(node["label"], str):
            issues.append(BehaviorIssue(code=ISSUE_LABEL_NOT_STRING, path=f"{path}/label", message="A label is a text."))
        if "invert" in node and not isinstance(node["invert"], bool):
            issues.append(BehaviorIssue(code=ISSUE_INVERT_NOT_BOOLEAN, path=f"{path}/invert", message="An inversion is true or false."))
        if "settings" in node and not isinstance(node["settings"], dict):
            issues.append(BehaviorIssue(code=ISSUE_SETTINGS_NOT_OBJECT, path=f"{path}/settings", message="Settings are an object."))

    def _decorator(self, decorator: Any, path: str, ids: set[str], issues: list[BehaviorIssue]) -> None:
        if not isinstance(decorator, dict):
            issues.append(BehaviorIssue(code=ISSUE_NODE_NOT_OBJECT, path=path, message="A decorator is an object."))
            return
        self._keys(decorator, DECORATOR_KEYS, path, issues)
        self._common(decorator, path, ids, issues)
        kind = decorator.get("type")
        if not isinstance(kind, str) or not kind:
            return
        if kind in self.catalog.leaves:
            self._settings(kind, decorator, path, issues)
        else:
            issues.append(BehaviorIssue(code=ISSUE_NODE_TYPE_UNKNOWN, path=path, message=f"No leaf type « {kind} » to decorate with."))

    def _node(self, node: Any, path: str, ids: set[str], name: str | None, issues: list[BehaviorIssue]) -> None:
        if not isinstance(node, dict):
            issues.append(BehaviorIssue(code=ISSUE_NODE_NOT_OBJECT, path=path, message="A node is an object."))
            return
        self._keys(node, NODE_KEYS, path, issues)
        self._common(node, path, ids, issues)
        decorators = node.get("decorators", [])
        if not isinstance(decorators, list):
            issues.append(BehaviorIssue(code=ISSUE_DECORATORS_NOT_LIST, path=f"{path}/decorators", message="A node's decorators are a list."))
        else:
            for index, decorator in enumerate(decorators):
                self._decorator(decorator, f"{path}/decorators/{index}", ids, issues)
        children = node.get("children", [])
        if not isinstance(children, list):
            issues.append(BehaviorIssue(code=ISSUE_CHILDREN_NOT_LIST, path=f"{path}/children", message="A node's children are a list."))
            children = []
        kind = node.get("type")
        if not isinstance(kind, str) or not kind:
            return
        if kind in COMPOSITE_NODE_TYPES:
            if not children:
                issues.append(BehaviorIssue(code=ISSUE_COMPOSITE_EMPTY, path=path, message=f"A {kind} holds one child at least."))
            for index, child in enumerate(children):
                self._node(child, f"{path}/children/{index}", ids, name, issues)
            return
        if children:
            issues.append(BehaviorIssue(code=ISSUE_CHILDREN_NOT_ALLOWED, path=f"{path}/children", message="Only a sequence or a selector holds children."))
        if kind == NODE_SUBTREE:
            self._subtree(node, path, name, issues)
        elif kind in self.catalog.leaves:
            self._settings(kind, node, path, issues)
        else:
            issues.append(BehaviorIssue(code=ISSUE_NODE_TYPE_UNKNOWN, path=path, message=f"No node type « {kind} »."))

    def _reaches(self, tree: str, name: str, seen: set[str]) -> bool:
        """Whether that tree is that name, or reads it through its subtrees."""
        if tree == name:
            return True
        seen.add(tree)
        return any(inner not in seen and self._reaches(inner, name, seen) for inner in behavior_subtree_names(self.catalog.trees[tree].root))

    def _settings(self, kind: str, node: dict[str, Any], path: str, issues: list[BehaviorIssue]) -> None:
        settings = node.get("settings", {})
        if not isinstance(settings, dict):
            return
        for message in self.catalog.leaves[kind].settings_issues(settings):
            issues.append(BehaviorIssue(code=ISSUE_SETTINGS_INVALID, path=f"{path}/settings", message=message))

    def _subtree(self, node: dict[str, Any], path: str, name: str | None, issues: list[BehaviorIssue]) -> None:
        settings = node.get("settings", {})
        tree = settings.get(SUBTREE_SETTING) if isinstance(settings, dict) else None
        where = f"{path}/settings/{SUBTREE_SETTING}"
        if not isinstance(tree, str) or tree not in self.catalog.trees:
            issues.append(BehaviorIssue(code=ISSUE_SUBTREE_UNKNOWN, path=where, message=f"No tree « {tree} » to read in its place."))
        elif name is not None and self._reaches(tree, name, set()):
            issues.append(BehaviorIssue(code=ISSUE_SUBTREE_CYCLE, path=where, message=f"The tree « {tree} » leads back to « {name} »."))
