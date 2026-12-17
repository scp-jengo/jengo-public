---
title: A PR branched from a pre-fix base silently reverts merged fixes
type: pattern
---

# A PR branched from a pre-fix base silently reverts merged fixes

A PR whose base predates a bugfix can overwrite the fix when it merges, even though it never intentionally touched the fixed lines. If the PR edits the same function and its context lines still match the pre-fix layout, the three-way merge resolves cleanly in favour of the old content. There is no revert commit and nobody reads the buried hunk.

Case: a fix reordered a form-data build before a file input reset. A later PR, branched before that fix, added error surfacing in the same function and merged cleanly. The bug returned. Three successive orchestration sessions then looked at the branch head, saw the expected structure, and closed the task as "already correct" while the user kept reproducing the bug.

Rules:
- "Verified clean in develop" is not a terminal state while a user still reproduces the bug. Run `git log --oneline origin/develop -- <file>` and look for commits landing after the fix commit.
- Diff the current `HEAD:path` against `fix-commit:path` for the specific function; if they differ, the fix regressed.
- An "already shipped" check needs a companion check: "was it un-shipped since?".
- Do not assume a later commit with an unrelated message preserved the fix; read the merged result.
