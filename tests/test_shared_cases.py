"""The cases every implementation plays (fixtures/behavior_cases.json): the same issues for the same trees,
the same answers and traces for the same trees and contexts."""

from __future__ import annotations

from typing import Any

import pytest
from leaves import CASES, catalog

from wexample_behavior.classes.behavior_tree import BehaviorTree
from wexample_behavior.classes.behavior_validator import BehaviorValidator
from wexample_behavior.classes.stateless_behavior_evaluator import (
    StatelessBehaviorEvaluator,
)


@pytest.mark.parametrize("case", CASES["validation"], ids=[case["name"] for case in CASES["validation"]])
def test_a_tree_is_refused_for_what_is_wrong_with_it(case: dict[str, Any]) -> None:
    issues = BehaviorValidator(catalog=catalog()).issues(case["tree"], case.get("as"))

    assert [{"code": issue.code, "path": issue.path} for issue in issues] == case["issues"]
    assert all(issue.message for issue in issues)


@pytest.mark.parametrize("case", CASES["evaluation"], ids=[case["name"] for case in CASES["evaluation"]])
def test_a_tree_answers_the_same_with_its_trace(case: dict[str, Any]) -> None:
    cases_catalog = catalog()
    tree = BehaviorTree.load(case["tree"], cases_catalog)
    result = StatelessBehaviorEvaluator(catalog=cases_catalog).evaluate(tree, case.get("context", {}), trace=True)

    assert result.status.value == case["status"]
    assert result.decided_by == case["decided_by"]
    assert [[step.id, step.status.value] for step in result.trace] == case["trace"]
    values = {step.id: step.value for step in result.trace}
    for node_id, value in case.get("values", {}).items():
        assert values[node_id] == value
    if "reason" in case:
        assert result.outcome is not None and result.outcome.reason == case["reason"]
