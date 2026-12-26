# TaskManager 5799: a tests-only PR claimed "already implemented via task 5972", but 5972 ships the opposite of the ask's hierarchy rule

Date: 2026-10-21. Task 5799 (move a project in the folder hierarchy tree), board 3, <github-org>/taskmanager. Review dispatch under the TODO template (`execute ready -> review backlog`, description = the review-lane role text).

## What happened
- The ticket asks for a structure: root = folders, Projects, boards; folders hold Projects and boards; Projects hold folders and boards; a folder inside a Project may NOT hold a Project; boards can be referenced from other Projects; access can be set on folder, Project, board; owning access to a node shows the ancestors but never the siblings. the owner added on 21 Oct: access cascades down, you need access to a Project to reference it and to view the reference.
- Execute delivered PR #665 (25 lines, one sidebar test, written through the ChatGPT connector on the owner's account, merged by <github-org> hours earlier) with the claim "implementation was already in place via task 5972". The real WIP, draft PR #561 (root folders that hold Projects, 22 files), sat CONFLICTING, 45 commits behind, never finished.
- Between my first and third read of the task the Jengo key chained `review backlog -> review ready -> testing ready -> deployed -> acceptance` in under two minutes; handler-runs showed only a `superseded` deploy run, no review run. Scores were pre-set to 80 by hand, which is what lets the chain run. Same pattern as 5953.

## Ask versus develop (read from code, not from PR text)
- Root holds Projects only; every folder carries a ProjectId; an unplaced board lands in the default Project. Root folders / root boards: missing.
- `PUT /api/projects/{id}/move` lets a Project sit in a Project folder on purpose (task 5972). The ask forbids exactly that. A "covered by the other task" claim is false when the other task implements the contradicting rule.
- Board references exist as link requests (full access on the board + owner/admin accept); the 21 Oct access rule is not implemented.
- Shares are a snapshot of the boards at apply time (BoardGrant, docs/projects-sharing.md); "cascade down" needs live inheritance.
- `ProjectsController` draws a Project whose parent the viewer cannot see at the root (`parentVisible ? ParentProjectId : null`), so ancestors are never shown by name.

## Handling
- Ran the merged test file on a detached develop worktree (22/22 green; `node_modules` junction from a worktree with a byte-identical package-lock, removed with `cmd /c rmdir` before `git worktree remove`).
- Scores with `update_task` first (implementation_confidence none -> 25, review_confidence 80 -> 85, no status), then ONE `invoke_action(action="execute", target_lane_id=37, comment=<verdict>)` from `acceptance`. Verdict comment led with a TL;DR (>8 lines) and linked the other task by title.
- One short comment on draft PR #561 with the next-pass instructions (merge develop, no rebase; split the remaining slices into their own tasks; keep the shipped nesting, owner call flagged).

## Reuse
For a ticket that describes a whole structure, review the ASKS against the base branch, one line per rule, before trusting a PR body that says another task covers it. A rule in the ticket that the other task breaks on purpose is a decision for the owner, not a "done". Effort-21 tickets with four slices need the slices filed as tasks; a lone test PR must not carry the card to acceptance.
