from __future__ import annotations

from typing import Any

from wexample_helpers.classes.base_class import BaseClass
from wexample_helpers.classes.field import public_field
from wexample_helpers.decorator.base_class import base_class

from wexample_behavior.classes.behavior_decorator import BehaviorDecorator


@base_class
class BehaviorNode(BaseClass):
    """A node of a tree: a composite holding children read in their order (`sequence`, `selector`), a tree
    of the catalog read in its place (`subtree`), or a leaf — a type of the catalog, given its settings. Its
    decorators are read before it; its own answer inverted or not (`invert`), once read."""

    id: str = public_field(description="Its id, unique in its tree among the nodes and the decorators alike.")
    type: str = public_field(description="A composite's (NODE_SEQUENCE, NODE_SELECTOR), NODE_SUBTREE, or a leaf type of the catalog.")
    settings: dict[str, Any] = public_field(factory=dict, description="What its leaf type is told; a subtree, the name of its tree.")
    children: list[BehaviorNode] = public_field(factory=list, description="A composite's children, in the order they are read.")
    decorators: list[BehaviorDecorator] = public_field(factory=list, description="The conditions read before it, in their order.")
    invert: bool = public_field(default=False, description="Its answer inverted, once read — not its decorators'.")
    label: str | None = public_field(default=None, description="What a reader calls it, when not its type.")

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> BehaviorNode:
        """As a tree writes it — checked first (BehaviorValidator)."""
        return cls(
            id=data["id"],
            type=data["type"],
            settings=dict(data.get("settings") or {}),
            children=[cls.from_dict(child) for child in data.get("children") or []],
            decorators=[BehaviorDecorator.from_dict(decorator) for decorator in data.get("decorators") or []],
            invert=bool(data.get("invert", False)),
            label=data.get("label"),
        )

    def to_dict(self) -> dict[str, Any]:
        """As a tree writes it: what it holds beyond its defaults."""
        written: dict[str, Any] = {"id": self.id, "type": self.type}
        if self.label is not None:
            written["label"] = self.label
        if self.settings:
            written["settings"] = self.settings
        if self.invert:
            written["invert"] = True
        if self.decorators:
            written["decorators"] = [decorator.to_dict() for decorator in self.decorators]
        if self.children:
            written["children"] = [child.to_dict() for child in self.children]
        return written
