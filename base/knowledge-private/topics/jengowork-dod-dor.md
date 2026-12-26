# JengoWork: Definition of Ready and Definition of Done

What a task has to be before it moves forward (Definition of Ready, DoR) and what it has to be before it counts as finished (Definition of Done, DoD) on **JengoWork board 3, "Jengo Work (Task Manager)"**. Written for team members and agents. Task 6088, meeting Q55ZGI (2026-10-20).

Verified 2026-10-21 against live board 3 (`/api/boards/3/dor-items`, `/dod-items`, `/swimlanes`, `/workflow`, `/stage-thresholds`) and the code on taskmanager `develop` (c8bb5ad6; live was v831, sha 26a1cd97). Where develop is ahead of live this is said in the text.

## The short answer

**Definition of Done (enforced when a task enters `done`).** Four required checks, all on the `done` lane:

| # | Check (`check_type`) | Passes when |
|---|---|---|
| 1 | Merged in version is recorded (`has_merged_version`) | the task has a merged-in version, or at least a merge commit (`merged_in_sha`); a non-code task is exempt |
| 2 | Review confidence is scored (`has_review_confidence`) | `review_confidence` is set (any value 0-100) |
| 3 | Test confidence is scored (`has_test_confidence`) | `test_confidence` is set (any value 0-100) |
| 4 | A human accepted the result (`human_acceptance_given`) | the human verdict is `tested_accepted` or `accepted_without_testing` |

On top of that only a human can move a task into `done`, and the sign-off gate cannot be overridden.

**The number 80 is not a Definition of Done threshold.** The DoD checks only that the scores exist. 80 is the default *auto-advance* threshold of the confidence pipeline: an agent that writes a stage score of 80 or more moves the task on by itself, a lower score parks it for human approval (see "Confidence thresholds").

**Definition of Ready (enforced on the move that leaves a stage).** Two parts:

1. The four triage scores `value`, `effort`, `urgency` and `intent_confidence` must all be set before a task can leave an intake lane (first required when leaving Schedule, again when leaving Quotation).
2. The checklist rows of board 3: a description must exist when the task leaves Refinement (enters `quotation backlog`) and when it enters `plan ready`. A third row (quoted cost on `plan ready`) exists but is skipped because quotation is switched off on board 3.

## 1. Pipeline stage map (board 3)

Behaviour is driven by the **phase type** of each lane, not by its name. Board 3 has these phases, in order:

`Draft` -> `Prioritize` -> `Schedule` -> `Refinement` -> `Quotation` -> `Plan` -> `Execute` -> `Review` -> `Testing` -> `Deploy` -> `Acceptance` -> `done`, plus an `Obsolete` path (`accept obsolete` -> `obsolete`).

Every phase uses the same lane pattern (see `jengowork-board3-workflow-v2.md` in the JengoKnowledge project `taskmanager`):

| Lane role | Who works it | What happens |
|---|---|---|
| backlog | Jengo AGI (an automatic handler) or a human | the phase's work is done here |
| input | a human | Jengo asked a question; the answer sends the task back to the backlog |
| approval | a human | Approve -> ready lane, Reject -> backlog |
| ready | nobody | the Ready-lane auto-advance moves the task to the next phase's backlog |
| blocked | waiting | waits for a prerequisite; returns to the backlog by itself when every blocker is finished (task 5954) |
| final (`done`, `obsolete`) | humans only | agents cannot move or create tasks here; only an admin can reopen |

Forward path and what each hop demands (derived from `VerifyGateService.CheckScores` and the typed phases against the live lane configuration):

| Hop | Required before the move |
|---|---|
| draft -> draft ready -> prioritize backlog | nothing |
| prioritize backlog -> prioritize ready -> schedule backlog | nothing (Prioritization is where Value, Effort and Urgency get set) |
| schedule backlog / input / approval -> schedule ready | `value`, `effort`, `urgency`, `intent_confidence` (first four-score checkpoint) |
| schedule ready -> refinement backlog | nothing |
| refinement backlog -> refinement ready | nothing |
| refinement ready -> quotation backlog | DoR row: description present |
| quotation backlog / input / approval -> quotation ready | the four triage scores again |
| quotation ready -> plan backlog -> plan ready | DoR rows on `plan ready`: description present (quoted cost is skipped, quotation is off) |
| plan ready -> execute backlog | a sprint (board 3 is in `sprint` mode: the task needs a sprint, or the board needs an active one; otherwise 422 `sprint_required`) |
| execute backlog -> execute ready | nothing |
| execute ready -> review backlog | `implementation_confidence` |
| review ready -> testing backlog | `review_confidence`, and a merged PR (or no PR at all) so `merged_in_version` can be recorded (review-exit gate) |
| testing ready -> deploy backlog -> deployed | nothing score-wise |
| deployed -> acceptance | `review_confidence` (normally set at review already) |
| acceptance -> done | the full Definition of Done, human only |

