"""The leaf types the shared cases are written with (fixtures/behavior_cases.json, `leaves`), and the catalog
holding them with the cases' named trees."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from wexample_behavior.classes.abstract_behavior_leaf_type import (
    AbstractBehaviorLeafType,
)
from wexample_behavior.classes.behavior_catalog import BehaviorCatalog
from wexample_behavior.classes.behavior_leaf_outcome import BehaviorLeafOutcome
from wexample_behavior.classes.behavior_tree import BehaviorTree
from wexample_behavior.enums.behavior_status import BehaviorStatus

CASES = json.loads((Path(__file__).parent / "fixtures" / "behavior_cases.json").read_text())


class FixedLeafType(AbstractBehaviorLeafType):
    """Answers what its settings say."""

    def evaluate(self, settings: dict[str, Any], context: Any, node_id: str) -> BehaviorLeafOutcome:
        return BehaviorLeafOutcome(status=BehaviorStatus(settings["status"]), value=settings.get("value"), reason=settings.get("reason"))

    def settings_issues(self, settings: dict[str, Any]) -> list[str]:
        return [] if settings.get("status") in ("success", "failure", "running") else ["Its status is success, failure or running."]


class ReadLeafType(AbstractBehaviorLeafType):
    """Succeeds when the context's number under `key` is `at_least` or more."""

    def evaluate(self, settings: dict[str, Any], context: Any, node_id: str) -> BehaviorLeafOutcome:
        value = context[settings["key"]]
        return BehaviorLeafOutcome(status=BehaviorStatus.SUCCESS if value >= settings["at_least"] else BehaviorStatus.FAILURE, value=value)

    def settings_issues(self, settings: dict[str, Any]) -> list[str]:
        issues = []
        if not isinstance(settings.get("key"), str):
            issues.append("Its key is a text.")
        if not isinstance(settings.get("at_least"), (int, float)) or isinstance(settings.get("at_least"), bool):
            issues.append("Its bound is a number.")
        return issues


def catalog() -> BehaviorCatalog:
    return BehaviorCatalog(
        leaves={"fixed": FixedLeafType(), "read": ReadLeafType()},
        trees={name: BehaviorTree.from_dict(tree) for name, tree in CASES["trees"].items()},
    )
