# Stale scan finding: a cross-node overwrite report that was already fixed (2026-10-19)

Security-scan intake (low) cited a line in a file that had since been fixed. Not refined: the finding was stale.

- The fix had merged days earlier (foreign manifest refused, unknown ids refused, only known ids stored so the in-memory map is
  bounded), the deployed build contained it (checked with `git merge-base --is-ancestor`), and the security tests passed on that
  commit in a detached worktree.
- Cause of the stale finding: the scanner checkout was behind origin/develop (same trap as sibling scan findings). Check
  origin/develop and `git log -S` before refining any scan finding.
- Gate trap: moving a backlog task with no PR attached to `testing` is refused by the completion-evidence gate (missing merged PR),
  which a comment with the PR URL does not satisfy; `feedback` then needs the "What I need from you" comment. Order that worked:
  comment (TL;DR) -> scores -> testing (422) -> feedback comment -> feedback.