Moving a task backward to an earlier phase, or parking it, needs a reason comment from the person or agent doing the move. The hop table is derived from the rule table and the live lane configuration; the move menu (actions preview) on a task is the authority for a specific task.

## 2. Definition of Ready

### 2.1 The four triage scores

| Field | Scale | Meaning |
|---|---|---|
| `value` | 1, 2, 3, 5, 8, 13 | how much it is worth |
| `effort` | 1, 2, 3, 5, 8, 13 | how big it is |
| `urgency` | 1, 2, 3, 5, 8, 13 | how soon it matters; priority = value x urgency / effort squared |
| `intent_confidence` | 0-100 | how sure we are that the task describes what the requester actually wants |

Gate rule (`VerifyGateService.CheckScores`, "gate 1"): a task that leaves an intake lane for any later lane needs all four, whoever moves it (human or agent) and also when a task is created directly past intake. Leaving a refinement lane needs `effort` only. Moves into disposal lanes (`obsolete`, `archive`) are exempt. A task that was parked in a stage-less parking lane (needs input, blocked, feedback) after it had already passed intake is not asked for the scores again when it resumes (task 5669).

### 2.2 Checklist rows on board 3 (live)

Read them with `GET /api/boards/3/dor-items` (any board access). Writing needs the Full board level.

| Row | Lane the row targets | Check | Required | Effect |
|---|---|---|---|---|
| 7 | `quotation backlog` | `has_description`: "Task has a description (Definition of Ready written in refine)" | yes | fires when a task enters `quotation backlog` (the move out of Refinement): no description, no move |
| 8 | `plan ready` | `has_description` (same text) | yes | fires when a task enters `plan ready`: no description, no move |
| 9 | `plan ready` | `has_quoted_cost`: "Quoted cost (EUR) is recorded" | yes | **skipped on board 3**: `quotationEnabled` is false, so the row does not apply (task 5539) |

Check types a DoR row can use: `has_description`, `has_value`, `has_effort`, `has_intent_confidence`, `has_implementation_confidence`, `has_assignee`, `has_quoted_cost` (a quote that no longer matches the task counts as missing), `has_subtasks` (epic split), `commercial_readiness` (billable boards: the current quote version is approved), `description_in_english` (develop only, not in live v831: a heuristic that flags predominantly Dutch text; empty or very short text passes). A row is either lane-specific, kind-wide or phase-type-wide; `required = false` makes it advisory (shown, never blocks).

### 2.3 Fence: "no DoR configured"

On a v2 board (one with a lane called `prioritization backlog`) a board with **zero** DoR rows does not let tasks leave refinement forward (422, `missing: ["dor_items"]`). Advisory rows count as configured. Board 3 has rows, so the fence does not fire.

### 2.4 Human release before execution

An agent cannot move a task from a ready lane into an execution lane unless a human released it for execution (`POST /api/items/{id}/release-for-execution`, human only, Full board level): 403 "task has not been released for execution; a human must mark it released before an agent can pick it up". Humans are never stopped by it; the release resets when the task leaves a ready lane.

## 3. Definition of Done

### 3.1 Checklist rows on board 3 (live)

Read them with `GET /api/boards/3/dod-items`. All four target the `done` lane (lane 43) and are required.

| Row | Description on the board | Check | Passes when |
|---|---|---|---|
| 9 | Merged in version is recorded | `has_merged_version` | the task has a recorded version, or its merge commit (`merged_in_sha`; the sha is stored first, the build number later), or it is exempt (below) |
| 10 | Review confidence is scored | `has_review_confidence` | `review_confidence` is not empty |
| 11 | Test confidence is scored | `has_test_confidence` | `test_confidence` is not empty |
| 12 | A human accepted the result | `human_acceptance_given` | the verdict is `tested_accepted` or `accepted_without_testing`; `not_reviewed` and `changes_requested` fail |

Other DoD check types: `has_description`. Items that need a person to tick them off (docs updated, changelog entry) have no check type yet.

**Non-code exemption (task 5448).** A research, analysis, admin or design task never ships through a PR, so `has_merged_version` passes for it. A task is exempt when its `task_type` is `non-code`, or is `auto` (the default) and nothing on it points at code. Auto-detect fails closed: a linked PR or branch, a recorded merge commit, or a GitHub PR URL in the description or a comment makes it a code task. The board setting `versionTrackedTaskTypes` (board 3: `code`) says which types need a version. An agent cannot mark a task non-code while it carries code evidence; a human can.

### 3.2 What stands in front of "done"

