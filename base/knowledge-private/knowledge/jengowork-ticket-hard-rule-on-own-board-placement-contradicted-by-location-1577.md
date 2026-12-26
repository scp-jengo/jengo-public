# A ticket's "keep this off board X" hard rule can be violated by where the ticket itself sits (task 1577, 2026-09-20)

**Context:** a JengoWork ticket says in its own text that its track must live ONLY on that ticket, "not on board X, no cross-references". `GET /api/boards/{list.id}` shows the ticket's list IS board X (an agent-monitored board). The location contradicts the rule, and the orchestrator will keep polling it.

## What to do when refining such a ticket
1. Resolve the board with `GET /api/boards/{list.id}` (and `GET /api/boards` for candidate homes) before assuming "here" is where the author meant. The v2 `GET /list/{id}` also returns the name.
2. Do not move or recreate the ticket yourself: there is no delete (405), so a recreate leaves a copy behind on the wrong board. Put the placement in the Decision proposal as an option, naming a suitable private home board and the boards that must NOT be used.
3. Route to `needs input` (gate = an unconfirmed human fact plus the placement question), never `refined`: agent dispatch from `todo` would have nothing safe to execute.

## Smaller lessons from the same session
- An earlier auto-generated Jengo comment had drifted from the human's own description (named the wrong business, added options that were never approved). Comments cannot be deleted, so post one additive comment marking it superseded and its extra options "not approved" instead of leaving a future agent to treat them as scope.
- The task already had `value` and `effort` set, so a description PUT alone met the auto-advance trigger (see jengowork-put-description-value-effort-auto-advances-backlog-to-refined-392). Order used: Decision comment -> status `needs input` (+scores) -> description PUT -> re-GET. Status held; description stored with no mojibake because every payload was plain ASCII sent via a Python script (no shell quoting).
- The description cap is 2485 characters; a faithful English translation of a dense Dutch plan came out at 2613 on the first draft, so budget the translation, not just the spec.

## Connections
- refinement-decision-proposal-not-bare-diagnosis-1573 (proposal before `needs input`)
- jengowork-refined-auto-advance-blocked-by-extra-score-field-3054
