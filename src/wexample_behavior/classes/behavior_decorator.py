from __future__ import annotations

from typing import Any

from wexample_helpers.classes.base_class import BaseClass
from wexample_helpers.classes.field import public_field
from wexample_helpers.decorator.base_class import base_class


@base_class
class BehaviorDecorator(BaseClass):
    """A condition set on a node and read before it: a leaf of the catalog, its answer inverted or not. The
    node is read only once each of its decorators succeeds; the first that does not answers for it — what
    cut it, the node left unread."""

    id: str = public_field(description="Its id, unique in its tree among the nodes and the decorators alike.")
    type: str = public_field(description="The leaf type of the catalog it reads (BehaviorCatalog.leaves).")
    settings: dict[str, Any] = public_field(factory=dict, description="What its leaf type is told.")
    invert: bool = public_field(default=False, description="Its answer inverted: a success when its leaf fails.")
    label: str | None = public_field(default=None, description="What a reader calls it, when not its type.")

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> BehaviorDecorator:
        """As a tree writes it — checked first (BehaviorValidator)."""
        return cls(
            id=data["id"],
            type=data["type"],
            settings=dict(data.get("settings") or {}),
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
        return written
