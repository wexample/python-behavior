from __future__ import annotations

# The node types every tree knows, whatever leaves its catalog holds (BehaviorCatalog): those holding
# children, read in their order, and the one standing for a tree of the catalog.

# Its children in order, as long as each succeeds: a success once they all have, otherwise what the first
# one not succeeding answered — the one that cut.
NODE_SEQUENCE = "sequence"

# Its children in order, as long as each fails: a failure once they all have, otherwise what the first one
# not failing answered — the one that won.
NODE_SELECTOR = "selector"

# A tree of the catalog read in its place, by its name (`settings.tree`): written once, used anywhere.
NODE_SUBTREE = "subtree"

COMPOSITE_NODE_TYPES = (NODE_SEQUENCE, NODE_SELECTOR)

# The setting naming the tree a subtree stands for.
SUBTREE_SETTING = "tree"
