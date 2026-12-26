---
title: TaskManager 5418 review - PR #353 (phase/lane badge follows the task) approved and merged 322bbcf; the probes that mattered, and two host traps (second npm ci over a still-running first one, python -I drops PYTHONIOENCODING)
source: JengoWork task 5418 (board 3), REVIEW session 2026-10-14; <github-org>/taskmanager PR #353, merge 322bbcf9
type: pattern
date_integrated: 2026-10-14
tags: [taskmanager, review, playwright, scratch-instance, polling, npm, windows, python]
relevance_to_jengo: A "keeps itself up to date" UI claim is only proven by moving the data from outside while the page is open; the probe list below is reusable, and the two traps each cost a failed run
---

# Outcome

PR #353 (task 5418, built on #346/5417) approved and squash-merged; task moved to `testing` with review_confidence 82, test_confidence 72. Implementation note: [[taskmanager-5418-phase-lane-badge-shared-panel-covers-every-entry-point-live-check-patches-lane-fields-squash-parent-merge-take-ours]].

# Review evidence that was cheap and decisive

1. **Do the new tests bite?** In a THROWAWAY review worktree: `git show origin/develop:frontend/src/TaskDetailPanel.tsx > src/TaskDetailPanel.tsx`, run only `TaskDetailPanel.test.tsx` (10 of 97 failed = the 9 new + the updated 5417 href test), then `git checkout -- <file>`. No stash (shared across worktrees).
2. **Run the author's browser script AND your own probes** on a scratch instance (recipe: [[taskmanager-review-live-verification-recipe-scratch-instance-dev-login-playwright-4773]]). Own probes that found nothing wrong but would have caught real bugs: own Move-to click then wait past one 15 s tick (a stale check must not pull the task back or leak into the next task); cross-board move through `POST /api/items/{id}/move-board` (badge text, tooltip board name and lane link all follow in about 14 s); half-typed COMMENT kept across a lane update; zero `GET /api/tasks/{id}` over 31 s while `document.visibilityState` is overridden to hidden.
3. **Race reasoning that closes the in-flight-check worry**: an own move triggers the full reload, which does `setDetail(null)` first, which runs the check effect's cleanup (`cancelled = true`); the response is also guarded by a task-id compare. So a check that started before the move can never write the old lane back.
4. Autosave effect is keyed on field values only (comment above it says so), so patching `detail` cannot schedule a save; `GET /api/tasks/{id}` has no SaveChanges (read-only), so polling it is safe.

# Probe-writing facts (TaskManager UI)

- After an OWN Move-to click the editor advances to the next task in the lane (5374) or closes when the lane is empty - a probe needs two tasks in `draft`, or the badge locator times out after 30 s.
- The comment box is not a textarea: it is `MarkdownEditor` inside `.comment-composer` (contenteditable, ProseMirror-style); the only `textarea` in the panel is the title.
- Lanes without a phase show the lane name alone (`draft`); a lane with one shows `Phase · lane`.

# Host traps

- **Second `npm ci` over a still-running first one.** A `(npm ci ... ) &` from the Bash tool returns at once and the "completed" notification refers to the wrapper, not to npm; the real npm kept going. My second `npm ci` then hit `ENOTEMPTY rmdir ...es-abstract/2019`, and `rm -rf node_modules` also failed because the first install was still writing. Recovery that worked: list processes whose command line mentions the worktree (`Get-CimInstance Win32_Process`), kill only that wrapper and its descendants by PID, `Remove-Item -Recurse -Force node_modules` in PowerShell, then `npm ci` in the foreground (about 1 minute). Variant of the "killed npm ci" trap in [[taskmanager-5509-review-of-no-pr-duplicate-of-5374-develop-live-bundle-mutation-browser-and-three-session-traps]]. Rule: never background an install and start another; run it foreground.
- **`python -I` ignores `PYTHONIOENCODING`** (isolated mode drops all PYTHON* env vars), so printing `·`, `—` or `☑` from page text crashes with a cp1252 UnicodeEncodeError mid-check. Use `python -I -X utf8 script.py`. Related: opening a file with `open(path, 'w')` before the content is built truncates it when the build raises - build the string first, then write (it emptied my probe script once).
- A bare `/tmp/...` path in the Bash tool did not exist for Python on this host; use a real dir such as `C:/temp/<task>/`.

# Connections

[[taskmanager-5509-review-of-no-pr-duplicate-of-5374-develop-live-bundle-mutation-browser-and-three-session-traps]] (comment gate 422 order: post your own comment, then PUT scores + status), [[shared-tmp-curl-output-race-on-orchestration-host]].
