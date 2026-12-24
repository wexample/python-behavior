from __future__ import annotations

from typing import Any

from wexample_helpers.classes.base_class import BaseClass
from wexample_helpers.classes.field import public_field
from wexample_helpers.decorator.base_class import base_class

from wexample_behavior.enums.behavior_status import BehaviorStatus


@base_class
class BehaviorTraceStep(BaseClass):
    """A node or a decorator read, once its answer is known: its id — a subtree's under its own
    (`subtree_id/node_id`) —, its answer, and, for a leaf, what it read and what decided it. A node absent
    from a trace was not read."""

    id: str = public_field(description="The id of what was read, a subtree's nodes under the subtree's.")
    status: BehaviorStatus = public_field(description="Its answer, inverted already where it is inverted.")
    value: Any = public_field(default=None, description="For a leaf, what it read.")
    reason: str | None = public_field(default=None, description="For a leaf, what decided it.")

    def to_dict(self) -> dict[str, Any]:
        written: dict[str, Any] = {"id": self.id, "status": self.status.value}
        if self.value is not None:
            written["value"] = self.value
        if self.reason is not None:
            written["reason"] = self.reason
        return written
