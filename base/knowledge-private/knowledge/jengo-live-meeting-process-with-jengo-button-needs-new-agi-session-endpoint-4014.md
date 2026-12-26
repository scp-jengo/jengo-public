---
title: Task 4014 (Process with Jengo button) - the meeting tool already extracts and files tasks, the missing piece is a jengo-agi endpoint that starts a non-task session plus a write-back path
source: JengoWork board 6, task 4014 refinement session, 2026-09-23
type: pattern
date_integrated: 2026-09-23
tags: [refinement, jengo-live-meeting, jengo-agi, on-demand-session, dispatch, write-back, overlapping-tickets, decision-proposal]
relevance_to_jengo: any "tool X should start a Jengo session by itself" ticket lands on the same three gaps - what the spawn endpoint accepts, how results get back, and what the tool already does without an agent
---

# "Start a Jengo session from the meeting tool": what the two codebases already answered

## What the ticket asked vs. what already exists

Task 4014 (fourth ticket auto-extracted from the 2026-09-23 meeting, after 4000, 4002, 3929) asks
for a [Process with Jengo] button: POST meetingId + transcript to the Jengo AGI API, start a
background session that extracts action items + decisions, creates JengoWork tasks, updates the
meeting summary, with a processing/done indicator.

1. **Extraction and filing are not greenfield.** jengo-live-meeting develop already runs
   `runDraftExtraction()` (gpt-4o-mini: actionItems, agendaItems, decisions, highlights, topic,
   projects, per-item board classification) automatically at meeting end, persists a
   `.drafts.json` store, and `handleDraftDecision()` -> `fileDraftTask()` files an accepted item
   to JengoWork (agenda -> `needs input`, actions -> `backlog`). What is manual is the host's
   per-item accept, and the depth: a full Jengo session knows boards and existing tasks.
2. **jengo-agi cannot start a free-form session today.** `POST /api/tasks/dispatch` needs an
   existing JengoWork `taskId` (see [[jengo-agi-tasks-dispatch-requires-existing-jengowork-task-3152]]),
   and `POST /api/intake/task` writes to real ClickUp.com, which dispatch cannot see, so the
   two-call route fails live. Dispatching a "process meeting" task also runs the session under the
   code-task or refinement prompt (worktree, PR, spec).
3. **The clean hook exists though:** `BuildDispatchPrompt` falls through `_ => work.Description`
   for any unknown `WorkItem.Type`, and the prompt reaches the CLI on stdin, so a new work type
   with a dedicated prompt needs no prompt-builder plumbing. `SpawnAgentAsync` gives rate-limit,
   concurrency and duplicate-run guards for free (`IsTaskAlreadyRunning(work.Id)`, so use
   `meeting:<file>` as the id). State is pollable via the agent status list
   (agentId + Starting/Running/Completed/Failed/Cancelled). New endpoint paths must be added to
   `unprotectedPaths` in Program.cs or the OIDC gate answers instead of the shared-key check.
4. **Write-back is the real design question.** Meeting-tool API keys are read-only by design
   (`READABLE` allow-list, see [[jengo-live-meeting-mcp-server-thin-wrapper-triple-overlap-save-note-write-fork-4002]]),
   so the session cannot save a summary through a key. Spec'd a single-use per-run callback token
   scoped to one meeting instead of opening a write scope. Note the older 3710 note says the repo
   has no persistence; that is stale, `jengo.db` (SQLite) has existed since 3463.
5. **Provisioning gap again:** the live meeting tool's env file has no AGI intake URL / key
   configured (checked variable names only). jengo-agi runs on the
   same host as the meeting tool. Same shape as
   [[jengo-live-meeting-api-key-auth-live-but-no-key-ever-minted-4000]].

## Disposition used

`refined`, value 8, effort 13 (seeded 8/5 replaced: two repos, new endpoint, run-state, callback,
UI, i18n), intent_confidence 72. One Decision proposal comment (A direct filing vs B via
Proposals, recommend A) because the fork does not gate starting the work. A second comment records
the cheaper dispatch-a-task route and why it was not chosen.

## Reusable moves

- For "tool X should trigger a Jengo session": read the spawn endpoint's handler body for what it
  accepts (existing task vs free text), then check `BuildDispatchPrompt` for the type fall-through.
- Before speccing "extract and file tasks from a transcript", grep the tool for its own
  extraction pipeline; the new value is the depth of the session, not the filing.
