"""A tree as written and read again, refused with its issues, asked which leaves it reads and which settle it
alone, and read twice alike."""

from __future__ import annotations

import pytest
from leaves import catalog

from wexample_behavior.classes.behavior_tree import BehaviorTree
from wexample_behavior.classes.stateless_behavior_evaluator import (
    StatelessBehaviorEvaluator,
)
from wexample_behavior.enums.behavior_status import BehaviorStatus
from wexample_behavior.exception.invalid_behavior_tree_exception import (
    InvalidBehaviorTreeException,
)
from wexample_behavior.helper.behavior_tree import (
    behavior_leaves,
    behavior_subtree_names,
    behavior_sufficient_leaves,
)

WRITTEN = {"root": {"id": "r", "type": "selector", "label": "Any way in", "children": [
    {"id": "a", "type": "fixed", "settings": {"status": "success"}, "decorators": [{"id": "d", "type": "read", "settings": {"key": "exposure", "at_least": 0.15}, "invert": True}]},
    {"id": "s", "type": "subtree", "settings": {"tree": "guards"}},
    {"id": "q", "type": "sequence", "invert": True, "children": [{"id": "b", "type": "fixed", "settings": {"status": "failure"}}]},
]}}


def test_a_tree_is_written_again_as_it_was_read() -> None:
    assert BehaviorTree.load(WRITTEN, catalog()).to_dict() == WRITTEN


def test_a_tree_refused_says_every_issue() -> None:
    with pytest.raises(InvalidBehaviorTreeException) as refused:
        BehaviorTree.load({"root": {"id": "r", "type": "sequence", "children": [{"id": "a", "type": "nope"}, {"id": "a", "type": "fixed", "settings": {"status": "maybe"}}]}}, catalog())

    assert [issue.code for issue in refused.value.issues] == ["node_type_unknown", "node_id_duplicate", "settings_invalid"]
    assert "/root/children/0" in str(refused.value)


def test_every_leaf_and_decorator_it_may_read_is_listed() -> None:
    tree = BehaviorTree.load(WRITTEN, catalog())

    assert [(leaf_id, leaf.type) for leaf_id, leaf in behavior_leaves(tree, catalog())] == [
        ("d", "read"), ("a", "fixed"), ("s/open", "fixed"), ("s/calm", "fixed"), ("b", "fixed"),
    ]
    assert behavior_subtree_names(tree.root) == ["guards"]


@pytest.mark.parametrize(
    ("root", "sufficient"),
    [
        ({"id": "a", "type": "fixed", "settings": {"status": "success"}}, ["a"]),
        ({"id": "p", "type": "selector", "children": [
            {"id": "a", "type": "fixed", "settings": {"status": "success"}},
            {"id": "q", "type": "selector", "children": [{"id": "b", "type": "fixed", "settings": {"status": "success"}}]},
            {"id": "s", "type": "sequence", "children": [{"id": "c", "type": "fixed", "settings": {"status": "success"}}]},
        ]}, ["a", "b", "c"]),
        # Each one of a sequence needs the others; inverted or guarded, a leaf succeeding settles nothing.
        ({"id": "s", "type": "sequence", "children": [
            {"id": "a", "type": "fixed", "settings": {"status": "success"}},
            {"id": "b", "type": "fixed", "settings": {"status": "success"}},
        ]}, []),
        ({"id": "p", "type": "selector", "children": [
            {"id": "a", "type": "fixed", "settings": {"status": "success"}, "invert": True},
            {"id": "b", "type": "fixed", "settings": {"status": "success"}, "decorators": [{"id": "d", "type": "fixed", "settings": {"status": "success"}}]},
            {"id": "c", "type": "fixed", "settings": {"status": "success"}},
        ]}, ["c"]),
        ({"id": "u", "type": "subtree", "settings": {"tree": "loop_a"}}, ["u/x"]),
    ],
)
def test_the_leaves_settling_a_tree_alone_are_found(root: dict, sufficient: list[str]) -> None:
    tree = BehaviorTree.load({"root": root}, catalog())

    assert [leaf_id for leaf_id, _ in behavior_sufficient_leaves(tree, catalog())] == sufficient


def test_a_tree_read_twice_answers_twice_the_same() -> None:
    tree = BehaviorTree.load(WRITTEN, catalog())
    evaluator = StatelessBehaviorEvaluator(catalog=catalog())

    first = evaluator.evaluate(tree, {"exposure": 0.1}, trace=True)
    second = evaluator.evaluate(tree, {"exposure": 0.1}, trace=True)

    assert (first.status, first.decided_by, [step.to_dict() for step in first.trace]) == (second.status, second.decided_by, [step.to_dict() for step in second.trace])
    assert first.status is BehaviorStatus.SUCCESS


def test_a_trace_is_kept_only_when_asked_for() -> None:
    tree = BehaviorTree.load(WRITTEN, catalog())

    assert StatelessBehaviorEvaluator(catalog=catalog()).evaluate(tree, {"exposure": 0.1}).trace == []


def test_running_stays_running_inverted() -> None:
    assert BehaviorStatus.RUNNING.inverted() is BehaviorStatus.RUNNING
    assert BehaviorStatus.SUCCESS.inverted() is BehaviorStatus.FAILURE