| Rule | What it enforces |
|---|---|
| Human-only lanes | agents cannot move or create tasks in `done`, `obsolete` or `archive`; they hand over at `acceptance` |
| Human sign-off (`human_acceptance` gate) | on a board with an acceptance lane, a person must record an accepting verdict before the task can become `done`. Not overridable, an override would be a sign-off nobody gave. Only a human who may Accept can record it |
| Fence "no DoD configured" | a v2 board with zero DoD rows cannot accept any task (422, `missing: ["dod_items"]`). Board 3 has four rows |
| Review-exit gate (task 4599) | a task cannot leave review for testing or deployment while its merged-in version is empty, unless it has no PR at all; an open, unmerged PR blocks (422 `pr_not_merged`). The version is filled from the merged PR at that moment |
| Completion-evidence gate (task 5596) | a move made over an API key or token into review needs a PR of this task (open or merged); into deployment, testing, acceptance or done it needs a merged PR (or, for a task without code, an attachment). The PR title, branch or body must carry the task id. A person in the browser is never asked |
| Test run gate (task 5024) | an agent moving a task out of an automatically tested lane into acceptance must have recorded `test_confidence` |
| Deploy-verified gate (task 4767) | opt-in per board by a version URL. **Not active on board 3** (the Deploy phase has no version URL), so there is no automatic "running version >= merged version" check; in practice the Deploy lane relies on the merged-in version being filled by the server and on proof against `/api/version` (the live sha must contain the merge commit) |

### 3.3 Scores at the end of the pipeline

- When a task **enters acceptance** and `review_confidence` or `test_confidence` is still empty, the server fills the empty one(s) with the board threshold (default 80) and logs the change (task 5599), so a task that skipped the confidence pipeline does not dead-end at Done.
- When a **human accepts** a task whose score is still empty, the accept itself scores it at the board's manual-approval default (90 unless the board sets another; board 3 sets none), marked as scored by a human (task 5666).
- So "test_confidence is scored" means *has a value*. A reviewer or tester who wants the number to mean something has to write the real score before acceptance.

## 4. Confidence thresholds (the real "80")

Per board and stage the server keeps a threshold, default **80**, read with `GET /api/boards/3/stage-thresholds`. On board 3 all five are 80 and none is customised.

| Stage (lane phase) | Score that is judged | Agent writes it while the task sits in that stage's lane |
|---|---|---|
| prioritize, refine | `intent_confidence` | >= 80: the task advances by itself through the full gate cascade; < 80: parked on an advance hold |
| execute | `implementation_confidence` | same |
| review | `review_confidence` | same |
| testing | `test_confidence` | same |

- An **advance hold** keeps the task in its lane, marks it "needs approval", and refuses forward moves by agents (403 `advance_hold`: "this task is held for human approval (...); agents cannot advance it until a human approves"). A human approves or rejects it in the task panel, or simply moves the task, which clears the hold.
- A human-written score never moves or parks a task; it is recorded as accepted.
- A score a human accepted is not judged again until it changes value.
- An agent cannot raise a score above one a human set (403).
- A background monitor (every 300 s) sends a task back to a prior stage when that stage's stored score sits below its threshold (or holds it where no back-step exists), unless a human accepted that score or the task already carries a hold. Board admins can change the threshold per stage.
- The score gates themselves (section 2 and the table in section 1) only check that a score **exists**.

## 5. Common gate failure messages and how to resolve them

A blocked move answers HTTP 422 with `{ gate, missing, taskId, reason }` on every route (move, move-board, batch transition, ClickUp-v2 status PUT, actions preview). One repair attempt is normal: set the missing field, retry once. The admin override flag exists for the score and comment gates only; the DoR/DoD checklist, human sign-off, completion evidence and review-exit gates cannot be overridden (the audited admin-only skip-to-done is the one bypass of the checklists).