- Read code on a stale clone without touching it: `git fetch user@example.com<github-org>:<repo>.git
  '+refs/heads/*:refs/remotes/scpssh/*'` then `git show`/`git grep scpssh/develop -- <path>`.
  The base clone's `origin` URL embeds a dead token, so plain `git fetch origin` fails.

## Connections

- [[jengo-live-meeting-two-proposals-buttons-disambiguation-868]] - the Proposals button this sits next to
- [[jengo-live-meeting-no-persistence-plus-tool-access-3710]] - why write access stays narrow
- [[jengo-agi-on-demand-dispatch-endpoint-bypasses-poller-guards-1182]] - the other spawn entry point


## Update 2026-09-24 (implementation session): what shipped, and the two non-obvious findings

Shipped as jengo-live-meeting PR #47 (button, run state, callback routes, draft-store fold-in) and jengo-agi PR #209 (`POST /api/meetings/process`). Option A (file directly) was used as recommended; the owner has not confirmed it.

Design points worth reusing:
- **"Never a second session" lives in the database, not in a check-then-insert:** a partial unique index (`UNIQUE(meeting_file) WHERE status = 'processing'`) makes two racing presses insert exactly one row. The 409 path reads the surviving row. Jengo AGI additionally refuses on `IsTaskAlreadyRunning("meeting:<file>")`.
- **Single-use per-run token = one atomic UPDATE.** Only the sha256 is stored; leaving `processing` is `UPDATE ... WHERE id = ? AND status = 'processing'` and only the call with `changes === 1` wins, so two concurrent result posts cannot both apply. A rejected (400) post does not consume the token, so the session can fix and repost.
- **The brief carries the token, so it must never be `WorkItem.Description`** (the coordinator logs and SignalR-broadcasts Description). The prompt is built from `WorkItem.MeetingRun` at dispatch time in `BuildDispatchPrompt`.
- **Post-run coordinator hooks are keyed on `Type.StartsWith("ClickUpTask")`**, so a new work type with id `meeting:<file>` never triggers OnWorkPickedUp/OnWorkFinished (which would GET a nonexistent JengoWork task).

### Non-obvious finding 1: a deliberately public status list shows whatever free text a work item's Title carries
A public status endpoint lists each running agent's title and current task. Any new `WorkItem` type whose Title embeds free text (here the meeting's title, which can be sensitive) would publish it while the agent is listed. The first draft used `Title = "Process meeting: <meeting title>"`. Fixed to `"Process meeting <opaque transcript filename>"`; the session still gets the real title in its private brief. Check when adding ANY new work type: what do Title, Type and CurrentWork reveal on any public list? An opaque identifier is acceptable; a title is not.

### Non-obvious finding 2: on this host the whole Playwright suite (not just transcript-writing tests) dies on the 8.3 temp path
`os.tmpdir()` is a short 8.3 path (`C:\Users\<USER~1>\...`). With the default TEMP, 25 of 26 e2e specs failed at `page.goto('/')` (the spawned server was dead), including specs that never save a transcript; 1 passed. With `TEMP=C:\temp\e2e-4014 TMP=C:\temp\e2e-4014` in the shell that runs `npx playwright test`, 26/26 passed with no repo change. This confirms the "unconfirmed for e2e" caveat in [[playwright-config-module-scope-runs-in-every-worker-gate-on-test-worker-index-4038]]. GitHub Actions (Linux) is unaffected. See also [[jengo-live-meeting-mcp-control-3929-opt-in-key-scope-fake-openai-base-url-and-8dot3-tmpdir-libuv-crash]].

### Process notes
- The implementation session found ~1450 lines of finished, uncommitted work in the task worktree (prior session stalled ~10h earlier, mtimes stable). Adopting it: checkpoint-commit, then `git merge origin/develop`; both repos conflicted only in additive lists (deploy file list, AGENT_PROGRESS.md), resolved by keeping both sides.
- `gh` on this host is authenticated as <ambient-account> (ambient GH_TOKEN) and cannot see <ci-account> repos; load the <ci-account> token into GH_TOKEN inside a helper script WITHOUT printing it (the credential-lookup tool prints the password in its JSON output). Use REST PATCH for PR bodies.
- Still open: the live run needs the owner's OK to redeploy both services, and the AGI intake URL / key in the meeting tool's env file.
