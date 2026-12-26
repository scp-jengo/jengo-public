# Board 3 has no "draft approval" lane - the tasks waiting for approval are in quotation approval (task 6036)

Found 2026-10-20 while triaging JengoWork task 6036 ("auto-approve tasks in draft approval lane") at `prioritize backlog`.

## What the ticket assumed
a team member a team member in meeting 4OBHWB (09:11 and 09:23 UTC) described the draft flow as "draft backlog, draft input, draft approval, draft ready" and asked Jengo AGI to approve whatever sits in "draft approval". That chain is how he pictures the phases; it is not the board.

## What board 3 actually has (GET /api/boards/3/swimlanes, 41 lanes)
- Draft phase = only `draft` (1004, human) and `draft ready` (1634, human, ready-type). Both held 0 tasks at triage time.
- `draft ready` already auto-advances to `prioritize backlog` (task 6036 itself arrived that way, "Automatic fire retry (task 5524)"; fix 5510/5533). The only open gap is tasks created directly inside a ready lane, specified in task 5802 (periodic sweep), which was itself waiting in quotation approval.
- Phases prioritize/schedule/refinement/quotation/plan/execute each have an `<phase> input` and `<phase> approval` lane; the only populated approval lane was `quotation approval` (10 tasks). Its lane text: approving the quote into planned stays a human call - it is the cost gate (EUR 20 per effort point).

## Rule for future triage
When a meeting-sourced ticket names a lane, resolve the name against `/api/boards/<id>/swimlanes` AND count tasks per lane before scoring. A spoken lane name that does not exist usually means a neighbouring human gate; the real question is then whether to automate that gate, which is a policy call (cost gate) rather than a build task. Score intent confidence low (40 here) and route to `prioritize input` with options (A: lane X with a threshold, B: nothing to build, C: UI gap such as the missing draft column on the Needs Human Attention screen, tasks 5953/5993).

Related: jengowork-schedule-backlog-is-automated-but-every-run-ends-superseded-root-cause-5958-6020.md (same meeting, schedule phase).
