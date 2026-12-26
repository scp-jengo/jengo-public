# Human-override comment can itself be stale — verify live state before acting on it

## Pattern

The TODO-dispatch prompt's HUMAN-OVERRIDE EXCEPTION says: if a human comment posted
*after* an [AUTO-BLOCKED] marker explicitly overrides it, the block is superseded and
the agent should proceed with the flow the override implies. This is correct, but it
implicitly assumes the human's instruction reflects *current* reality. It doesn't
always.

Confirmed on task 869cvwwjq (passwordmanager, "API key name accepts empty string"):

- 2026-04-14: fix landed via a fresh minimal PR (#23), squash-merged to master.
  Watchdog confirmed resolution same day; task should have settled at `testing`.
- 2026-04-17: [AUTO-BLOCKED] marker fired anyway (batch-delayed, based on stale
  13-iteration counter from the 04-14 loop) — status ended up back at `todo`.
- 2026-05-23: the *other* stuck PR (#7, the 10-bug bundle that PR #23 had forked off
  to route around) also got its conflicts resolved and merged — independently, with
  no ClickUp comment recording it.
- 2026-08-03: the owner, looking at a task still sitting at `todo` after the AUTO-BLOCKED
  marker, posted "resolve the PR conflicts and then move to review again" — a
  perfectly reasonable instruction *given the information visible to him*, but the
  conflicts it refers to had already been resolved three months earlier by someone
  else, unannounced.

Following the override literally (go find PR #7's conflicts and resolve them) would
have wasted a cycle discovering there was nothing left to do. The override was valid
*intent* (proceed, don't stay blocked) but stale on the specific *mechanism* (there
were no conflicts left to resolve).

## Generalized rule

A HUMAN-OVERRIDE comment authorizes proceeding — it does not certify that the
situation it describes is still true. Before executing the literal instruction in an
override comment, do the same live-state check you'd do for any other stale-comment
scenario: fetch the PR(s) it references (`gh pr view --json state,mergeable,mergedAt`)
and diff live code against the task's own acceptance criteria. Two outcomes:

- If the blocker really is still live, do exactly what the human asked.
- If the blocker already cleared (merged, fixed, or resolved through a channel that
  never touched ClickUp — direct push, a sibling PR, a manual admin action), say so
  explicitly in the response comment and route by what's *actually* left, not by the
  literal instruction. Give the human credit for the intent (proceed) without
  pretending the stale mechanism they named still applies.

## Reuse

Any TODO/watchdog dispatch that finds a recent human comment overriding an
AUTO-BLOCKED or "still blocked" chain: treat the override as permission to act, then
independently re-verify the specific facts (PR state, live code) the human's comment
was built on before choosing what "acting" means.

See also [[jengoagi-orchestrator-requeues-already-shipped-tasks]] — same root shape
(state moved on without ClickUp reflecting it), different trigger (orchestrator retry
vs. a human comment based on outdated task state).
