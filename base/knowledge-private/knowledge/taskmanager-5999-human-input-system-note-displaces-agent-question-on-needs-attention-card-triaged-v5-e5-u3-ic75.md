# TaskManager 5999: the [HUMAN-INPUT] system note displaces the agent's question on the Needs-human-attention card (triaged V5/E5/U3/IC75)

Date: 2026-10-20. Board 3, JengoWork. Dispatched with the TODO template while live status was `prioritize backlog` (score-first triage: no worktree, no PR, no code). Source: live meeting A8NAKO, the owner at 09:44:57 ("human must answer clarify. So it always is garbage messages here. This task is waiting on a person, but nobody is assigned").

## What the "garbage" actually is

Two texts on an input-column card of the human view (`frontend/src/HumanAttentionView.tsx`):

1. The callout: `HumanViewController.BuildAsync` takes the task's LATEST comment (`OrderByDescending(c => c.Id).First()`) as the card callout. `HumanInputLaneEntry.ApplyAsync` (task 5407, called from `TransitionEventService`) posts a `[HUMAN-INPUT] This task is waiting on a person, but nobody is assigned ...` comment (UserId null) when a task enters a human-input lane with no person assigned. It is posted AFTER the agent's `**What I need from you:**` comment, so it becomes the newest comment and replaces the real question on the card.
2. The generic wording: `humanView.col_input_title` = "Human must answer / clarify" (column hint) and `calloutQuestionFallback` = "Jengo is waiting for an answer - open the task for the question." Both read as noise when nobody is the addressee.

## Side effect worth knowing

`ChoiceOptions.Parse(text)` (task 5543, A/B/C buttons) reads the SAME latest comment. So for every parked task that had no person left after Jengo was dropped, the option buttons cannot appear either. Any system comment posted after the question (`[CONFIDENCE]`, `[HUMAN-INPUT]`) has the same effect on that card.

## Estimate

V5 / E5 / U3, intent confidence 75 (stored as sent; IC 75 set no advance hold, same as the 5975 triage). Fix shape: callout + option parsing skip system comments (UserId null / known prefixes); card shows "No assignee - assign someone before this task can be answered" when no non-agent person is in `Assignees`; generic hint only when assigned; EN+NL; API + vitest tests. No schema change (`CardAssigneeDto` has no IsAgent yet: either add it or compute a server flag).

## Open points (default chosen, stated on the task)

- The ticket says the clarification should show only once someone is assigned. The same meeting complains the real question text is hard to find, so the default keeps the agent's question visible and replaces only the generic text.
- Task detail header ("Jengo needs input") may need the same warning: not in the estimate.
- An agent re-assigned later is not counted as a responsible person.

## Related

- 5407 / 5398: human-input lane entry rule; "choosing the person stays with whoever parks the task".
- 5543: A/B/C buttons parse the latest comment.
- 5996 (same meeting): human-input cards lack Approve/Reject buttons: neighbouring surface, separate fix.
