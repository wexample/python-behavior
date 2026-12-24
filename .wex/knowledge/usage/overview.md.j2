## What it is

Trees of decision in the manner of Unreal Engine's behavior trees: conditions placed in a tree, read from its root, each one letting the next be read or cutting there. The shape of Unreal's, not its engine: a tree here is read whole at each reading, keeping nothing from one to the next (`StatelessBehaviorEvaluator`) — the same tree and the same context always answer the same, which is what makes a decision replayable. An evaluator resuming a tree where it was left — tasks that last, a memory written — may stand beside it later; nothing here closes the door to it.

The package knows no leaf: an application gives its own, with what its trees read (`context`).

## The pieces

| Piece | What it is |
|---|---|
| `BehaviorTree`, `BehaviorNode`, `BehaviorDecorator` | A tree as read, from its JSON and back (`from_dict`, `to_dict`, `load`) |
| `BehaviorCatalog` | What an application's trees are made of: its leaf types by name, its named trees |
| `AbstractBehaviorLeafType`, `BehaviorLeafOutcome` | A kind of leaf, and what it answers |
| `BehaviorValidator`, `BehaviorIssue` | Whether a tree may be read, every issue at once, each with its code and where it stands |
| `StatelessBehaviorEvaluator`, `BehaviorResult`, `BehaviorTraceStep` | A tree read, its answer, what settled it, and every node read on the way |
| `BehaviorStatus` | `success`, `failure`, `running` |
| `behavior_leaves`, `behavior_sufficient_leaves` | What a tree may read, and which of its leaves settle it alone |

## A tree, as written

```json
{"root": {"id": "entry", "type": "sequence", "children": [
  {"id": "exposure", "type": "read", "label": "Exposure under 0.15", "settings": {"key": "exposure", "at_least": 0.15}, "invert": true},
  {"id": "signal", "type": "selector", "children": [
    {"id": "rsi", "type": "rsi_low", "settings": {"level": 30}},
    {"id": "breakout", "type": "breakout", "decorators": [{"id": "hours", "type": "market_open"}]}
  ]}
]}}
```

A node has an id of its own in its tree — its decorators' too —, a type, maybe a label, settings, children for a composite, decorators, an inversion. Nothing else is read: an unknown key is refused, not dropped.

| Type | What it answers |
|---|---|
| `sequence` | Its children in order, as long as each succeeds: a success once they all have, otherwise the answer of the one that did not — the one that cut |
| `selector` | Its children in order, as long as each fails: a failure once they all have, otherwise the answer of the one that did not — the one that won |
| `subtree` | The tree of the catalog named by `settings.tree`, read in its place: a condition written once, used anywhere |
| any other | A leaf type of the catalog, given its settings |

A decorator is a leaf type set on a node and read before it: the node is read only once each of its decorators succeeds, the first that does not answering for it. `invert` swaps a node's or a decorator's success and failure; a node's inversion is its own answer's, not its decorators'.

## What it answers, and why

`StatelessBehaviorEvaluator(catalog=…).evaluate(tree, context, trace=True)` gives a `BehaviorResult`:

- `status`: the root's;
- `decided_by`: the leaf or decorator that settled it — the one that won a selector, the last one a sequence needed, or the one that cut —, with what it answered (`outcome`: its status, the value it read, its reason);
- `trace`: when asked for, every node read, in the order their answers were known — a subtree's nodes named under it (`use/open`). A node absent from it was not read.

What an application needs to know of a failure — which condition cut, and on what value — is there, never written case by case.

## Leaves

```python
class ExposureUnder(AbstractBehaviorLeafType):
    def evaluate(self, settings, context, node_id):
        value = context.exposure()
        return BehaviorLeafOutcome(status=BehaviorStatus.SUCCESS if value < settings["cap"] else BehaviorStatus.FAILURE, value=value)

    def settings_issues(self, settings):
        return [] if isinstance(settings.get("cap"), (int, float)) else ["Its cap is a number."]
```

A leaf answers a status — a condition met or not —; what it read goes in `value`, to be read in the trace, never to steer the tree. `node_id` tells the node it is read for apart: a leaf drawing at random keeps its draws by it.

## Checking a tree

`BehaviorValidator(catalog=…).issues(data, name)` says everything wrong with a tree as written, each issue with its code (`ISSUE_*`) and a JSON pointer to what is at fault (`/root/children/0/settings`). A tree kept among the catalog's under a name is checked with it: a subtree leading back to it, through others or not, is a cycle. `BehaviorTree.load()` refuses a tree with issues (`InvalidBehaviorTreeException`).

## Shared cases

`tests/fixtures/behavior_cases.json` holds the trees every implementation plays — their issues, and their answers and traces in a context. `php-behavior` keeps the same file and plays its validation: a rule changed here is changed there, with its cases.
