# Score pass: write the scale value into the rationale comment, the server snaps (4 -> 3, 6 -> 5)

Task 5989 (JengoWork board 3, "Create HTML mockup of redesigned sprint screen", 2026-10-20). Dispatched under the TODO template while the live status was `prioritize backlog` (Prioritize phase, intake lane). Same dispatch-label trap as 5985/5986/5395: the live lane beat the template, so this was a score-first triage, no worktree, no PR.

## The trap

Value, Effort and Urgency are not free integers. `TaskManager.Api/Services/EstimateScale.cs` snaps every written value to the nearest member of `1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144` (ties go to the lower value, because `OrderBy` is stable over an ascending array).

I picked V4 / U6, posted the rationale comment first ("Value 4 ... Urgency 6"), then sent the PUT. The PUT returned HTTP 200 with no `err`, and the stored values were V3 / U5. The comment was now wrong and JengoWork cannot delete comments (405), so a correction comment was the only fix: two comments where one would do.

## What to do instead

- Pick the score from the scale (1, 2, 3, 5, 8, 13, 21 cover almost everything), then write the comment.
- Or send the score PUT first (no `status` field) and quote the echoed values in the comment, then move the status. A needs-input move still needs its "What I need from you" comment posted before the status PUT (task 5426 gate); the ordinary prioritize move showed no comment gate in this pass.
- `intent_confidence` is not on this scale (75 stored as 75), but the same read-back habit applies.
- Never trust the numbers you sent: read `value`, `effort`, `urgency`, `intent_confidence` back from the PUT response or a fresh GET.

## Lane facts seen in the same pass

- Board 3 has no status called `prioritized`. The ready state is `prioritize ready`, the input state is `prioritize input` (also `prioritize approval`). Sending `"status":"prioritize ready"` together with the scores in one PUT returned 200 and the task came back as `schedule backlog`: the lane auto-hops, same as 5533/5985. Verify the final status with a GET, do not expect `prioritize ready` to stick.
- Score fields and status in one PUT worked with no 422 gate (V/E/U/IC all set in that call).
- `E:\` does not exist on the agent host (dev server). A task that says "build at E:\projects\...\temp\..." has to be delivered another way (attach to the task); flag it in the rationale as a default, not a blocker.
- The live meeting (A8NAKO) is not searchable through `search_transcript` while it is still live; it only covers ended meetings.

## Estimate basis for 5989

Existing `BoardSprintsView.tsx` on `origin/develop` already renders Active, Planned and a collapsed `<details>` closed-sprints section, with a progress bar and stat rows. So the mockup is a static restyle of known structure: Effort 3. Value 3 (design reference, ships nothing), Urgency 5, intent_confidence 75.

## Tooling trap hit while pushing this doc

`git push -q origin HEAD:main 2>&1 | tail -3` from a scratch clone looked successful (exit code is tail's, and the rejection text was cut off) while the shared knowledge repo had moved under it; the commit never reached origin/main and I had already deleted the scratch clone. After any push, run `git fetch` and `git merge-base --is-ancestor <my sha> origin/main` BEFORE deleting anything; if it fails, `git pull --no-rebase` and push again.

Related: [taskmanager-score-field-extension-pattern-urgency-4478.md](taskmanager-score-field-extension-pattern-urgency-4478.md), [taskmanager-5395-remove-task-chat-panel-triaged-v3-e5-u2-controller-also-hosts-dispatch-5023-already-mitigates-small-screens.md](taskmanager-5395-remove-task-chat-panel-triaged-v3-e5-u2-controller-also-hosts-dispatch-5023-already-mitigates-small-screens.md).
