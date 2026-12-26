# Task 1737 (IAM access matrix): a TODO-status task can be fully done except for a literal human instruction

## Context
Task 1737 ("IAM access matrix: per-user system toggles with per-app permission menus") had
status `todo` when dispatched, but its comment history showed the feature was already fully
implemented, reviewed and shipped across three prior sessions: PR #96 (initial build, 11
integration tests), a review pass that found and fixed a real bug via PR #98 (JengoWork column
used invented role names instead of TaskManager's real role catalog), and a testing sweep
(test_confidence 90/100). Both PRs were confirmed MERGED live via `gh pr view`.

The MOST RECENT comment (by a real human, the owner, not the agent account) was not a testing-
failed verdict and not a design question - it was a literal, unambiguous two-part instruction:
"the access matrix looks good, but [scrollbar/sticky-header UX issue] ... make a new task for
it and then move this one to acceptance again."

## Core insight
None of the existing TODO-dispatch short-circuits (REVIEW-STATUS MISFIRE, TERMINAL-STATUS
MISFIRE, PR-ALREADY-MERGED, DESIGN-DECISION GATE, etc.) exactly describe this case: a task
whose real remaining work is neither "write code" nor "resolve an ambiguous decision" but
"execute the human's literal, already-decided instructions verbatim." Don't reinterpret,
re-diagnose, or expand it - e.g. don't try to fix the reported scrollbar/sticky-header bug
inline inside this task's own PR just because you're already in the codebase; the human
explicitly asked for a SEPARATE new task for that, precisely to keep this task's scope closed.

Handling that generalizes:
1. Verify the underlying shipped work is still healthy (quick live check - here, curl'ing
   `http://localhost:5200/auth/access-matrix` returned 200 on the dev-server IAM, confirming PR #96+#98 are still live and serving).
2. Execute the literal instruction exactly: file the new task (same list/board, in English,
   with enough context that a future session doesn't need to re-read task 1737 to understand
   it) and apply the exact status change asked for.
3. Post ONE short comment on the original task confirming both actions with the new task's ID.
4. Do NOT treat the follow-up ask as work to fold into the current task's PR, and do NOT
   second-guess the requested target status against the general routing tables elsewhere in
   the TODO-dispatch prompt (merged-PR routing, human-gate defaults, etc.) - a direct, current,
   unambiguous instruction from the named human supersedes those general heuristics entirely.

## Secondary gotcha: creating a new JengoWork task needs a status-appropriate payload
`POST /list/<id>/task` with `status: "todo"` (or anything past `backlog`/`needs input`) 422s
with `{"gate":"scores","missing":["value","effort","intent_confidence"]}` unless those three
fields are supplied. Since a TODO-dispatch session isn't the refinement stage for the NEW task,
the simplest correct move is creating it at `status: "backlog"` with no scores at all, and
letting the refinement pipeline pick it up normally - don't invent value/effort/intent_confidence
numbers for a task outside this session's own scope just to bypass the gate.

## Reuse
When a TODO-dispatched task's latest comment is from a real human (not the agent account) and
reads as a plain-language, already-decided instruction rather than a question or a testing
verdict, check first whether the entire remaining "work" is just executing that instruction
literally (file a task, change a status, apply a small stated preference) before assuming a
TODO task always needs a code PR.

## Connections
[[copy-review-signoff-gate-merge-first-not-needs-input-3060]] (a related but different pattern -
that one is about a *pending* sign-off gate; this one is about a sign-off already *given*, with
its own explicit follow-up instructions attached).
