---
name: sinema-3109-stack-on-sibling-doc-invited-extension
description: When an unmerged sibling PR already created the class/model your task is scoped to extend, and its own doc comment says so, base your branch on the sibling's branch rather than develop — building fresh against develop would redefine the same class a second, conflicting time
metadata:
  type: project
---

Task 3109 (Sinema, "Agent production sessions: session runtime, workspace and resumable
transcript") described itself as having "no hard predecessors — other tickets build on this
one," and its own `dependencies` array on JengoWork was empty. The standard TODO-dispatch
protocol's default is unambiguous: always base a new branch on `develop`, never stack on an
unmerged sibling, even when the sibling feels like a runtime dependency — that's supposed to be
a testing concern solvable with a disposable combo worktree, not a reason to change the PR's
base (see the NAMED-SERIES BASE-BRANCH CHECK section of the TODO prompt).

That default assumes the sibling PR is a *runtime* dependency only — something you need running
to verify against, not something whose *source code* your own change must literally build on.
This case was different. A same-day sibling task (3152, "dispatch bridge to Jengo AGI") had
already opened PR #51, which created `AgentSessionModels.cs`'s `AgentSession` class,
`AgentSessionService`, and the `ProjectStore` persistence for it — because 3152 structurally
needed a session record to dispatch, and 3109 (the ticket that "owns" the session record) hadn't
shipped yet. Critically, `AgentSessionModels.cs`'s own doc comment said so explicitly: "This is
the minimal record the dispatch bridge needs... not the fuller resumable-transcript session
runtime (task 3109), which is **expected to extend this record rather than replace it**."

Building 3109 fresh against `develop` (which has no `AgentSession` class at all yet) would have
required either (a) redefining `public class AgentSession` a second, incompatible time in the
same namespace — an unresolvable conflict the moment either PR tries to merge after the other —
or (b) inventing a parallel type under a different name, which contradicts the sibling's own
explicit intent and still leaves two independent implementations of overlapping functionality to
reconcile later. Neither is what "stack on develop, use a throwaway worktree for testing" was
designed to solve; that guidance is about avoiding unnecessary coupling, not about a case where
the coupling is unavoidable because the file already exists on the other branch.

**Resolution used:** `git worktree add -b task/3109-agent-session-runtime <path>
task/3152-agent-session-dispatch-bridge` (branch off the sibling's LOCAL branch tip, not
`origin/develop`), then `gh pr create --base task/3152-agent-session-dispatch-bridge` so the PR
diff shows only the 3109-specific extension. Documented the decision explicitly in both the PR
body and the AGENT_PROGRESS.md entry, including the risk (PR #51 was fresh/unreviewed, so its
shape could still change) and the recommendation (merge #51 first; GitHub auto-retargets a
stacked PR's base to develop once the base branch merges).

**Generalizable check, before defaulting to "always base on develop":** if the task's own
`dependencies` array is empty but a `git worktree list` / cross-repo PR search (already run per
Step 0 of the TODO protocol) surfaces an OPEN sibling PR whose diff already created a
class/model/file your task's Done-when describes as its own to build — read that class's own doc
comments for an explicit extension invitation before assuming independence. An empty formal
dependency graph is not proof of source-level independence; a same-day sibling working the
adjacent ticket in the same domain can (and did, here, and separately for the same board's
approval-resume/tool-surface/sandbox tickets — 3179/3111/3110 — which will likely hit the same
`AgentSession` class again) pre-build the shared foundation out of its own necessity.

See also `[[verify-migration-chain-fix-against-unmerged-predecessor-throwaway-worktree]]` for the
*opposite* case (a genuine runtime-only dependency, correctly resolved by staying on develop).
