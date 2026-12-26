# TaskManager 5424 - context screenshot on human-input tasks: PR #462 self-merged before review, display half only, agent half = task 5687

Task 5424 (epic 5413, Task Detail Screen, chain 5414 -> 5423 -> 5424 -> 5425), repo <github-org>/taskmanager, reviewed 2026-10-17.

## What shipped (PR #462, squash 2a9fa1b)
- `TaskDetailPanel.tsx`: image attachments (`viewerKind(fileName) === 'image'`) on a task in an input lane render as
  `div.task-context-shots[data-testid=context-screenshots]` right after the pinned header, ABOVE the description section. Each `<img>` is
  full width, `max-height: 340px`, `object-fit: contain`; click opens the existing inline viewer. No new attachment mechanism: Jengo posts a
  normal attachment (`POST /api/items/{id}/attachments`, multipart `file`).
- Lane rule in the FE: typed lane authoritative (`laneType === 'human-input'`), untyped falls back to `executionMode === 'waiting'`.

## Review outcome
Same pattern as 5423 (see `taskmanager-5423-collapsible-sections-pr459-selfmerged-before-review-two-named-sections-unowned-by-5419.md`): the
chain-finisher session merged the PR ~100 s after `busy -> review`, moved the task to `acceptance` and wrote its OWN review_confidence 84 /
test_confidence 86, so the REVIEW dispatch found a merged PR and a human-lane status. Handling that worked:
1. Do not move the status back and do not re-merge. Verify the MERGED result (develop 96a2c45: tsc clean, TaskDetailPanel 182/182).
2. Overwrite the self-scored review/test confidence with the independent value, stating "84% -> 68%" in a comment (the score is the reviewer's stage).
3. JengoWork comment edit and delete are both HTTP 405 (see `jengowork-comment-delete-endpoint-405-not-supported.md`): a wrong sentence in a
   posted comment ("moving to testing" when the task was already in acceptance) can only be fixed with a short correction comment. Check live
   status BEFORE posting a verdict comment that names a status move.
4. Writes to JengoWork can return an empty body (first POST comment + PUT of a batch returned nothing; the retry worked): always read back.

## Findings
- Display half is correct. Independent real-browser probe 11/11 on a scratch instance (typed `human-input` lane with 2 shots + a PDF, a 300x2400
  tall image stays capped at 340 px, typed `waiting` lane shows nothing, human-input task without an image shows no empty block, late attachment
  shows after reload, 390 px viewport has no horizontal overflow).
- The task's first required behavior (Jengo attaches the screenshot when parking a task) is NOT in this repo: nothing shows until jengo-agi
  does it. Follow-up created on the Jengo AGI board: task 5687 (backlog). Until it lands the end-to-end outcome is unreached.
- Two stacked 340 px shots push the description below the fold on an 800 px-high viewport. Accepted: the spec puts the shots first.
- Minor FE/server divergence, not verified reachable: server `BlockedContext.IsInputLane` treats a `laneType` that is not in `LaneTypes.All` as
  untyped (falls to the derived mode, and compares `human-input` case-insensitively); the FE treats any non-empty `laneType` as authoritative and
  compares case-sensitively. Matters only if a lane can ever carry an unknown or differently-cased type.

## Practical notes
- Full vitest on the merged tree: 1085/1086; the one red (`AppSidebar.test.tsx` "puts the dropped order on screen at once") passes 2/2 in
  isolation, so it is load-flaky and unrelated.
- Scratch instance recipe: `ASPNETCORE_ENVIRONMENT=Development ASPNETCORE_URLS=http://<ip-address>:<port>`,
  `ConnectionStrings__Default="Data Source=C:/temp/<x>.db"`, `dotnet TaskManager.Api/bin/Debug/net10.0/TaskManager.Api.dll` with CWD =
  TaskManager.Api; start it with PowerShell `Start-Process -PassThru` to capture the PID, kill only that PID. `POST /api/boards/{id}/swimlanes`
  with `laneType` creates a typed lane.
- `vault-api.py get taskmanager` worked from Bash this time (42-char key); a plain `curl -o /tmp/...` landed in a different directory than the
  python reader - write scratch files under `C:/temp/<task>/`.
