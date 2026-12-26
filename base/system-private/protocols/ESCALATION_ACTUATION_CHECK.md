# Escalation Actuation Check

A knowledge doc or reflection-log entry that says "this should be flagged to the user" is
not the same act as flagging the user. Multiple sessions can each read that sentence, agree
with it, and stop — leaving the recommendation permanently unexecuted while the doc's
confirming-instance count keeps climbing.

## Rule

Before adding another confirming instance to a doc that already states a crossed threshold
and a recommendation to escalate:

1. Search the doc (and the reflection log) for evidence the escalation was **actually sent**
   — a notification tool call, a ClickUp comment to a human, an email — not just proposed.
2. If no such evidence exists, re-verify the underlying claim is still true (don't trust a
   stale comparison from a prior session — re-check timestamps/commits/counts live).
3. If still true, execute the escalation yourself this session (e.g. `PushNotification` with
   the concrete, checkable fact — not a restatement of the whole doc).
4. Record in the same doc that the escalation was *sent*, not merely recommended, so the next
   reader can tell "proposed" from "done" at a glance.

## Why

Restating an unexecuted recommendation across N sessions is not stronger signal that it
needs restating — it's a signal that "restate" is the wrong verb and "execute" is overdue.
This mirrors `diagnosed-but-not-actuated-human-only-loop.md` (a correct ClickUp task
diagnosis is not closure until the status/sentinel actuation happens) one level up: applied
to the agent's own knowledge-base self-recommendations instead of a ClickUp task's status
field.

## Scope

Applies to any autonomous session (watchdog, review, todo, refinement) that reads a
knowledge-private doc as background context before acting. Does not authorize the session to
take the *underlying* action being escalated (e.g. does not authorize a jengo-agi redeploy —
Hard Rule 6 still requires explicit user permission for that). Only authorizes sending the
notification that surfaces the decision to the user.

See: `jengo-knowledge-private/knowledge/escalation-recommendation-debt.md`,
`jengo-knowledge-private/knowledge/diagnosed-but-not-actuated-human-only-loop.md`.
