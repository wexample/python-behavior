from __future__ import annotations

from wexample_helpers.classes.base_class import BaseClass
from wexample_helpers.classes.field import public_field
from wexample_helpers.decorator.base_class import base_class


@base_class
class BehaviorIssue(BaseClass):
    """What is wrong with a tree, and where: its code (`ISSUE_*`), the JSON pointer of what is at fault in the
    tree as written (`/root/children/0/settings`), and a sentence saying it."""

    code: str = public_field(description="What is wrong (ISSUE_*), the same in every language a tree is checked in.")
    message: str = public_field(description="What is wrong, in a sentence.")
    path: str = public_field(description="Where, as a JSON pointer in the tree as written: empty for the tree itself.")

    def to_dict(self) -> dict[str, str]:
        return {"code": self.code, "path": self.path, "message": self.message}