| `gate` / status | Message (shortened) | Resolve |
|---|---|---|
| `scores` | "value, effort, urgency and intent_confidence must be set before a task can leave backlog/needs input (missing: ...)" | set the listed fields (Prioritization / refinement does this), retry. From refinement only: "effort must be set before a task can leave refinement" |
| `scores` (create) | "... must be set to create a task past backlog/needs input" | create the task in a backlog lane, or send all four scores with the create call |
| `implementation_confidence` | "implementation_confidence must be set before a task can enter a review lane" | the implementer writes `implementation_confidence` (0-100) with the finishing move |
| `review_confidence` | "review_confidence must be set before a task can enter a testing lane" | the reviewer writes `review_confidence` with the verdict |
| `test_confidence` | "test_confidence must be set before an agent can move a task from '<lane>' to '<acceptance>' ..." | the tester writes `test_confidence` and puts the evidence in a comment |
| `definition_of_ready` | "Definition of Ready not met for lane '<lane>' - missing: <row descriptions>" | satisfy each listed row (write the description, record the quote) |
| `definition_of_ready` (`dor_items`) | "board has no Definition of Ready configured - add at least one DoR item before tasks can leave refinement" | a board admin adds a DoR row (lane settings or `/api/boards/{id}/dor-items`) |
| `definition_of_done` | "Definition of Done not met for lane 'done' - missing: Merged in version is recorded, Review confidence is scored, ..." | fill what is listed: merged version (merge the PR; the sweep fills it), the two scores, the human verdict |
| `definition_of_done` (`dod_items`) | "board has no Definition of Done configured - add at least one DoD item before tasks can be accepted" | a board admin adds a DoD row |
| `human_acceptance` | "a human has to sign this task off before it can be 'done': no verdict has been recorded" | a person with Accept rights records accepted without testing / tested and accepted; agents cannot |
| `comment` | "you need to add a comment explaining your move from '<a>' to '<b>' ..." (also "a back-step needs a reason ...") | post a comment AS THE MOVER after entering the current lane (a comment by someone else does not count), then retry. Lanes that need one: `needs input`, `prioritization input`, `feedback`, `review`, `blocked`, `plan blocked`; acceptance -> `planned`; any move to an earlier phase |
| `input_summary` | "'<lane>' asks a human for input, so your newest comment must lead with the one-line ask" | post a NEW comment whose first line is `**What I need from you:** <one actionable sentence, max 120 chars>`, full context below a `---` in `<details>`, then retry |
| `review_exit` | "PR #n (owner/repo) is not merged yet - merge it to develop first" | merge the PR to develop and retry (the version fills by itself), or set the merged-in version by hand (humans), or mark a code-free task `non-code` |
| `completion_evidence` | "moving to '<lane>' needs evidence the server can resolve: a pull request of this task ..." / "PR #n is not merged yet" / "evidence_unverifiable" | put the task id in the PR title, branch or body; merge the PR; for `evidence_unverifiable` GitHub could not be asked, retry shortly |
| `deploy_verified` | "running 410, needs >= 412" (missing `deployment` / `running_version` / `merged_in_version`) | only on boards with a version URL (not board 3): deploy, wait for the next check, or fill the merged-in version |
| `sprint_required` | "A task can only leave Planning once it has a sprint ..." | assign the task to a sprint, or start a sprint so it is attached automatically |
| `epic_children` | "epic cannot leave <stage>: n of m sub-task(s) have not yet moved past it ..." | move the listed sub-tasks forward first |
| `advance_hold` (403) | "this task is held for human approval (...)" | a human approves or rejects the hold in the task panel |
| 403 | "agents cannot move or create tasks in 'done' lanes" | stop at `execute ready` / `acceptance`; a human takes it from there |
| 403 | "task has not been released for execution ..." | a human releases the task for execution |
| 403 | "transition from '<a>' to '<b>' is not in the allowed transitions configured for this lane" | take the lane's allowed next step (`GET /api/boards/3/swimlanes`, `allowedTransitions`); `accept obsolete` is always reachable |
| 403 | "agents cannot set human acceptance" / "cannot change merged_in_version over a key" | not an agent's call; a person does it in the UI |
| 400 | "status '<name>' does not exist" | board 3 has no `review` or `todo` status; use the lane names of section 1 (an agent finishes implementation with `execute ready`) |

## 6. Where the rules live

- The live rows are rows in the JengoWork database (`DefinitionOfReadyItems`, `DefinitionOfDoneItems`) edited in the lane settings or through `/api/boards/{id}/dor-items` and `/dod-items`. **This document describes them; editing this document does not change a gate.** (Board 3 is linked to the JengoKnowledge project `taskmanager`, but that project holds no `definition-of-ready.md` / `definition-of-done.md`, so the gates read the database.)
- Code: taskmanager `TaskManager.Api/Services/VerifyGateService.cs` (score gates, comment gate, DoR/DoD evaluation, fences), `ConfidenceAutomationService.cs` (thresholds, holds, acceptance fills), `PhaseTypeGates.cs` (phase type to gate kind), `DeployVerificationService.cs`, `CompletionEvidenceService.cs`, `PlanBlock.cs` (plan-blocked lane only; it holds no DoD logic).
- Docs in the taskmanager repo: `docs/checklist-gates.md`, `docs/review-exit-gate.md`, `docs/deploy-verified-gate.md`, `docs/completion-evidence-gate.md`, `docs/testing-acceptance-separation.md`, `docs/release-gate.md`.
- To see what a particular move still needs, use the move menu / actions preview on the task: it runs every gate and lists all violations at once.
