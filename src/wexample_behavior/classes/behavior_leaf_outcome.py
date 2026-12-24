from __future__ import annotations

from typing import Any

from wexample_helpers.classes.base_class import BaseClass
from wexample_helpers.classes.field import public_field
from wexample_helpers.decorator.base_class import base_class

from wexample_behavior.enums.behavior_status import BehaviorStatus


@base_class
class BehaviorLeafOutcome(BaseClass):
    """What a leaf answers: its status, what it read to answer so (`value` — a number, a word, an object),
    and, said in a few words, what decided it (`reason`). Only its status steers the tree; the rest is told
    to whoever reads its trace, or acts on its answer."""

    status: BehaviorStatus = public_field(description="Success, failure, or still running.")
    value: Any = public_field(default=None, description="What it read to answer so.")
    reason: str | None = public_field(default=None, description="What decided it, in a few words.")
